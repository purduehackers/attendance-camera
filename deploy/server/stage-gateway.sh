#!/usr/bin/env bash
# Build a new release directory without touching the active service or its data.
set -euo pipefail
if [[ $# != 1 || -z $1 ]]; then
  echo "Usage: $0 NEW_RELEASE_DIRECTORY" >&2
  exit 2
fi
root=$(cd "$(dirname "$0")/../.." && pwd)
umask 077
mkdir -- "$1"
release=$(cd "$1" && pwd)
cd "$root"
mkdir -p "$release/apps/dashboard" "$release/apps/gateway"
cp package.json bun.lock "$release/"
cp -R apps/dashboard/{package.json,built} "$release/apps/dashboard/"
cp -R apps/gateway/{package.json,src} "$release/apps/gateway/"
bun install --cwd "$release" --filter attendance-gateway --frozen-lockfile --production --ignore-scripts
