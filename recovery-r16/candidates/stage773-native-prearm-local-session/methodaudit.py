#!/usr/bin/env python3
"""Compare normalized actual original/candidate LoginHandler and route-only class method disassembly."""
import subprocess,sys,re,json,pathlib,zipfile
old,new,oldprobe,newprobe=map(pathlib.Path,sys.argv[1:])
def methods(cp,name):
    x=subprocess.check_output(['javap','-p','-s','-c','-classpath',str(cp),name],text=True)
    sections={};key=None;body=[]
    def finish():
        if key is not None:
            assert key not in sections,key
            sections[key]=re.sub(r'#\d+','#CP','\n'.join(body)).strip()
    for line in x.splitlines():
        # javap top-level signature has exactly two spaces; code lines are indented more deeply.
        if (re.match(r'^  \S.*\(.*\).*;$',line) or line=='  static {};'):
            finish();key=line.strip();body=[]
        elif key is not None and (line.startswith('    ') or not line.strip()):
            body.append(line)
    finish()
    assert sections,name
    return sections
p='org.powernukkitx.network.process.handler.LoginHandler'
def compare(a,b,name,allowed):
    before=methods(a,name);after=methods(b,name)
    unchanged=[];changed=[]
    for k in sorted(set(before)|set(after)):
        if before.get(k)==after.get(k):unchanged.append(k)
        else:
            assert allowed(k), (name,k)
            changed.append(k)
    return {'unchanged':unchanged,'changed':changed}
def permit(k):
    n=k.split('(')[0].split()[-1]
    return n in {'handle','validate','applyChain','completeLogin','offLoop','failLogin'} or n.startswith('lambda$offLoop$')
report={p:compare(old,new,p,permit)}
for suf in ['$ChainOutcome','$ClientJwtValidationResult','$ClientOutcome','$Credentials','$ThrowingSupplier']:
    report[p+suf]=compare(old,new,p+suf,lambda k:False)
for q in sorted(oldprobe.glob('NativeTerraOfflineSpawnProbe$*.class')):
    n=q.stem
    if n.startswith('NativeTerraOfflineSpawnProbe$1'):continue
    assert (newprobe/q.name).is_file()
    report[n]=compare(oldprobe,newprobe,n,lambda k:False)
assert len(report[p]['unchanged'])>=5 and report[p]['changed']
print('P121_STAGE773_NORMALIZED_METHOD_PROOF',json.dumps({'classes':report,'normalization':'javap -p -s -c, replace CP index only; source inverse separately; not raw-bytecode equality'},sort_keys=True))
