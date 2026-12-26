#!/bin/zsh
set -eu
here="${0:A:h}"
bin="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
f="${1:-$here/天外来物_舞台精修.blend}"
if [[ ! -x "$bin" || ! -r "$f" ]]; then
 print -u2 '请检查 Blender 和工程文件的位置。'
 exit 1
fi
exec "$bin" --disable-autoexec "$f" -P "$here/精修/工坊/中控台.py"

