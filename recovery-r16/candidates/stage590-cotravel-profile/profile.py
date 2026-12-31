import json,sys,collections,re
j=json.load(open(sys.argv[1]))['recording']['events']
kinds=collections.Counter(); threads=collections.Counter(); leaf=collections.Counter(); inclusive=collections.Counter(); alloc=collections.Counter(); waits=collections.Counter(); gc=collections.Counter();durations=collections.Counter();origins=collections.Counter()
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
  origin=next((f for f in frames if f.startswith(('org.powernukkitx.','com.dfsek.'))),'?')
  origins[name+' '+origin]+=int(v.get('weight') or 0)
  cls=(v.get('objectClass') or {}).get('name') or '?';alloc[cls]+=int(v.get('weight') or 0)
 if t.endswith('ThreadPark') or t.endswith('JavaMonitorEnter'):
  if name.startswith('ComputeThreadPool') or name=='main':
   origin=next((f for f in frames if f.startswith(('org.powernukkitx.','com.dfsek.'))),'?')
   waits[name+' '+origin]+=1
   d=v.get('duration','PT0S')
   m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?([0-9.]+)S',d)
   if m:durations[name+' '+origin]+=3600*int(m[1] or 0)+60*int(m[2] or 0)+float(m[3])
print(json.dumps({'events':kinds,'sampleThreads':threads,'leaf':leaf.most_common(45),'inclusive':inclusive.most_common(70),'allocationWeightsNotRSS':alloc.most_common(30),'waitEventCount':waits.most_common(30),'waitSeconds':durations.most_common(40),'allocationOriginWeightNotRSS':origins.most_common(40),'gc':gc},indent=2))
assert sum(threads.values())>0 and any(k.startswith('ComputeThreadPool') for k in threads),'missing actual compute sample'
