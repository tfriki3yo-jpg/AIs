"""Opt-in frame cache. Run from any directory; Python 3 standard library only."""
import argparse
import hashlib
import json
import math
import re
import subprocess
import time
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def snapshot(ep):
    # Include installed dependencies and assets, not just source files.
    files = [p for p in STUDIO.rglob("*") if p.is_file() and ".git" not in p.parts]
    files += [p for p in ep.rglob("*") if p.is_file() and "out" not in p.relative_to(ep).parts]
    files += [ep / "out/timeline.json"]
    return {str(p.relative_to(STUDIO.parent)): digest(p) for p in sorted(set(files))}

def frame_hashes(folder, n):
    expected = {f"{i:05d}.jpg" for i in range(n)}
    if {p.name for p in folder.glob("*.jpg")} != expected:
        raise RuntimeError("Missing or extra frames; run full mode")
    return {name: digest(folder / name) for name in sorted(expected)}

def parse_ranges(raw, n):
    result = set()
    for part in raw.split(","):
        if not re.fullmatch(r"[0-9]+-[0-9]+", part):
            raise ValueError("Use inclusive frame ranges, e.g. 0-120,880-915")
        a, b = map(int, part.split("-"))
        if not 0 <= a <= b < n:
            raise ValueError("Frame range outside timeline")
        result.update(range(a, b + 1))
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("episode")
    p.add_argument("mode", choices=["full", "partial"])
    p.add_argument("--ranges")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--confirm-local-scene-edit", action="store_true")
    args = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.episode) or not 1 <= args.workers <= 16:
        p.error("Invalid episode or worker count")
    ep = STUDIO.parent / "episodes" / args.episode
    out = ep / "out"
    folder = out / "frames"
    manifest = out / "partial-render-cache.json"
    tl = json.loads((out / "timeline.json").read_text())
    if tl["fps"] != 30:
        p.error("Only 30 fps supported by existing encoder")
    n = math.floor(tl["dur"] * tl["fps"] + 0.5)
    if n <= 0:
        p.error("Empty timeline")
    before = snapshot(ep)
    scene = str((ep / "scenes.js").relative_to(STUDIO.parent))
    if args.mode == "partial":
        if not args.ranges or not args.confirm_local_scene_edit:
            p.error("Specify ranges and confirm the edit affects only those frames")
        selected = parse_ranges(args.ranges, n)
        old = json.loads(manifest.read_text())
        changed = {k for k in before.keys() | old["inputs"].keys()
                   if before.get(k) != old["inputs"].get(k)}
        if changed - {scene} or old["n"] != n or old["workers"] != args.workers:
            raise RuntimeError("Timeline, shared code, assets or workers changed; run full mode")
        previous = frame_hashes(folder, n)
        if previous != old["frames"]:
            raise RuntimeError("Frame cache changed; run full mode")
    else:
        if args.ranges:
            p.error("Full mode does not accept ranges")
        selected = set(range(n))
        previous = {}
    # Invalidate before any mutation; failed runs cannot be reused.
    manifest.unlink(missing_ok=True)
    if args.mode == "full":
        import shutil
        if folder.exists():
            shutil.rmtree(folder)
    cmd = ["node", "tools/render.mjs", args.episode, "video", str(args.workers)]
    if args.mode == "partial":
        cmd.append(args.ranges)
    start = time.monotonic()
    subprocess.run(cmd, cwd=STUDIO, check=True)
    elapsed = time.monotonic() - start
    after = frame_hashes(folder, n)
    if any(after[name] != h for name, h in previous.items()
           if int(name[:-4]) not in selected):
        raise RuntimeError("Unexpected change outside selected ranges")
    if snapshot(ep) != before:
        raise RuntimeError("Inputs changed during rendering; run full mode")
    tmp = manifest.with_suffix(".tmp")
    tmp.write_text(json.dumps({"n": n, "workers": args.workers, "inputs": before,
                               "frames": after}, sort_keys=True))
    tmp.replace(manifest)
    print(f"Rendered {len(selected)}/{n} frames in {elapsed:.2f}s; encode separately.")

if __name__ == "__main__":
    main()
