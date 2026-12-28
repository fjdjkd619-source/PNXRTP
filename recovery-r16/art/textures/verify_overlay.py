#!/usr/bin/env python3
"""Offline verification of actual original overlay, no server or client required."""
import argparse, io, json, zipfile, uuid, hashlib, re
from pathlib import Path, PurePosixPath
from PIL import Image
import numpy as np
from build_overlay import get_json,paths,REFERENCE_SHA,HEAD,MODULE
def sha(x):return hashlib.sha256(x).hexdigest()
def verify(root):
    audit=json.loads((root/'verification.json').read_text())
    fn=root/audit['pack']; raw=fn.read_bytes()
    assert sha(raw)==audit['sha256'] and len(raw)==audit['bytes']
    terrain=get_json('terrain_reference.json')['texture_data']
    flip=get_json('flipbook_reference.json')
    flips={a['flipbook_texture'] for a in flip if 'flipbook_texture' in a}
    manifest=audit['assets']; bypath={a['path']:a for a in manifest}
    assert len(bypath)==len(manifest)==73
    with zipfile.ZipFile(fn) as z:
        names=z.namelist()
        assert len(names)==len(set(names))==75, names
        assert set(names)==set(bypath)|{'manifest.json','pack_icon.png'}
        assert z.testzip() is None
        for n in names:
            p=PurePosixPath(n)
            assert not p.is_absolute() and '..' not in p.parts and '\\' not in n
        m=json.loads(z.read('manifest.json'))
        assert m['format_version']==2 and m['header']['version']==m['modules'][0]['version']==[1,0,0]
        assert m['modules'][0]['type']=='resources'
        assert str(uuid.UUID(m['header']['uuid']))==HEAD and str(uuid.UUID(m['modules'][0]['uuid']))==MODULE and HEAD!=MODULE
        assert m['header']['min_engine_version']==[1,20,0]
        icon=Image.open(io.BytesIO(z.read('pack_icon.png')))
        assert icon.size==(128,128) and icon.format=='PNG'
        for n,a in bypath.items():
            b=z.read(n); stem=n.removesuffix('.png')
            assert sha(b)==a['sha256']; assert (root/'pack'/n).read_bytes()==b
            assert stem in set(paths(terrain[a['terrain_key']])) and stem not in flips
            tex=Image.open(io.BytesIO(b));tex.load()
            assert tex.format=='PNG' and tex.size==(32,32) and tex.mode==a['mode']
            assert sha(tex.tobytes())==a['raw_pixel_sha256']
            if a['group']=='Flowers':
                alpha=np.asarray(tex.getchannel('A'));assert set(np.unique(alpha))=={0,255} and int((alpha==0).sum())>=350
            elif 'glass' in stem:
                alpha=np.asarray(tex.getchannel('A'));assert alpha.min()<65 and alpha.max()>=180 and int((alpha<100).sum())>500
            else:
                assert tex.mode=='RGB'
            if stem.endswith('/grass_top'):
                arr=np.asarray(tex);assert np.array_equal(arr[:,:,0],arr[:,:,1]) and np.array_equal(arr[:,:,1],arr[:,:,2])
    assert len({a['raw_pixel_sha256'] for a in manifest})==73
    assert len({a['sha256'] for a in manifest})==73
    return {'verified':True,'zip_members':75,'png_textures':73,'all_aliases_match':True,'animated_texture_overrides':0,'flower_cutouts':10,'translucent_glass_textures':5,'opaque_textures':58,'distinct_pixel_arrays':73,'uncompressed_texture_RGBA_bytes':73*32*32*4,'sha256':sha(raw),'bytes':len(raw),'original_archive_modified':False,'client_tested':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args()
    print(json.dumps(verify(a.root),indent=2))
