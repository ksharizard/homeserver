#!/bin/sh
set -eu

[ "${Lidarr_EventType:-}" = "AlbumDownload" ] || exit 0
[ -n "${Lidarr_AddedTrackPaths:-}" ] || exit 0

mkdir -p /beets-queue/queue
old_ifs=$IFS
IFS='|'
for path in $Lidarr_AddedTrackPaths; do
  case "$path" in
    /data/media/music/*) path="/music/${path#/data/media/music/}" ;;
    /data/media/music) path=/music ;;
    /music/*|/music) ;;
    *) echo "Ignoring Lidarr path outside the configured music library" >&2; continue ;;
  esac
  queue_file=$(mktemp /beets-queue/queue/lidarr.XXXXXX)
  printf 'lidarr\t%s\n' "$path" > "$queue_file"
done
IFS=$old_ifs
