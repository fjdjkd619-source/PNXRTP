#!/usr/bin/env python3
import time,os,pathlib,re,subprocess,shutil,socket,json,sys
D=pathlib.Path(__file__).resolve().parent
W=D.parent
root=D/'runtime-payload-final'
java=W/'jdk25/bin/java'
kit=W/'p121-kit'
core=W/'p121-shipwreck-fix/ship-fix-core.jar'
adapter=W/'p121-shipwreck-fix/ship-fix-adapter.jar'
plugin=D/'PNXRTP-1.2.0-P121.jar'
assert not root.exists()
shutil.copytree(kit,root,ignore=shutil.ignore_patterns('.git'))
(root/'engine').mkdir()
shutil.copyfile(core,root/'engine/powernukkitx.jar')
shutil.copyfile(core,root/'powernukkitx.jar')
shutil.copyfile(adapter,root/'plugins/PNX-Terra-1.0.0.jar')
shutil.copyfile(plugin,root/'plugins/PNXRTP.jar')
(root/'plugins/R16StructureRegistry').mkdir(exist_ok=True)
(root/'plugins/PNXRTP').mkdir(exist_ok=True)
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
    s.bind(('127.0.0.1',0));port=s.getsockname()[1]
for n in ('pnx.yml','server.properties'):
    p=root/n;p.write_text(p.read_text().replace('19132',str(port)))
# Explicit bound, disposable world. No change to owner world or kernel artifacts.
setup=subprocess.run([str(java),'-Xmx384m','-XX:ActiveProcessorCount=2','-cp',str(root/'engine/powernukkitx.jar')+':'+str(root/'plugins/PNX-Terra-1.0.0.jar'),'org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',str(root),'20261228'],cwd=root,text=True,capture_output=True)
(D/'prepare-final.log').write_text(setup.stdout+setup.stderr);assert setup.returncode==0
env=os.environ.copy()
for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS'):env.pop(k,None)
result={}
def clean(p):
    return re.sub(r'\x1b\[[0-9;]*m','',p.read_text(errors='replace'))
def wait_for(proc,log,predicate,timeout,desc):
    until=time.monotonic()+timeout
    while proc.poll() is None and time.monotonic()<until:
        text=clean(log)
        if predicate(text):return text
        time.sleep(.5)
    raise RuntimeError(desc+' failed: '+str(proc.poll())+' '+clean(log)[-4000:])
def launch(name,mode):
    log=D/(name+'.log')
    with log.open('wb') as f:
        p=subprocess.Popen([str(java),'-XX:ActiveProcessorCount=3','-Xms512m','-Xmx2560m','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnx.terra.captureGenerationIdentity=true','-jar',str(root/'engine/powernukkitx.jar'),'--disable-ansi'],cwd=root,env=env,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
        def cmd(*lines):
            for line in lines: p.stdin.write((line+'\n').encode())
            p.stdin.flush()
        try:
            wait_for(p,log,lambda t:'Done (' in t and 'PNXRTP 1.2.0:' in t,120,'startup plugin')
            if mode=='fresh':
                cmd('rtpgen start');time.sleep(5);cmd('rtpgen status')
                data=wait_for(p,log,lambda t:'Запросы ядру: 0;' in t,10,'travel idle zero')
                assert 'нет движущихся игроков' in data, data[-1500:]
                result['travelIdleZeroRequests']=True
                cmd('rtpgen mode spawn','rtpgen radius 32','rtpgen speed 4')
            else:
                cmd('rtpgen start')
            started=time.monotonic();last=0;observed=False
            while p.poll() is None and time.monotonic()-started<180:
                if time.monotonic()-last>4:cmd('rtpgen status');last=time.monotonic()
                data=clean(log)
                if mode=='fresh':
                    if re.search(r'COMPLETE\+lighting без hold: [1-9]\d*',data):
                        observed=True;break
                else:
                    if re.search(r'записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): [1-9]\d*',data):
                        observed=True;break
                if 'GENERATION_IDENTITY_REFUSED' in data or 'PNXRTP prefetch paused' in data or 'PNXRTP: LevelDB:' in data:break
                time.sleep(.5)
            result[name+'Observed']=observed
            cmd('rtpgen stop','rtpgen status')
            # Producer stopped. Let the already-issued requests settle so they
            # are not mistaken for cancellation when the server closes.
            for _ in range(20):
                time.sleep(2);cmd('rtpgen status')
                text=clean(log)
                if 'Незавершённые собственные запросы: 0/2' in text.split('Новые запросы остановлены')[-1]:break
            cmd('stop');p.wait(timeout=90)
            result[name+'Exit']=p.returncode
            t=clean(log)
            result[name+'MaxPending']=max(map(int,re.findall(r'Незавершённые собственные запросы: (\d+)/2',t)), default=-1)
            result[name+'StatusTail']=[line for line in t.splitlines() if 'Запросы ядру:' in line or 'записи DONE в LevelDB' in line or 'Незавершённые собственные запросы:' in line][-18:]
            assert observed and p.returncode==0 and 0<=result[name+'MaxPending']<=2,result
        finally:
            if p.poll() is None:
                try:cmd('stop');p.wait(timeout=60)
                except BaseException:p.kill();p.wait(timeout=10)
try:
    launch('fresh-runtime-final','fresh')
    launch('cold-runtime-final','cold')
    result['verdict']='PASS'
except BaseException as e:
    result['verdict']='FAIL';result['error']=str(e);raise
finally:
    (D/'runtime-result-final.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
