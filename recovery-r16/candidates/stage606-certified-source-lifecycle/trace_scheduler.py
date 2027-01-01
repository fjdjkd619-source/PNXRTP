"""Fixture only, exact source callsite transforms after the normal baseline build."""
import sys
from pathlib import Path
src=Path(sys.argv[1])
out=Path(sys.argv[2])
s=src.read_text()
T='org.powernukkitx.level.generator.State5Trace'
U='org.powernukkitx.level.generator.SourceTrace'
def once(a,b):
 global s
 if s.count(a)!=1:raise AssertionError(('Stage603 exact scheduler source callsite',a[:100],s.count(a)))
 s=s.replace(a,b)
once('                targets.put(target,barrier);','                targets.put(target,barrier);\n                '+T+'.event("REGISTER",target.x(),target.z(),Integer.toString(expected.size));')
once('        if(barrier.completedCount!=barrier.envelope.size)return;\n        barrier.ready.complete(null);','        if(barrier.completedCount!=barrier.envelope.size)return;\n        '+T+'.event("BARRIER_READY",barrier.target.x(),barrier.target.z(),Integer.toString(barrier.envelope.size));\n        barrier.ready.complete(null);')
# All counts and sampled coordinates are read under the existing lock from the actual barrier bitset.
# No requester calls, geometry recomputation, journal queries or new ownership.
once('            activeRequesterCalls += missing.size();','''            if ('''+T+'''.enabled() && (barrier.retryPolls==1 || (barrier.retryPolls&3L)==0)) {
                StringBuilder observed=new StringBuilder();
                int sampled=0;
                for(int bit=barrier.completedAnchors.nextClearBit(0);bit<barrier.envelope.size&&sampled<4;bit=barrier.completedAnchors.nextClearBit(bit+1)){
                    ChunkPos pos=barrier.envelope.at(bit);
                    if(sampled++>0)observed.append(';');
                    observed.append(pos.x()).append(',').append(pos.z());
                }
                '''+T+'''.event("MISSING",barrier.target.x(),barrier.target.z(),"count="+(barrier.envelope.size-barrier.completedCount)+"/active="+activeSessions+"/inflight="+acceptedRequestsStillInFlight+"/retry="+missing.size()+"/coords="+(observed.length()==0?"none":observed));
            }
            activeRequesterCalls += missing.size();''')
# Exact sole accepted source snapshot. Only copy coordinate under existing lock; actual
# native observations occur after unlock, bounded once per source per 500ms.
once('        List<ChunkPos> inFlightSamples;', '        List<ChunkPos> inFlightSamples;\n        ChunkPos soleTrace=null;')
once('                '+T+'.event("MISSING",barrier.target.x(),barrier.target.z(),"count="+(barrier.envelope.size-barrier.completedCount)+"/active="+activeSessions+"/inflight="+acceptedRequestsStillInFlight+"/retry="+missing.size()+"/coords="+(observed.length()==0?"none":observed));', '''                '''+T+'''.event("MISSING",barrier.target.x(),barrier.target.z(),"count="+(barrier.envelope.size-barrier.completedCount)+"/active="+activeSessions+"/inflight="+acceptedRequestsStillInFlight+"/retry="+missing.size()+"/coords="+(observed.length()==0?"none":observed));
                if(barrier.envelope.size-barrier.completedCount==1&&activeSessions==0&&acceptedRequestsStillInFlight==1&&missing.isEmpty())
                    soleTrace=barrier.envelope.at(barrier.completedAnchors.nextClearBit(0));''')
once('        if (report) {','''        if(soleTrace!=null&&'''+U+'''.shouldSample(soleTrace.x(),soleTrace.z())){
            long traceBegin=System.nanoTime();
            try {
                String diagnostic=requester.describe(soleTrace);
                long traceEnd=System.nanoTime();
                '''+U+'''.snapshot(soleTrace.x(),soleTrace.z(),traceBegin,traceEnd,diagnostic);
            }catch(RuntimeException refused){'''+U+'''.snapshotFailed(soleTrace.x(),soleTrace.z(),refused.getClass().getSimpleName());}
        }
        if (report) {''')
out.write_text(s)
print('P121_SOURCE_EXACT_SCHEDULER_SOURCE calls=1,1,1,1,1,1')
