#!/usr/bin/env bash
set -euo pipefail
input="${1:-projects/godel-loop/Godel Loop.wav}"
out="${2:-output}"
mkdir -p "$out"
ffmpeg -hide_banner -nostdin -y -i "$input" -filter_complex "[0:a]showcqt=s=1920x1080:fps=30:bar_h=540:axis=0:sono_h=540,format=yuv420p[v]" -map '[v]' -map 0:a -c:v libx264 -preset fast -crf 19 -c:a aac -b:a 320k -movflags +faststart -shortest "$out/Godel Loop.mp4"
ffprobe -v error -show_format -show_streams -of json "$out/Godel Loop.mp4" > "$out/verification.json"
ffmpeg -hide_banner -loglevel error -y -ss 10 -i "$out/Godel Loop.mp4" -frames:v 1 "$out/thumbnail.png"
