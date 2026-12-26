"""Offline build helper for the unmodified Beijing stage, Blender 5.0.1."""
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '源码'
STEPS = [
    ('天外来物_纯舞台.blend', 'blender.py', None),
    ('天外来物_舞台精修.blend', '精修/工坊/build.py', 'STAGE_OUT'),
    ('天外来物_多机位校正版.blend', '多机位校正/脚本/v3.py', 'V3_PATH'),
    ('天外来物_近景精修版.blend', '近景精修/脚本/合成工程.py', 'STAGE_V4'),
    ('天外来物_飞船校准版.blend', '飞船校准/脚本/合成.py', 'TWW_V5_OUT'),
]

def contents(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def validate_png(data, path):
    assert data[:8] == bytes.fromhex('89504e470d0a1a0a'), path
    pos = 8
    while pos < len(data):
        size = int.from_bytes(data[pos:pos+4], 'big')
        end = pos + 8 + size
        assert end + 4 <= len(data), path
        assert zlib.crc32(data[pos+4:end]) == int.from_bytes(data[end:end+4], 'big'), path
        pos = end + 4
    assert data[-8:-4] == b'IEND', path

def inputs():
    geometry = gzip.decompress((SRC/'scene.gz').read_bytes())
    mesh = contents(SRC/'scene.json')['meshes']
    assert max(m['start'] + m['count'] for m in mesh) * 32 == len(geometry)
    timeline = contents(SRC/'timeline.json')
    assert len(timeline['shows']) == 55 and len(timeline['cues']) == 671
    assert len(contents(HERE/'飞船校准/脚本/标定.json')) == 7
    assert contents(SRC/'samples.json')
    for _, script, _ in STEPS:
        assert (HERE/script).is_file(), script
    for folder in ['精修/工坊', '多机位校正/脚本', '近景精修/脚本', '飞船校准/脚本']:
        for path in (HERE/folder).glob('*.py'):
            if not path.name.startswith('.'):
                compile(path.read_text(encoding='utf-8-sig'), str(path), 'exec')
        assert (HERE/folder/'中控台.py').is_file(), folder
    for rel in ['精修/工坊/说明.txt', '精修/工坊/ship.py', '多机位校正/使用说明.txt',
                '近景精修/使用说明.txt', '飞船校准/使用说明.txt', '飞船校准/脚本/验收.py',
                '飞船校准/参考/新机位/现场核对.md', '飞船校准/参考/新机位/七机位时间索引.tsv']:
        assert (HERE/rel).stat().st_size > 0, rel
    jpg = [SRC/'art'/f'{i:02}.jpg' for i in range(20)]
    for folder, seq in [('精修/工坊/图形', range(1,18)), ('多机位校正/脚本/画幅', range(14)),
                        ('飞船校准/脚本/画幅', range(34,48))]:
        jpg.extend(HERE/folder/f'{i}.jpg' for i in seq)
    for path in jpg:
        data = path.read_bytes()
        assert data[:2] == b'\xff\xd8' and data[-2:] == b'\xff\xd9', path
    for i in [36,37,38,39,40,41,42,45]:
        path = HERE/'飞船校准/脚本/转播'/f'{i}.png'
        validate_png(path.read_bytes(), path)
    print('检查通过，基础几何共',len(geometry),'字节，贴图',len(jpg)+8,'张。', flush=True)
    return geometry

def main():
    parser = argparse.ArgumentParser(description='在独立目录逐版构建《天外来物》Blender 工程并验收 V5')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check-only', action='store_true', help='检查源码、基础几何与贴图，不写文件')
    mode.add_argument('--extract-only', action='store_true', help='仅还原基础几何，供独立编排导入使用')
    parser.add_argument('--blender', default=os.environ.get('BLENDER_BIN') or shutil.which('blender')
                        or '/Applications/Blender.app/Contents/MacOS/Blender')
    args = parser.parse_args()
    if not __debug__:
        sys.exit('请用标准 Python 模式执行，关闭 -O 或 PYTHONOPTIMIZE。')
    raw = inputs()
    if args.check_only:
        return
    if not args.extract_only and not shutil.which(args.blender):
        sys.exit('请通过 --blender 指定 Blender 可执行文件的完整路径。')
    file = SRC/'scene.bin'
    if file.exists():
        if file.read_bytes() != raw:
            sys.exit('现有 scene.bin 与 scene.gz 不一致。请保留自己的修改，并在新的解压目录中重建。')
    else:
        with file.open('xb') as f:
            f.write(raw)
    del raw
    if args.extract_only:
        print(file)
        return
    dest = Path(tempfile.mkdtemp(prefix='重建-', dir=HERE))
    print('输出目录',dest,flush=True)
    env = os.environ.copy()
    for name in ['STAGE_WIP','PLATES','BUILD','METAL','PYTHONOPTIMIZE']:
        env.pop(name,None)
    common = [args.blender,'--background','--factory-startup','--disable-autoexec']
    src = []
    for filename, script, env_key in STEPS:
        out = dest / filename
        print('生成', filename, flush=True)
        cmd = common + src + ['--python-exit-code','1','-P',str(HERE/script)]
        if env_key:
            env[env_key] = str(out)
        else:
            cmd.extend(['--','--data',str(SRC),'--out',str(out)])
        subprocess.run(cmd,check=True,env=env,cwd=HERE)
        if not out.is_file() or not out.stat().st_size:
            sys.exit('未生成工程 ' + filename)
        src = [str(out)]
    subprocess.run(common + src + ['--python-exit-code','1','-P',str(HERE/'飞船校准/脚本/验收.py')],
                   check=True,env=env,cwd=HERE)
    print('重建及验收完成', src[0])

if __name__ == '__main__':
    main()
