#!/bin/sh
set -eu

# Project toolchains may change PATH; the harness keeps its image-owned interpreter.
name=${0##*/}
case "$name" in
  codex | copilot | pi)
    exec /opt/lastshot/bin/node "/opt/lastshot/harness/bin/$name" "$@"
    ;;
  claude)
    exec /opt/lastshot/harness/bin/claude "$@"
    ;;
  *)
    echo "unknown Lastshot harness: $name" >&2
    exit 64
    ;;
esac
