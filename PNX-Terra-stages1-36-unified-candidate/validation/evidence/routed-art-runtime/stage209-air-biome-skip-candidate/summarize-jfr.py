import sys,collections,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);top=collections.Counter();project=collections.Counter();ancestry=collections.Counter();threads=collections.Counter()
name='';frames=[];inside=False
def accept():
 if 'ComputeThreadPool' not in name and name!='main':return
 threads[name]+=1
 if frames:top[frames[0]]+=1
 q=[x for x in frames if x.startswith('org.powernukkitx.terra.crosschunk.journal')]
 if q:project[q[0]]+=1
 for label,needle in [('preflight','JournalShardedIndex.preflightBatch'),('publish','JournalShardedIndex.publishShard'),('target-last','PlacementJournal.publishLastTargetPlacementIndexes'),('group','PlacementJournal.appendPlacementGroupForTest'),('generator','TerraGenerator'),('noise','Noise'),('terrain','generateChunkData')]:
  if any(needle in x for x in frames):ancestry[label]+=1
for line in sys.stdin:
 l=line.strip()
 if l.startswith('sampledThread = "'):name=l.split('"')[1]
 elif l=='stackTrace = [':inside=True
 elif l==']':inside=False
 elif l=='}':accept();name='';frames=[];inside=False
 elif inside and '(' in l:frames.append(l.split('(')[0])
r={'scope':'timed first 180 seconds isolated candidate server, sample counts only','threads':dict(threads),'top':top.most_common(30),'journalTop':project.most_common(25),'ancestry':dict(ancestry),'jfrSHA256':hashlib.sha256(p.read_bytes()).hexdigest()}
print(json.dumps(r,indent=2))
