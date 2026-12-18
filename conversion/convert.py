"""Convert one verified InterpreticAI source without loading all shards together."""
import argparse, hashlib, json, logging
from pathlib import Path
from safetensors import safe_open
from omlx.oq import quantize_oq_streaming

def verify_source(src):
    for row in (Path(__file__).parent/'source.sha256').read_text().splitlines():
        expected, name = row.split('  ',1)
        with (src/name).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=expected:
                raise ValueError('unexpected source file '+name)
    permitted={r.split('  ',1)[1] for r in (Path(__file__).parent/'source.sha256').read_text().splitlines()}
    for p in src.iterdir():
        if p.suffix in ('.py','.safetensors','.json') and p.name not in permitted:
            raise ValueError('additional source file '+p.name)

def validate(stage):
    weights=json.loads((stage/'model.safetensors.index.json').read_text())['weight_map']
    if not all(any(fragment in k for k in weights) for fragment in ('mtp.', 'vision_tower.')):
        raise ValueError('missing vision or MTP tensors')
    for name in set(weights.values()):
        with safe_open(stage/name,framework='np') as f:
            if set(f.keys())!={k for k,v in weights.items() if v==name}:
                raise ValueError('weight index mismatch '+name)
    print('Verified',len(weights),'tensors in',len(set(weights.values())),'files')

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s')
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('edition',choices=['oQ3h','oQ4h','oQ4e','oQ5e','oQ5h'])
    ap.add_argument('--calibration',type=Path,default=Path('calibration.npz'))
    args=ap.parse_args()
    src=args.source.resolve()
    out=args.output.resolve()
    if out.exists(): raise FileExistsError(out)
    verify_source(src)
    stage=out.with_name('.'+out.name+'.building')
    quantize_oq_streaming(str(src),str(stage),oq_level=int(args.edition[2]),enhanced=True,
        hadamard=args.edition.endswith('h'),preserve_mtp=True,stream_calibration=True,
        trust_remote_code=True,imatrix_cache_path=str(args.calibration.resolve()))
    validate(stage)
    stage.rename(out)
