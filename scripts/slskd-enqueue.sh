#!/bin/sh
set -eu

event_path=$(printf '%s' "${SLSKD_SCRIPT_DATA:-}" | jq -er '.localDirectoryName // .LocalDirectoryName')
case "$event_path" in
  /data/torrents/slskd/complete/*) path="/downloads/${event_path#/data/torrents/slskd/complete/}" ;;
  /*) echo "Ignoring slskd path outside completed downloads" >&2; exit 0 ;;
  *) path="/downloads/$event_path" ;;
esac

mkdir -p /beets-queue/queue
queue_file=$(mktemp /beets-queue/queue/slskd.XXXXXX)
printf 'slskd\t%s\n' "$path" > "$queue_file"
