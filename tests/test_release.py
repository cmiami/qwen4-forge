from pathlib import Path
import json,hashlib,tempfile,unittest
from conversion import package, download
class Release(unittest.TestCase):
    def test_binary_round_trip(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t)
            header=json.dumps({'mtp.test':{'shape':[2],'dtype':'BF16','data_offsets':[0,4]}}).encode()
            header+=b' '*(-len(header)%8)
            raw=b'\0\xfb\0\xf0'
            (src/'a.safetensors').write_bytes(len(header).to_bytes(8,'little')+header+raw)
            (src/'config.json').write_text('{}')
            (src/'model.safetensors.index.json').write_text(json.dumps(dict(metadata={},weight_map={'mtp.test':'a.safetensors'})))
            package.package(src,src/'release')
            download.base=(src/'release').as_uri()+'/'
            download.fetch(src/'release/SHA256SUMS',src/'check')
            self.assertEqual(next((src/'check').glob('*.safetensors')).read_bytes()[-4:],raw)
            (src/'check/config.json').write_text('unexpected')
            with self.assertRaises(ValueError):
                download.fetch(src/'release/SHA256SUMS',src/'check')
    def test_profiles(self):
        for f in Path('profiles').glob('*.json'):
            p=json.loads(f.read_text())
            self.assertTrue(p['qwen4_ple_ssd_offload'])
            if p.get('dflash_enabled'):
                self.assertFalse(p['mtp_enabled'] or p['moe_expert_offload_enabled'])
    def test_release_lists(self):
        for f in Path('models').glob('*.sha256'):
            files={}
            for line in f.read_text().splitlines():
                digest,name=line.split('  ',1)
                self.assertRegex(digest,'^[a-f0-9]{64}$')
                self.assertEqual(Path(name).name,name)
                self.assertNotIn(name,files)
                files[name]=digest
            for name in ('LICENSE','NOTICE','config.json','model.safetensors.index.json'):
                self.assertIn(name,files)
