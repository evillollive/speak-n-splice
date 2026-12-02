#!/usr/bin/env bash
# Extract every audio channel of each camera file to its own 16 kHz mono FLAC,
# and print each clip's start timecode.
#
# Usage: extract-audio.sh <output folder> <camera file> [camera file ...]
# Output: <output folder>/<clip name>_s<stream>_ch<channel>.flac
#   Cameras reuse clip names across cards (two C0001.MP4 files, for example).
#   When a name repeats in one run, later clips get _2, _3 ... added so nothing
#   is overwritten, and the table shows the name used.
# Exit status: 0 if every file was read, 1 if any was missing or unreadable
#   (the rest are still processed).
# Needs: ffmpeg and ffprobe on the PATH.

set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "Usage: $0 <output folder> <camera file> [camera file ...]" >&2
  exit 1
fi

for tool in ffmpeg ffprobe; do
  command -v "$tool" >/dev/null 2>&1 || { echo "Missing $tool. Install ffmpeg first." >&2; exit 1; }
done

out="$1"; shift
mkdir -p "$out"

printf "%-40s %-14s %s\n" "CLIP" "START TC" "FILES"

failed=0
used=$'\n'   # clip names used so far in this run, one per line

for src in "$@"; do
  if [ ! -f "$src" ]; then
    echo "Skipping $src (not found)" >&2
    failed=1
    continue
  fi
  if ! ffprobe -v error -show_entries format=format_name -of csv=p=0 "$src" >/dev/null 2>&1; then
    printf "%-40s %-14s %s\n" "$(basename "$src")" "-" "unreadable, skipped"
    echo "Skipping $src (ffmpeg can't read it)" >&2
    failed=1
    continue
  fi

  base="$(basename "${src%.*}")"
  name="$base"; n=2
  while case "$used" in *$'\n'"$name"$'\n'*) true;; *) false;; esac; do
    name="${base}_$n"; n=$((n+1))
  done
  used="$used$name"$'\n'
  if [ "$name" != "$base" ]; then
    echo "Note: a clip named $base was already extracted; $src saved as $name" >&2
  fi

  # Start timecode: stream tag first, then container tag, else unknown.
  tc="$(ffprobe -v error -select_streams v:0 -show_entries stream_tags=timecode \
        -of default=nw=1:nk=1 "$src" | head -n1 || true)"
  if [ -z "$tc" ]; then
    tc="$(ffprobe -v error -show_entries format_tags=timecode \
          -of default=nw=1:nk=1 "$src" | head -n1 || true)"
  fi
  [ -z "$tc" ] && tc="unknown"

  # Channel count of each audio stream, one per line, in stream order.
  # (while-read instead of mapfile so it runs on the bash 3.2 that macOS ships)
  chans=()
  while IFS= read -r line; do
    [ -n "$line" ] && chans+=("$line")
  done < <(ffprobe -v error -select_streams a \
        -show_entries stream=channels -of csv=p=0 "$src")
  if [ "${#chans[@]}" -eq 0 ]; then
    printf "%-40s %-14s %s\n" "$name" "$tc" "no audio"
    continue
  fi

  count=0
  for s in "${!chans[@]}"; do
    n="${chans[$s]}"
    for (( c=0; c<n; c++ )); do
      dest="$out/${name}_s$((s+1))_ch$((c+1)).flac"
      ffmpeg -nostdin -v error -y -i "$src" -map "0:a:$s" \
        -af "pan=mono|c0=c$c" -ar 16000 -c:a flac "$dest"
      count=$((count+1))
    done
  done
  printf "%-40s %-14s %s\n" "$name" "$tc" "$count channel file(s)"
done

exit "$failed"
