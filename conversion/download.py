"""Fetch a published edition using a trusted manifest from this checkout."""
from pathlib import Path
import argparse,hashlib,os,urllib.request,shutil
def fetch(src,directory):
    dest=Path(directory)
    dest.mkdir(parents=True,exist_ok=True)
    with open(src) as manifest:
        for line in manifest:
            digest,name=line.rstrip().split('  ',1)
            if Path(name).name!=name or name in ('.','..'):
                raise ValueError(name)
            target=dest/name
            if target.is_symlink():raise ValueError('symlink '+name)
            if target.exists():
                with target.open('rb') as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()==digest:continue
                raise ValueError(f'Unexpected existing file {name}. Choose a new directory.')
            temp=target.with_suffix(target.suffix+'.part')
            if temp.is_symlink():raise ValueError('symlink '+name)
            with urllib.request.urlopen(base+name,timeout=120) as resp,temp.open('wb') as f:
                shutil.copyfileobj(resp,f,1024*1024)
            with temp.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                    raise ValueError('checksum mismatch '+name)
            os.replace(temp,target)
            print('verified',name,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('edition',choices=['oQ4e','oQ3h','oQ4h','oQ5e','oQ5h'])
    ap.add_argument('output')
    args=ap.parse_args()
    base=f'https://github.com/cmiami/qwen4-forge/releases/download/v0.1.0-{args.edition}/'
    fetch(Path(__file__).resolve().parents[1]/'models'/(args.edition+'.sha256'),args.output)
