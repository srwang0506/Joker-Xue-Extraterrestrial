#!/bin/zsh
set -eu
here="${0:A:h}"
bin="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$bin" ]]; then
 print -u2 '请检查 Blender 的位置。'
 exit 1
fi
if (( $# > 0 )); then
  project="${1:A}"
else
  project=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "选择中控台导出的编排" of type {"public.json", "json"})') || exit 0
fi
[[ -r "$project" ]] || exit 1
tmp=$(/usr/bin/mktemp -d "$here/精修/导入.XXXXXXXX")
trap '/bin/rm -f "$tmp/base.blend" "$tmp/._base.blend"; /bin/rmdir "$tmp" || true' EXIT
export STAGE_OUT="$here/天外来物_精修编排_$(date +%Y%m%d_%H%M%S).blend"
unset STAGE_WIP PLATES BUILD
"$bin" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "$here/blender.py" -- --data "$here/../源码" --timeline "$project" --out "$tmp/base.blend"
"$bin" --background --factory-startup --disable-autoexec "$tmp/base.blend" --python-exit-code 1 -P "$here/精修/工坊/build.py"
print "新工程保存在 $STAGE_OUT"

