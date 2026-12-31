import json,sys,collections
j=json.load(open(sys.argv[1]))['recording']['events']
kinds=collections.Counter(); threads=collections.Counter(); leaf=collections.Counter(); inclusive=collections.Counter(); alloc=collections.Counter(); waits=collections.Counter(); gc=collections.Counter()
for e in j:
 t=e['type'];v=e['values'];kinds[t]+=1
 th=v.get('sampledThread') or v.get('eventThread') or {};name=th.get('javaName') or th.get('osName') or '?'
 frames=[]
 for f in (v.get('stackTrace') or {}).get('frames',[]):
  m=f.get('method') or {};c=m.get('type') or {}
  frames.append((c.get('name') or '?').replace('/','.')+'.'+(m.get('name') or '?'))
 if t.endswith('GarbageCollection'):
  gc[str(v.get('name'))]+=1
 if t.endswith('ExecutionSample') or t.endswith('NativeMethodSample'):
  threads[name]+=1
  if name.startswith('ComputeThreadPool') or name=='main':
   category='compute' if name.startswith('ComputeThreadPool') else 'main'
   if frames:leaf[category+' '+frames[0]]+=1
   for f in set(frames):inclusive[category+' '+f]+=1
 if t.endswith('ObjectAllocationSample'):
  cls=(v.get('objectClass') or {}).get('name') or '?';alloc[cls]+=int(v.get('weight') or 0)
 if t.endswith('ThreadPark') or t.endswith('JavaMonitorEnter'):
  if name.startswith('ComputeThreadPool') or name=='main':waits[name+' '+(frames[0] if frames else '?')]+=1
print(json.dumps({'events':kinds,'sampleThreads':threads,'leaf':leaf.most_common(45),'inclusive':inclusive.most_common(70),'allocationWeightsNotRSS':alloc.most_common(30),'waitEventCount':waits.most_common(30),'gc':gc},indent=2))
assert sum(threads.values())>0 and any(k.startswith('ComputeThreadPool') for k in threads),'missing actual compute sample'
