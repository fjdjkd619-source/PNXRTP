#!/usr/bin/env python3
"""Independent Stage769 marker predicates and per-entry digests on actual SHA-pinned ZIP."""
import io,zipfile,json,hashlib,sys
def verify(data):
    assert len(data)==28416763 and hashlib.sha256(data).hexdigest()=='0b31565e5133796e74a29ccd12d3c5c97dd2722f7aa11f50193d32e10f7c10ab'
    z=zipfile.ZipFile(io.BytesIO(data));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==35
    r=json.loads(z.read('paired-stage769.json'));out={}
    assert r['seed']==20261228 and r['order']==['on','off']
    for a in ('off','on'):
        out[a]={}
        for p in ('fresh','resume','mixed','mixed-resume'):
            v=r['arms'][a][p]
            m=v['stage762Diagnostic']; base=v['pipelineMarkers']; st=v['statusDiagnostic']
            assert bool(base)==(p in ('fresh','mixed'))
            assert not m['abandoned']
            if a=='off' or p=='fresh': assert not m['reads'] and not m['results']
            elif p=='mixed':
                assert [row['coords'] for row in m['reads']]==[24,24,24] and [row['accepted'] for row in m['results']]==[True,True,False]
                assert m['results'][-1]['tick']<min(row[0] for row in base)
            else:
                n=4 if p=='resume' else 6
                assert 0<len(m['reads'])<=n and len(m['reads'])==len(m['results']) and all(row['accepted'] for row in m['results'])
            out[a][p]={'statusMinTPS':st['minSampleGlobalTps'],'maxMemoryPercent':st['maxSampleMemoryPercent'],'stage738FirstTick':min((row[0] for row in base),default=None),'markersRecomputed':True,'nativeEntriesPerSecond':v.get('nativeEntriesPerSecond')}
    return {'order':r['order'],'additionalMarkerChecks':out,'entryCount':len(z.namelist()),'entryHashes':{n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}}
if __name__=='__main__':
    assert len(sys.argv)==2
    with open(sys.argv[1],'rb') as f: r=verify(f.read())
    print(json.dumps(r,sort_keys=True,indent=2))
