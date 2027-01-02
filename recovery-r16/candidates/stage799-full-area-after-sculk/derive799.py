#!/usr/bin/env python3
"""Stage799 extra post-run observer only. Never edit the original full-area driver."""
import hashlib,pathlib,shutil,json
O=pathlib.Path('build705/saved-area-driver')
S=pathlib.Path(__file__).resolve().parent
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def patch(s,replacements):
    old=s
    for a,b in replacements:
        assert s.count(a)==1,a;s=s.replace(a,b,1)
    back=s
    for a,b in reversed(replacements):
        assert back.count(b)==1,b;back=back.replace(b,a,1)
    assert back==old
    return s
before={p.name:h(p.read_text()) for p in O.glob('*.py')}
assert before['run.py']=='1b208d0e014348573ed74327573a78bf5f161a2575bdac7f8f602b5ae2a7af4b'
assert before['saved_area.py']=='bec2b41064f217a84eb785c9daff7d7d31e543f5458da798132492c65d673433'
assert before['strict.py']=='f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107'
a=(O/'authority.py').read_text()
assert a==(S.parent/'stage796-saved-area-compaction-repeat/authority.py').read_text()
aa=patch(a,[
 ("self.max_event=0","self.max_event=0;self.targetWitnesses=[]"),
 ("                r.data(1048576)\n            physics=r.count(2_000_000)",
  "                body=r.data(1048576)\n                if pos==(-13,-26,-478):\n                    self.targetWitnesses.append({'seq':s,'anchor':[x,z],'feature':feature,'structure':structure,'origin':[ox,oy,oz],'rotation':rot,'ordinal':ordinal,'pos':list(pos),'type':name,'nbtHex':body.hex(),'nbtSHA':sha(body)})\n            physics=r.count(2_000_000)"),
 ("'uniqueLogicalIdentities':{str(k):len(v) for k,v in hist.ids.items()}}",
  "'uniqueLogicalIdentities':{str(k):len(v) for k,v in hist.ids.items()},'targetWitnesses':hist.targetWitnesses}")
])
# Exact same read-only witness parser as Stage798, no native probe or driver derives here.
assert h(aa)=='8c625a2bbb3689d7c465508b9654226d1a08ba8ab7411ee4704963cf1d3d2afd'
compile(aa,'authority_target.py','exec')
p=O/'authority_target.py';assert not p.exists();p.write_text(aa)
for n in ('target_support.py','gate798.py'):
    dest=O/n;assert not dest.exists();shutil.copyfile(S.parent/'stage798-native-sculk-direct-target'/n,dest)
for n in ('prior799.py','gate799.py'):
    dest=O/n;assert not dest.exists();shutil.copyfile(S/n,dest)
assert before=={n:h((O/n).read_text()) for n in before}
print(json.dumps({'unchangedOriginalPythonFiles':before,'targetAuthoritySHA256':h(aa),'authorityInverse':True,
                  'noOriginalDriverOrGateEdits':True,'nativeProbeInstalled':False,'productionAcceptance':False}))
