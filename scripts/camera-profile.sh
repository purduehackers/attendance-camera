#!/usr/bin/env bash
# Transfer just the profile tools to the Pi. Default to a read-only mode check.
set -euo pipefail
usage() {
  echo "Usage: $0 USER@PI [vga90|vga-max|1080p30] [--apply]" >&2
  exit 2
}
[[ $# -ge 1 && $# -le 3 && $1 != -* ]] || usage
target=$1
profile=${2:-vga90}
case "$profile" in vga90|vga-max|1080p30) ;; *) usage ;; esac
case "${3:-}" in --apply|'') ;; *) usage ;; esac
root=$(cd "$(dirname "$0")/.." && pwd)
dir=$(ssh "$target" 'mktemp -d /tmp/attendance-profile.XXXXXXXXXX')
[[ $dir =~ ^/tmp/attendance-profile\.[a-zA-Z0-9]{10}$ ]] || exit 1
cleanup() {
  ssh "$target" rm -f "$dir/render_config.py" "$dir/switch_profile.py" '&&' rmdir "$dir" || true
}
trap cleanup EXIT
scp -q "$root/apps/camera/src/render_config.py" "$root/apps/camera/src/switch_profile.py" "$target:$dir/"
if [[ ${3:-} == --apply ]]; then
  ssh -t "$target" sudo python3 -B "$dir/switch_profile.py" "$profile" --apply
else
  ssh "$target" python3 -B "$dir/switch_profile.py" "$profile"
fi
