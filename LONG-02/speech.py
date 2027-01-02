"""LONG-02 の台詞を VOICEVOX で個別に合成する。作業場所は LONG-02。

初回のみ Linux x64、Python 3.10 以上、curl、tar で下記を実行。
利用規約 https://github.com/VOICEVOX/voicevox_vvm/blob/0.18.0/README.md
公開時には VOICEVOX:春日部つむぎ、VOICEVOX:玄野武宏、VOICEVOX:九州そら を記載。

(
    set -e
    mkdir -p assets/vv
    cd assets/vv
    repo=https://github.com/VOICEVOX
    whl=voicevox_core-0.17.3-cp310-abi3-manylinux_2_34_x86_64.whl
    curl -fSL "$repo/voicevox_core/releases/download/0.17.3/$whl" -o "$whl"
    curl -fSL "$repo/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-linux-x64-1.17.3.tgz" -o ort.tgz
    curl -fSL https://github.com/r9y9/open_jtalk/releases/download/v1.11.1/open_jtalk_dic_utf_8-1.11.tar.gz -o dict.tgz
    for n in 0 2 4; do
        curl -fSL "$repo/voicevox_vvm/releases/download/0.18.0/$n.vvm" -o "$n.vvm"
    done
    sha256sum -c <<EOF
b1425d5e703f346ce20f7a03c2a403a5af2dc828ba221a71e8e554892719bf22  $whl
72b5287fdd48dc833a9929f6e9e3826e793b54ce1202181be93f63823a222f58  ort.tgz
fe6ba0e43542cef98339abdffd903e062008ea170b04e7e2a35da805902f382a  dict.tgz
ecd35374d4182cd883cba5040376f7f888cc6ba248b1c2f4cea07cdb34bb1318  0.vvm
2eb9a67e3bce09a7f209eb21a56926fa94476352b6ce874c9acd8f465871a4f4  2.vvm
716d2900f6b93ba22119af0e236c32fdbf6fea81c519b5d4830afcb2db349522  4.vvm
EOF
    tar xf ort.tgz
    tar xf dict.tgz
    python -m pip install --target . --no-deps "$whl"
)

python speech.py --plan       # 合成前に音素の長さから尺と字幕の境界を計算
python speech.py --limit 11   # 冒頭の試作
python speech.py              # 全編。音声を再利用し、WAV実測尺で voice.json を更新
python speech.py --verify     # 音声、台本、読み、時間を照合（NumPy が必要）

分割収録を行う場合は --plan の後に --clips-from 1 --limit 46 および
--clips-from 47 を別々に実行し、すべて揃ってから --collect で統合・検査する。

align.json のキーは台詞ID。値は文字境界ごとの行頭からの秒数。
句読点はポーズの中央、文中は読みのモーラ数から推定。行末には実測尺を使う。
"""
import argparse, hashlib, json, re, sys, wave
from pathlib import Path
from io import BytesIO

ASSETS = Path("assets")
VV = ASSETS / "vv"
WAV = ASSETS / "voice"
VOICES = {
    # style ID, VVM, name, speed, pitch, intonation
    "俺": (11, 4, "玄野武宏", 1.10, 0, 1.25),
    "ナレ": (8, 0, "春日部つむぎ", 1.04, .02, 1.28),
    "妻": (16, 2, "九州そら", 1.12, 0, .89),
}
READINGS = {
    "同じ一行": "おなじ、いちぎょう", "世、という": "セ、という", "猫好き": "ねこずき",
    "二通": "につう", "一行目": "いちぎょうめ", "二文字": "にもじ",
    "十二文字": "じゅうにもじ", "七個": "ななこ", "採点役": "さいてんやく",
    "たまたま何色": "たまたまなにいろ",
    "OpenAI": "オープンエーアイ", "AI": "エーアイ", "GPT": "ジーピーティー",
    "猫様": "ネコさま", "五分五分": "ごぶごぶ", "一言": "ひとこと", "一通": "いっつう",
    "一つ": "ひとつ", "何往復": "なんおうふく", "一万回": "いちまんかい",
    "一枚": "いちまい", "何文字": "なんもじ", "何層": "なんそう",
    "後日": "ごじつ", "重み": "おもみ", "二択": "にたく",
    "二行": "にぎょう", "四行": "よんぎょう", "一行": "いちぎょう",
    "語尾": "ごび", "今日": "きょう", "俺": "おれ",
}


def parse(path):
    rows = []
    ch = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("---"):
            break
        if section := re.match(r"## (\d+)", line):
            ch = int(section[1])
        if match := re.fullmatch(r"(俺|ナレ|妻)「(.+)」", line.strip()):
            assert ch
            rows.append(dict(id=len(rows) + 1, ch=ch, role=match[1], text=match[2]))
        elif line.startswith(("俺", "ナレ", "妻")):
            raise ValueError(f"Malformed line: {line}")
    assert set(l["ch"] for l in rows) == set(range(1, 9))
    if Path(path).name == "script.md":
        assert len(rows) == 80
    return rows


def reading(text):
    text = text.lstrip("…").replace("……", "、").replace("　", "、")
    for before, after in READINGS.items():
        text = text.replace(before, after)
    return re.sub("[『』]", "", text)


def atomic(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2))
    tmp.replace(path)


def align(text, q, dictionary):
    """VOICEVOX 0.17.3 interpret_query: round each phoneme twice, 256 samples per 24 kHz frame."""
    hz = 24000 / 256
    def frames(sec):
        return round(round(hz * sec) / q.speed_scale)
    t = frames(q.pre_phoneme_length)
    cuts, mora_ends = [], [0]
    for a in q.accent_phrases:
        for m in a.moras:
            t += frames(m.consonant_length or 0) + frames(m.vowel_length)
            mora_ends.append(t)
        if a.is_interrogative and a.moras[-1].pitch:
            t += frames(.15)
            mora_ends[-1] = t
        if pause := a.pause_mora:
            length = frames(pause["vowel_length"])
            mora_ends[-1] += length / 2
            cuts.append(mora_ends[-1])
            t += length
    t += frames(q.post_phoneme_length)
    mora_ends[-1] = t
    # Assign punctuation to real breaks, estimate intermediate boundaries
    # from the number of morae Open JTalk finds in the prefix.
    boundaries = [0.0]
    for j in range(1, len(text)):
        head = reading(text[:j]).strip("、！？。 ")
        count = sum(len(a.moras) for a in dictionary.analyze(head)) if head else 0
        ts = mora_ends[min(count, len(mora_ends)-1)]
        boundaries.append(max(boundaries[-1], ts))
    boundaries.append(t)
    punctuation = [m.end() for m in re.finditer(r"[、。！？…　]+", text) if m.start() and m.end() < len(text)]
    if len(punctuation) == len(cuts):
        for j, cut in zip(punctuation, cuts):
            boundaries[j] = cut
            for k in range(j-1, 0, -1):
                if boundaries[k] <= cut:
                    break
                boundaries[k] = cut
            for k in range(j+1, len(boundaries)):
                if boundaries[k] >= cut:
                    break
                boundaries[k] = cut
    return t/hz, [round(p/hz,4) for p in cuts], [round(b/hz,4) for b in boundaries]


def verify(rows):
    import numpy as np
    lines = json.loads((ASSETS / "voice.json").read_text())
    alignment = json.loads((ASSETS / "align.json").read_text())
    assert len(rows) == len(lines) == len(alignment)
    assert len({r['id'] for r in lines}) == len(lines)
    peak = 0
    for row, line in zip(rows, lines):
        i = row["id"]
        assert {**row, "duration": line["duration"]} == line, i
        meta = json.loads((WAV / f"{i}.json").read_text())
        assert meta["reading"] == reading(row["text"]) and meta["kana"], i
        with wave.open(str(WAV / f"{i}.wav")) as wav:
            assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (48000, 1, 2), i
            data = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype("i4")
        assert len(data) == round(line["duration"]*48000), i
        edges = alignment[str(i)]
        assert len(edges) == len(row["text"])+1 and edges[0] == 0 and sorted(edges) == edges, i
        assert abs(edges[-1] - line["duration"]) < .001, i
        amp = np.abs(data)
        assert amp.max() < 32767, f"clipped {i}"
        assert amp[-24000:].max() > 100, f"quiet ending {i}"
        assert max(amp[:480].max(), amp[-480:].max()) < 1000, f"abrupt cut {i}"
        peak = max(peak, int(amp.max()))
    print(f"{len(lines)} WAVs checked, peak {20*np.log10(peak/32768):.2f} dBFS")


def collect(rows):
    """Collect independent --clips-from jobs only after verifying every planned line."""
    planned = json.loads((ASSETS / "plan.json").read_text())
    assert len(rows) == len(planned)
    for row, line in zip(rows, planned):
        i = row["id"]
        assert {**row, "duration": line["duration"]} == line, i
        with wave.open(str(WAV / f"{i}.wav")) as wav:
            measured = wav.getnframes() / wav.getframerate()
        assert measured == line["duration"], f"Rebuild ID {i} due to duration change"
        line["duration"] = measured
    for name in ("align", "pauses"):
        atomic(ASSETS / f"{name}.json", json.loads((ASSETS / f"plan_{name}.json").read_text()))
    atomic(ASSETS / "voice.json", planned)
    verify(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="production.md")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--readings", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--clips-from", type=int, help="Render WAVs only from the specified ID")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    rows = parse(args.path)[:args.limit]
    if args.collect:
        collect(rows)
        return
    if args.verify:
        verify(rows)
        return
    if args.clips_from:
        rows = rows[args.clips_from-1:]
        if args.reverse:
            rows.reverse()
    WAV.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(VV.resolve()))
    from voicevox_core.blocking import Onnxruntime, OpenJtalk, VoiceModelFile, Synthesizer
    runtime = Onnxruntime.load_once(filename=str(next(VV.glob("voicevox_onnxruntime-*/lib/*.so"))))
    dictionary = OpenJtalk(str(VV / "open_jtalk_dic_utf_8-1.11"))
    synth = Synthesizer(runtime, dictionary, acceleration_mode="CPU", cpu_num_threads=1)
    for style, model, name, *_ in VOICES.values():
        with VoiceModelFile.open(str(VV / f"{model}.vvm")) as file:
            synth.load_voice_model(file)
            assert any(m.name == name and p.id == style and p.name == "ノーマル"
                       for m in synth.metas() for p in m.styles)
    lines, pauses, alignment = [], {}, {}
    for row in rows:
        i, role, text = row["id"], row["role"], row["text"]
        style, model, name, speed, pitch, intonation = VOICES[role]
        phrase = reading(text)
        query = synth.create_audio_query(phrase, style)
        query.speed_scale = speed
        query.pitch_scale = pitch
        query.intonation_scale = intonation
        query.pre_phoneme_length = .06
        query.post_phoneme_length = .08
        query.output_sampling_rate = 48000
        query.output_stereo = False
        query.volume_scale = .82
        for a in query.accent_phrases:
            if pause := a.pause_mora:
                pause["vowel_length"] *= .82
        pred, pauses[i], alignment[i] = align(text, query, dictionary)
        if args.plan:
            lines.append({**row, "duration": pred})
            print(i, round(pred,3), query.kana, flush=True)
            continue
        if args.readings:
            print(i, query.kana, flush=True)
            continue
        dest = WAV / f"{i}.wav"
        meta = WAV / f"{i}.json"
        cache_key = hashlib.sha256(repr((style, phrase, query)).encode()).hexdigest()
        if not (dest.is_file() and meta.exists() and json.loads(meta.read_text())["key"] == cache_key):
            audio = synth.synthesis(query, style)
            with wave.open(BytesIO(audio)) as stream:
                assert stream.getframerate() == 48000 and stream.getnchannels() == 1
            dest.write_bytes(audio)
            atomic(meta, dict(key=cache_key, kana=query.kana, reading=phrase))
        with wave.open(str(dest)) as stream:
            duration = stream.getnframes() / stream.getframerate()
        if abs(pred-duration) > .011:
            print("Timing discrepancy", i, pred, duration, flush=True)
        alignment[i][-1] = round(duration, 4)
        lines.append({**row, "duration": duration})
        if not args.clips_from:
            atomic(ASSETS / "align.json", alignment)
            atomic(ASSETS / "pauses.json", pauses)
            atomic(ASSETS / "voice.json", lines)
        print(i, round(duration, 3), query.kana, flush=True)
    if args.plan:
        atomic(ASSETS / "plan.json", lines)
        atomic(ASSETS / "plan_align.json", alignment)
        atomic(ASSETS / "plan_pauses.json", pauses)
    print(len(lines), "lines,", round(sum(l["duration"] for l in lines), 3), "s")


if __name__ == "__main__":
    main()
