#!/bin/bash
# 初回の準備: setup.sh <作業フォルダ>  （声エンジン約2.3GB、Python部品、npm部品）。2回目以降は声エンジンの起動だけ
set -e
[ -n "$1" ] || { echo "使い方: setup.sh <作業フォルダ>"; exit 1; }
mkdir -p "$1"; W=$(cd "$1"; pwd); ST=$(cd "$(dirname "$0")"; pwd)
[ -d "$ST/node_modules/three" ] || (cd "$ST" && npm install --no-audit --no-fund)
[ -x "$W/v/bin/python" ] || python3 -m venv "$W/v"
"$W/v/bin/python" -c 'import numpy,scipy' 2>/dev/null || "$W/v/bin/pip" install -q numpy scipy
if [ ! -f "$W/vv/.done" ]; then
  mkdir -p "$W/vv"; R=https://registry-1.docker.io/v2/voicevox/voicevox_engine
  tok(){ curl -sf "https://auth.docker.io/token?service=registry.docker.io&scope=repository:voicevox/voicevox_engine:pull" | python3 -c "import sys,json;print(json.load(sys.stdin)['token'])"; }
  # VOICEVOX ENGINE 0.27.0（CPU版、amd64）に固定
  curl -sf -H "Authorization: Bearer $(tok)" -H "Accept: application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json" -o "$W/man.json" $R/manifests/sha256:0f4cdca5bf89c1b163725878cd17876c02bcdeac01c525d3c58bf7c00f61a4fd
  for L in $(python3 -c "import json,sys;print(*[l['digest'] for l in json.load(open(sys.argv[1]))['layers']])" "$W/man.json"); do
    curl -sfL --retry 3 -H "Authorization: Bearer $(tok)" -o "$W/layer.tgz" $R/blobs/$L
    echo "${L#sha256:}  $W/layer.tgz" | sha256sum -c --quiet
    tar -xf "$W/layer.tgz" -C "$W/vv" --no-same-owner; rm "$W/layer.tgz"
  done
  touch "$W/vv/.done"
fi
if ! curl -s -m 3 localhost:50021/version >/dev/null; then
  (cd "$W/vv/opt/voicevox_engine" && exec setsid nohup ./run --host 127.0.0.1 --port 50021) >"$W/vv.log" 2>&1 </dev/null &
  for i in $(seq 60); do curl -s -m 3 localhost:50021/version >/dev/null && break; sleep 2; done
fi
echo "VOICEVOX $(curl -sf -m 3 localhost:50021/version)"; echo "Python: $W/v/bin/python"
