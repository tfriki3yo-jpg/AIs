"""Opt-in frame cache. Run from any directory; Python 3 standard library only."""
import argparse
import fcntl
import os
import tempfile
import platform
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
    files = [p for p in STUDIO.rglob("*") if p.is_file() and ".git" not in p.parts and p.name not in {"mix.py", "encode.sh", "fin3.sh"}]
    files += [p for p in ep.rglob("*") if p.is_file() and "out" not in p.relative_to(ep).parts and p.name not in {"sound.py", "script.md", "post.md"}]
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

def environment():
    js = """
const req=require('module').createRequire(process.cwd()+'/tools/render.mjs');
let pw,pkg;
try {pw=req('playwright');pkg=req('playwright/package.json')}
catch {pw=req('/opt/node22/lib/node_modules/playwright');pkg=req('/opt/node22/lib/node_modules/playwright/package.json')}
const exe=pw.chromium.executablePath();
console.log(JSON.stringify({node:process.version,playwright:pkg.version,chromium:require('child_process').execFileSync(exe,['--version'],{encoding:'utf8'}).trim(),exe}));
"""
    data = json.loads(subprocess.check_output(["node", "-e", js], cwd=STUDIO, text=True))
    data["browser_hash"] = digest(Path(data["exe"]))
    data["platform"] = platform.platform()
    return data

def samples(tl, n, selected):
    points = set(range(0, n, 30)) | {n-1}
    for line in tl["lines"]:
        a, b = (round(line[k]*tl["fps"]) for k in ("t0", "t1"))
        points.update((a, (a+b)//2, b))
    for f in selected:
        if f-1 not in selected: points.add(f-1)
        if f+1 not in selected: points.add(f+1)
    return sorted(f for f in points if 0 <= f < n and f not in selected)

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
    out.mkdir(parents=True, exist_ok=True)
    with (out / "partial-render.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another partial-render process is running")
        run(args, ep, out)

def run(args, ep, out):
    folder = out / "frames"
    manifest = out / "partial-render-cache.json"
    tl = json.loads((out / "timeline.json").read_text())
    if tl["fps"] != 30:
        p.error("Only 30 fps supported by existing encoder")
    n = math.floor(tl["dur"] * tl["fps"] + 0.5)
    if n <= 0:
        p.error("Empty timeline")
    before = snapshot(ep)
    env = environment()
    scene = str((ep / "scenes.js").relative_to(STUDIO.parent))
    if args.mode == "partial":
        if not args.ranges or not args.confirm_local_scene_edit:
            p.error("Specify ranges and confirm the edit affects only those frames")
        selected = parse_ranges(args.ranges, n)
        if not manifest.exists():
            raise RuntimeError("Cache missing; run full mode")
        old = json.loads(manifest.read_text())
        if old.get("environment") != env:
            raise RuntimeError("Rendering environment changed; run full mode")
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
    if args.mode == "partial":
        check = samples(tl, n, selected)
        if check:
            with tempfile.TemporaryDirectory(prefix="render-check-") as tmpdir:
                ranges = ",".join(f"{f}-{f}" for f in check)
                subprocess.run(["node", "tools/render.mjs", args.episode, "video", str(args.workers), ranges], cwd=STUDIO, check=True, env={**os.environ, "PARTIAL_RENDER_OUTPUT": tmpdir})
                for f in check:
                    name = f"{f:05d}.jpg"
                    if digest(Path(tmpdir) / name) != previous[name]:
                        raise RuntimeError(f"Outside-range sample differs: {f}; run full mode")
    if args.mode == "full":
        import shutil
        if folder.exists():
            shutil.rmtree(folder)
    cmd = ["node", "tools/render.mjs", args.episode, "video", str(args.workers)]
    if args.mode == "partial":
        cmd.append(args.ranges)
    start = time.monotonic()
    subprocess.run(cmd, cwd=STUDIO, check=True, env={k:v for k,v in os.environ.items() if k != "PARTIAL_RENDER_OUTPUT"})
    elapsed = time.monotonic() - start
    after = frame_hashes(folder, n)
    if any(after[name] != h for name, h in previous.items()
           if int(name[:-4]) not in selected):
        raise RuntimeError("Unexpected change outside selected ranges")
    if snapshot(ep) != before or environment() != env:
        raise RuntimeError("Inputs changed during rendering; run full mode")
    tmp = manifest.with_suffix(".tmp")
    tmp.write_text(json.dumps({"n": n, "workers": args.workers, "inputs": before,
                               "frames": after, "environment": env, "preview_only": args.mode == "partial"}, sort_keys=True))
    tmp.replace(manifest)
    print(f"Rendered {len(selected)}/{n} frames in {elapsed:.2f}s; encode separately.")
    if args.mode == "partial":
        print("PREVIEW ONLY: run full before final export.")

if __name__ == "__main__":
    main()
