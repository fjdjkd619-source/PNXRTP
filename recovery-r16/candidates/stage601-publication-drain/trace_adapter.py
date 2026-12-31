"""Instrument only copies of the already-transformed production sources."""
from pathlib import Path
import sys
S=Path(sys.argv[1])
OUT=Path(sys.argv[2])
def once(s,a,b):
    if s.count(a)!=1: raise AssertionError(('Stage601 exact source callsite',a[:140],s.count(a)))
    return s.replace(a,b)
T='org.powernukkitx.level.generator.CorePublicationTrace'
def event(kind,target,detail='0'):
    return f'{T}.event("{kind}",{target}.x(),{target}.z(),{detail});'
def section(s,start,end,old,new):
    a=s.index(start); b=s.index(end,a+len(start))
    return s[:a]+once(s[a:b],old,new)+s[b:]
p=S/'crosschunk/runtime/PnxGenerationJournalRuntime.java'
s=p.read_text()
a='scheduledTargetPersistence.add(target);'
s=section(s,'public synchronized boolean scheduleTargetPersistence(','public synchronized void clearScheduledTargetPersistence(',a,f'{T}.scheduled(target.x(),target.z(),scheduledTargetPersistence.add(target),scheduledTargetPersistence.size());')
a='        activePersistOperations++;'
s=section(s,'public synchronized void beginTargetPersistence(','public synchronized void endTargetPersistence(',a,a+'\n        '+event('PERSIST_START','target','activePersistOperations'))
a='            scheduledTargetPersistence.remove(target);'
s=section(s,'public synchronized boolean clearPendingFinalization(','public synchronized boolean discardStaleFinalization(',a,a+'\n            '+event('OWNER_CLEAR','target'))
a='        activePersistOperations--;'
s=section(s,'public synchronized void endTargetPersistence(','/** Bounded closure',a,a+'\n        '+event('PERSIST_END','target','activePersistOperations'))
(OUT/p.name).write_text(s)
p=S/'crosschunk/finalize/ChunkFinalizationCoordinator.java'
s=p.read_text()
a='        long timingBegin=System.nanoTime();'
s=once(s,a,a+'\n        '+event('DIGEST_START','prepared.target'))
a='        long timingPreEnd=System.nanoTime();'
s=once(s,a,a+'\n        '+event('DIGEST_END','prepared.target'))
a='        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, prepared.target, prepared.digest))) return;'
s=once(s,a,'        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, prepared.target, prepared.digest))) {\n            '+event('ACK_REUSED','prepared.target')+'\n            return;\n        }')
a='            current.saveDurably();'
s=once(s,a,a+'\n            '+event('NATIVE_SAVE','prepared.target'))
a='            long timingNativeEnd=System.nanoTime();'
s=once(s,a,a+'\n            '+event('INTENTS_END','prepared.target'))
a='            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));'
s=once(s,a,a+'\n            '+event('ACK_DURABLE','prepared.target'))
(OUT/p.name).write_text(s)
print('P121_PUBLICATION_TRACE_EXACT_ADAPTER runtime=4 coordinator=6')
