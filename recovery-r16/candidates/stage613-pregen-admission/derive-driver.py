#!/usr/bin/env python3
"""Derive separate optional plugin-assist A/B driver from Stage608.
The original unassisted workflow and its strict native gate remain unchanged."""
from pathlib import Path
import hashlib,sys
if len(sys.argv)!=3:
    raise SystemExit("usage: derive-driver.py stage608/run.py output-run.py")
source=Path(sys.argv[1]);out=Path(sys.argv[2])
b=source.read_bytes()
assert hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()=='a1d9e447aa68ec02b388e9e89c7d0d33f46016be'
s=b.decode()
def once(a,b):
    global s
    assert s.count(a)==1,("Stage613 driver exact preimage",a[:160],s.count(a))
    s=s.replace(a,b)
once("lazy_pages=os.environ['PNX_LAZY_COLUMN_PAGES'];assert lazy_pages in ('true','false')",
     "lazy_pages=os.environ['PNX_LAZY_COLUMN_PAGES'];assert lazy_pages in ('true','false')\nplugin_assist=os.getenv('PNX_PLUGIN_ASSIST','0');assert plugin_assist in ('0','1')")
once("    if joint is not None and t-joint>=5 and not armed:\n     (root/'.begin-native-motion').write_text('disposable joint real native motion\\n');armed=True;motionLogStart=len(current)",
     "    if joint is not None and t-joint>=5 and not armed:\n"
     "     # In the optional assisted arm only, enter producer mode at the\n"
     "     # actual native-motion barrier. Initial login has no prewarm and\n"
     "     # no extra wait; both arms retain the exact same motion gate.\n"
     "     if plugin_assist=='1':cmd('rtpgen mode travel','rtpgen speed 1','rtpgen start')\n"
     "     (root/'.begin-native-motion').write_text('disposable joint real native motion\\n');armed=True;motionLogStart=len(current)")
once("(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)",
     """# Discretionary plugin evidence is separate from unchanged native motion gates.
def travelEntries(log):
    return [dict(x=int(x),z=int(z),entry=int(n),levelTps=float(tps),atNanos=int(t))
        for x,z,n,tps,t in re.findall(
          r'P121_TRAVEL_REQUEST nearMode=\\w+ target=(-?\\d+),(-?\\d+) nearPlayer=\\w+ entry=(\\d+) levelTps=([0-9.]+) atNanos=(\\d+)',log)]
pre=s[:motionLogStart] if motionLogStart is not None else s
motionText=s[motionLogStart:motionLogEnd] if motionLogStart is not None and motionLogEnd is not None else ''
freshEntries=travelEntries(s)
motionEntries=travelEntries(motionText)
coldEntries=travelEntries(coldText)
status=re.findall(r'P121_TRAVEL_STATUS [^\\n]* nativeEntries=(\\d+) deferred=(\\d+) completed=(\\d+) pending=(\\d+) nativeOutstanding=(\\d+)',s)
result['stage613Plugin']={'assistRequested':plugin_assist=='1','firstLoginUnassisted':'P121_TRAVEL_REQUEST ' not in pre,
    'coldProducerIdle':'P121_TRAVEL_REQUEST ' not in coldText,'freshEntries':freshEntries,'motionEntries':motionEntries,
    'deferred':allLogs.count('P121_TRAVEL_DISPATCH_DEFER '),'statusSamples':len(status),
    'maxPluginNativeOutstanding':max((int(row[4]) for row in status),default=0),
    'positiveAssistanceEntryWitness':bool(motionEntries),
    'malformedEntryMarkers':s.count('P121_TRAVEL_REQUEST ')+coldText.count('P121_TRAVEL_REQUEST ')-len(freshEntries)-len(coldEntries),
    'inactiveProducerEntryViolation':plugin_assist=='0' and ('P121_TRAVEL_REQUEST ' in s or 'P121_TRAVEL_REQUEST ' in coldText)}
(p/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)""")
assert not out.exists(),"refuse overwriting an existing driver"
out.write_text(s)
print("STAGE613_DRIVER_DERIVED native gates unchanged, optional explicit plugin start at motion barrier")
