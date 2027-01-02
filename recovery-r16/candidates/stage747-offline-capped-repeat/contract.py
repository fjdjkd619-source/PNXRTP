#!/usr/bin/env python3
"""Stage747 local source/fixture resource gate contracts, no actual cgroup changes."""
import ast,copy,hashlib,subprocess
from pathlib import Path
from types import SimpleNamespace
def verify(source,base):
    original=ast.parse(base);candidate=ast.parse(source)
    def functions(tree):
        return {node.name:ast.dump(node,include_attributes=False) for node in tree.body if isinstance(node,ast.FunctionDef)}
    a,b=functions(original),functions(candidate)
    # The independent stopped-WAL and raw/ACK proof, CRC/version/sequence, config
    # replacement and status diagnostics are literally identical ASTs.
    for name in ('sha','exact_replace','crc','stopped_native','status_summary'):
        assert a[name]==b[name]
    assert hashlib.sha1(('blob %d\0'%len(base.encode())).encode()+base.encode()).hexdigest()=='a40ec376639a38748747a1cd8cec300b1b152415'
    selected=[node for node in candidate.body if isinstance(node,ast.FunctionDef) and node.name in ('stopped_group_proof','actual_java_membership','cgroup_limits')]
    selected += [node for node in candidate.body if isinstance(node,ast.Assign) and [t.id for t in node.targets if isinstance(t,ast.Name)]==['LIMITS']]
    assert len(selected)==4
    env={}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<stage747-resource-contracts>','exec'),env)
    proof=env['stopped_group_proof'];limits=env['LIMITS']
    assert limits=={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
    def sample(usage):
        return {'limits':dict(limits),'events':{'populated':0},'memoryPeakBytes':1234,'swapCurrentBytes':0,'memoryEvents':{'oom':0,'oom_kill':0,'oom_group_kill':0},'cpuStat':{'usage_usec':usage}}
    before,after=sample(0),sample(10)
    proof(before,after)
    negatives=[(0,'limits','cpu.max','max 100000'),(1,'limits','memory.max','max'),(1,'limits','memory.swap.max','1'),
               (0,'events','populated',1),(1,'events','populated',1),(1,'memoryPeakBytes',None,0),(1,'memoryPeakBytes',None,6442450945),
               (1,'swapCurrentBytes',None,1),(0,'memoryEvents','oom',1),(1,'memoryEvents','oom_kill',1),(1,'memoryEvents','oom_group_kill',1),(1,'cpuStat','usage_usec',0)]
    count=0
    for side,key,sub,value in negatives:
        pair=[copy.deepcopy(before),copy.deepcopy(after)]
        if sub is None:pair[side][key]=value
        else:pair[side][key][sub]=value
        try:proof(*pair)
        except AssertionError:count+=1
        else:raise AssertionError(('accepted invalid resource proof',side,key,sub,value))
    assert count==len(negatives)
    # Pure mock of /proc and cgroup observations. Do not execute shell/privilege operations.
    class Group:
        name='pnx-r16-stage747-contract'
        def __truediv__(self,key):
            assert key=='cgroup.procs';return SimpleNamespace(read_text=lambda:'100\n200\n')
    group=Group();membership={100:'0::/'+group.name,200:'0::/'+group.name}
    executables={100:'java',200:'bash'};affinity={100:[0,1,2],200:[0,1,2]}
    actual=dict(limits)
    class FakePath:
        def __init__(self,path):self.path=path;self.pid=int(path.split('/')[2])
        def resolve(self,strict=False):
            assert strict;return SimpleNamespace(name=executables[self.pid])
        def read_text(self):
            assert self.path.endswith('/cgroup');return membership[self.pid]+'\n'
    env.update(Path=FakePath,cgroup_read=lambda g:dict(actual),os=SimpleNamespace(sched_getaffinity=lambda pid:affinity[pid]))
    java=env['actual_java_membership'];assert java(group,[0,1,2])=={'limits':limits,'cpuAffinity':[0,1,2],'actualJavaExecutable':True}
    for mapping,key,v in [(executables,100,'bash'),(executables,200,'java'),(membership,100,'0::/'),(actual,'memory.max','max'),(affinity,100,[0,1,2,3])]:
        previous=mapping[key];mapping[key]=v
        try:java(group,[0,1,2])
        except AssertionError:count+=1
        else:raise AssertionError(('accepted wrong Java membership',key,v))
        finally:mapping[key]=previous
    assert count==17
    shell=[n.value for n in ast.walk(candidate) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'P121_STAGE747_CGROUP_ATTACHED; shift' in n.value]
    assert len(shell)==1 and 'printf "%s\\n" "$$"' in shell[0] and 'test "$(cat /proc/$$/cgroup)"' in shell[0] and 'exec "$@"' in shell[0]
    subprocess.run(['bash','-n','-c',shell[0]],check=True)
    print("P121_STAGE747_LOCAL_RESOURCE_CONTRACT_PASS negative=17 exactPriorWalParser=true nativeCgroupNotRun=true")
if __name__=='__main__':
    here=Path(__file__).resolve().parent
    verify((here/'offline-native.py').read_text(),(here.parent/'stage742-offline-overlap-repeat'/'offline-native.py').read_text())
