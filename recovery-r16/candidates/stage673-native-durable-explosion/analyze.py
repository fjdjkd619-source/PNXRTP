from pathlib import Path
import re,sys,json
root=Path(sys.argv[1])
def parse(path):
    if not path.exists(): return []
    out=[]
    for line in path.read_text(errors='replace').splitlines():
        p=re.search(r'(P121_STAGE673_\w+)\s+(.*)',line)
        if p:
            out.append((p[1],dict(re.findall(r'(\w+)=([^\s]+)',p[2]))))
    return out
def select(rows,kind,phase=None):
    return [v for k,v in rows if k=='P121_STAGE673_'+kind and (phase is None or v.get('phase')==phase) and v.get('x')=='1' and v.get('z')=='0']
def cell(r): return tuple(r.get(k) for k in ('lx','y','lz','layer'))
def hashes(r): return cell(r),r.get('actualStateHash')
def result(mode):
    p=root/mode/'server.log'; rows=parse(p)
    raw=p.read_text(errors='replace') if p.exists() else ''
    before=select(rows,'COMPARE','before_save');after=select(rows,'COMPARE','after_injection')
    read=select(rows,'COMPARE','raw'); writes=select(rows,'WRITE','controlled_native_explosion')
    native=[r for r in writes if 'org.powernukkitx.level.Explosion#explodeB' in r.get('stack','') and r.get('pending')=='true' and r.get('available')=='false']
    rawcells={(cell(r),r.get('actualStateHash')) for r in select(rows,'CELL','raw')}
    attributable=[r for r in native if (cell(r),r.get('nextHash')) in rawcells]
    return dict(injectBefore=select(rows,'INJECT','before'),injectAfter=select(rows,'INJECT','after'),before=before,after=after,raw=read,nativeWrites=len(native),matching=attributable,
                invalid=[v for k,v in rows if k=='P121_STAGE673_TRACE_INVALID'],
                halt='HALTED' in raw, mismatch='projected-cell hash mismatch' in raw,
                ack=any('P121_REFINED_ACK_PROOF' in l and re.search(r'(?:\bx=1\s+z=0\b|\btarget=1,0\b)',l) for l in raw.splitlines()))
d={m:result(m) for m in ['off','on']}
a,b=d['off'],d['on']
def zero(rows): return any(r.get('diff')=='0' for r in rows)
def positive(rows): return any(int(r.get('diff','0'))>0 for r in rows)
d['diagnosticPositive']=bool(not a['invalid'] and not b['invalid'] and not a['injectBefore'] and zero(a['raw']) and a['ack'] and len(b['injectBefore'])==len(b['injectAfter'])==1 and zero(b['before']) and positive(b['after']) and positive(b['raw']) and b['matching'] and b['halt'] and b['mismatch'] and not b['ack'])
(root/'stage673-native-attribution.json').write_text(json.dumps(d,indent=2))
print('P121_STAGE673_DIAGNOSTIC',json.dumps(d,indent=2))
assert d['diagnosticPositive'], 'Missing controlled exact native mutation witness; inconclusive. Never release.'
