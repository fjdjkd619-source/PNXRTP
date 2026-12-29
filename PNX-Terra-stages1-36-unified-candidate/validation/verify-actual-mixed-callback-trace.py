#!/usr/bin/env python3
"""Independent exact captured callback state -> native schedule rows.
Repeat and offline gravity digest comparisons are separate from trace validity."""
import argparse,collections,json,pathlib
def read(p):return [r.split('\t') for r in p.read_text().splitlines()]
def main():
 p=argparse.ArgumentParser()
 for n in ('previous','current','prediction','output'):p.add_argument(n,type=pathlib.Path)
 a=p.parse_args();current=read(a.current/'real-terra-mixed-capture.tsv');previous=read(a.previous/'real-terra-mixed-capture.tsv')
 trace=read(a.current/'real-terra-mixed-callback-trace.tsv');diff=[r for r in current if r[0]=='DIFF'];schedules=[r for r in current if r[0]=='SCHEDULE']
 expected=[];origins=collections.Counter();last_tick=-1
 for r in trace:
  assert len(r)==10
  origin,tick,x,y,z,layer,state,encoded,index,count=r;tick=int(tick);index=int(index);count=int(count)
  assert origin in ('direct','synchronous','actor') and tick>=last_tick and index==len(expected)
  assert layer=='0' and (int(x)//16,int(z)//16) in ((0,0),(0,1),(1,0),(1,1))
  assert -64<=int(y)<=319
  last_tick=tick;origins[origin]+=1
  if state in ('minecraft:water','minecraft:flowing_water','minecraft:lava','minecraft:flowing_lava'):
   assert count==1
   expected.append(['SCHEDULE',x,y,z,layer,state,encoded,'30' if 'lava' in state else '5','0','true'])
  else:
   assert state in ('minecraft:air','minecraft:stone','minecraft:granite','minecraft:gravel','minecraft:magma') and count==0
 assert origins['direct']==546 and expected==schedules
 diffs={tuple(r[1:5]):r for r in diff}
 assert len(diffs)==len(diff)
 stale=[r for r in schedules if tuple(r[1:5]) in diffs and r[6]!=diffs[tuple(r[1:5])][8]]
 assert all(r[5] in ('minecraft:water','minecraft:flowing_water') and diffs[tuple(r[1:5])][7]=='minecraft:gravel' for r in stale)
 mult=lambda rows:collections.Counter(map(tuple,rows))
 same_diff=mult(diff)==mult([r for r in previous if r[0]=='DIFF'])
 previous_schedules=[r for r in previous if r[0]=='SCHEDULE'];ordered_match=schedules==previous_schedules
 a_sched=mult(schedules);b_sched=mult(previous_schedules)
 schedule_delta=sum((a_sched-b_sched).values())+sum((b_sched-a_sched).values())
 predicted_diff=mult(read(a.prediction/'predicted-diff.tsv'))==mult(diff)
 predicted_terrain=sorted(read(a.prediction/'predicted-terrain.tsv'))==sorted(read(a.current/'real-terra-mixed-terrain.tsv'))
 result={'traceExact':True,'callbacks':len(trace),'origins':origins,'schedules':len(schedules),'uniqueSchedules':len(a_sched),'staleCheckedSchedules':len(stale),'uniqueStale':len(mult(stale)),'repeatDiffExact':same_diff,'repeatScheduleMultisetDelta':schedule_delta,'repeatScheduleOrderExact':ordered_match,'independentPredictedDiffExact':predicted_diff,'independentPredictedFullTerrainExact':predicted_terrain,'scope':'actual capture only, no seal/ACK/publication; stale rows retained for later native identifier check'}
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 assert same_diff and predicted_diff and predicted_terrain and ordered_match
if __name__=='__main__':main()
