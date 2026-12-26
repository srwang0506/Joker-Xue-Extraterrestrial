"""Restore verified private release attachments. No personal token handling."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil,hashlib,subprocess,sys,argparse
root=Path(__file__).resolve().parent
repo='srwang0506/Joker-Xue-Extraterrestrial'
tag='v5.0.0'
files={'blend':('Extraterrestrial-Stage-V5.blend','Blender/天外来物_飞船校准版.blend'),
       'video':('Extraterrestrial-V5-10min.mp4','天外来物_飞船校准版_10分钟.mp4'),
       'preview':('Extraterrestrial-V5-36s.mp4','天外来物_飞船校准版_36秒预览.mp4')}
def sha(p):
    check=hashlib.sha256()
    with p.open('rb') as stream:
        for part in iter(lambda: stream.read(1024*1024),b''): check.update(part)
    return check.hexdigest()
def main():
    parser=argparse.ArgumentParser(description='通过已登录的 GitHub CLI 下载并校验附件。也可离线导入已下载的文件。')
    parser.add_argument('item',nargs='?',choices=['all',*files],default='all')
    parser.add_argument('--from-dir',type=Path,help='指定已下载的英文文件所在目录')
    parser.add_argument('--verify-only',action='store_true',help='只检查本地文件')
    args=parser.parse_args()
    checks={k:v for v,k in (s.split(None,1) for s in (root/'SHA256SUMS').read_text().splitlines() if s)}
    for key,(asset,local) in files.items():
        if args.item not in ('all',key):continue
        dst=root/local
        p=args.from_dir/asset if args.from_dir else dst
        if args.verify_only or dst.exists():
            path=p if args.verify_only else dst
            if not path.is_file() or sha(path)!=checks[asset]:sys.exit('缺失或校验未通过，保留原文件 '+str(path))
            print('校验通过',path.name); continue
        dst.parent.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory(dir=dst.parent) as tmp:
            saved=Path(tmp)/asset
            if args.from_dir:shutil.copyfile(p,saved)
            else:
                if not shutil.which('gh'):sys.exit('请先登录 GitHub CLI，或下载附件后使用 --from-dir 指定目录')
                subprocess.run(['gh','release','download',tag,'-R',repo,'-p',asset,'-D',tmp],check=True)
            if sha(saved)!=checks[asset]:sys.exit('附件校验失败 '+asset)
            if dst.exists():sys.exit('目标已存在，保留原文件 '+str(dst))
            saved.rename(dst)
            print('已校验并还原',dst.name)
if __name__=='__main__':main()
