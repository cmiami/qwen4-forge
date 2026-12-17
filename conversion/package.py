"""Repartition oMLX safetensors without decoding or casting the tensor bytes."""
from pathlib import Path
import hashlib, json, shutil, sys

NOTICE = 'Qwen4 Forge: modified InterpreticAI v2, mixed-precision quantization and new shard layout.'
def read_header(f):
    n = int.from_bytes(f.read(8), 'little')
    if not 0 < n < 100_000_000:
        raise ValueError('invalid header')
    return json.loads(f.read(n)), n+8

def copy_tensor(f, count, out=None):
    digest = hashlib.sha256()
    while count:
        data = f.read(min(count, 8<<20))
        if not data:
            raise EOFError()
        digest.update(data)
        if out:
            out.write(data)
        count -= len(data)
    return digest.digest()

def package(src, dest):
    root = Path(__file__).resolve().parents[1]
    dest.mkdir(parents=True, exist_ok=False)
    idx = json.loads((src/'model.safetensors.index.json').read_text())
    groups = [[]]
    size = 0
    for path in sorted(src.glob('*.safetensors')):
        with path.open('rb') as f:
            header, start = read_header(f)
        for key, item in header.items():
            if key == '__metadata__':
                continue
            a,b = item['data_offsets']
            if b-a > 1_950_000_000:
                raise ValueError(key)
            if size+b-a > 1_950_000_000:
                groups.append([])
                size = 0
            groups[-1].append((path,key,start+a,b-a,item))
            size += b-a
    mapping = {}
    for i, group in enumerate(groups,1):
        name = f'model-{i:05}-of-{len(groups):05}.safetensors'
        target = dest/name
        header = {'__metadata__':dict(format='mlx',modification=NOTICE)}
        pos = 0
        for path,key,offset,length,item in group:
            if key in mapping or idx['weight_map'][key]!=path.name:
                raise ValueError(key)
            header[key] = dict(item,data_offsets=[pos,pos+length])
            mapping[key] = name
            pos += length
        raw = json.dumps(header,separators=(',',':')).encode()
        raw += b' '*(-len(raw)%8)
        with target.open('xb') as out:
            out.write(len(raw).to_bytes(8,'little')+raw)
            hashes = []
            for path,key,offset,length,item in group:
                with path.open('rb') as f:
                    f.seek(offset)
                    hashes.append(copy_tensor(f,length,out))
        with target.open('rb') as f:
            if read_header(f)[0] != header or target.stat().st_size>=2**31:
                raise ValueError(name)
            for row,digest in zip(group,hashes):
                if copy_tensor(f,row[3])!=digest:
                    raise ValueError(row[1])
        print('verified',name,flush=True)
    if mapping.keys()!=idx['weight_map'].keys():
        raise ValueError('index mismatch')
    idx['weight_map']=mapping
    idx['metadata'].update(total_size=sum(p.stat().st_size for p in dest.glob('*.safetensors')),modification=NOTICE)
    (dest/'model.safetensors.index.json').write_text(json.dumps(idx,indent=2))
    for f in src.iterdir():
        if f.is_file() and f.suffix in ('.py','.json','.model','.jinja') and f.name not in ('oq_imatrix_report.json','model.safetensors.index.json'):
            if any(x in f.read_bytes() for x in [b'/Users/', b'/Volumes/']):
                raise ValueError('local path in '+f.name)
            shutil.copyfile(f,dest/f.name)
    config = dest/'config.json'
    config.write_text(json.dumps(dict(forge_modification=NOTICE,**json.loads(config.read_text())),indent=2))
    for name in ['LICENSE','NOTICE']:
        shutil.copyfile(root/name,dest/name)
    with (dest/'SHA256SUMS').open('w') as out:
        for p in sorted(dest.iterdir()):
            if p.name!='SHA256SUMS':
                with p.open('rb') as f:
                    print(hashlib.file_digest(f,'sha256').hexdigest(),p.name,sep='  ',file=out)
if __name__=='__main__':
    package(Path(sys.argv[1]),Path(sys.argv[2]))
