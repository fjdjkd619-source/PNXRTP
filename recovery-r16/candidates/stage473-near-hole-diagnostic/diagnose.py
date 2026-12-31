from pathlib import Path
import collections as C
import json,re
for path in sorted(Path("evidence").rglob("server.log")):
    lines=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',path.read_text(errors='replace')).splitlines()
    players={}
    active=None
    for line in lines:
        m=re.search(r'R16_MOTION_POS name=(\S+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) flying=(true|false)',line)
        if m:
            active=m[1] if m[5]=='true' and abs(float(m[3])-130)<4 else None
            continue
        m=re.search(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*)\]',line)
        if not m or active is None: continue
        r=players.setdefault(active,{'samples':0,'ready':C.Counter(),'sent':C.Counter(),'demand':C.Counter(),'holes':C.Counter(),'waiting':C.Counter(),'sent_wait':C.Counter(),'age':[],'complete_not_sent':0})
        r['samples']+=1;r['ready'][int(m[3])]+=1;r['sent'][int(m[4])]+=1;r['demand'][int(m[5])]+=1
        for hole in re.split(r', (?=-?\d+,-?\d+:)',m[6]):
            if not hole:continue
            h=re.match(r'(-?\d+),(-?\d+):([^/]+)/r([^/]+)/d([01])/s([01])/q([^/]+)/queued([^/]+)/drive([^/]+)/wait(.*)/age(.*)',hole)
            if not h:
                r['holes']['UNPARSED '+hole[:100]]+=1
                continue
            st,role,demand,sent,request,queued,drive,wait,age=h.groups()[2:]
            r['holes'][f'{st}|role={role}|demand={demand}|sent={sent}']+=1
            if sent=='0':
                normalized_wait=re.sub(r'-?\d+,-?\d+@','neighbor@',wait)
                r['waiting'][f'{request}|queued={queued}|drive={drive}|wait={normalized_wait}']+=1
                if st=='COMPLETE':r['complete_not_sent']+=1
                try:r['age'].append(int(age))
                except ValueError:pass
            else:r['sent_wait'][st+'|'+wait]+=1
    out={}
    for name,r in players.items():
        age=sorted(r.pop('age'))
        r['agePct']=[age[int((len(age)-1)*p)] for p in [.5,.9,.99]] if age else []
        out[name]={k:(v.most_common(15) if isinstance(v,C.Counter) else v) for k,v in r.items()}
    print('NEAR_DIAGNOSTIC',path,json.dumps(out,separators=(',',':')))
    assert out and all(x['samples']>10 for x in out.values())
