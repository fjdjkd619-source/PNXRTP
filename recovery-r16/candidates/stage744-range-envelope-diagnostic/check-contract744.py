"""Actual mutable-range contract witness with two independent bounded budgets."""
import pathlib,sys
from analyze744 import parse
rows,refused,issues=parse(pathlib.Path(sys.argv[1]).read_text())
assert not issues,issues
startup=[r for r in rows if r['stage']=='startup'];moving=[r for r in rows if r['stage']=='moving']
assert len(startup)==7 and [r['sample'] for r in startup]==[1,2,3,4,6,7,8]
assert len(refused)==1 and refused[0]['stage']=='startup' and refused[0]['sample']==5 and refused[0]['ordinal']==16385
assert refused[0]['reason']=='unsupported-list-or-pin'
assert startup[0]['active']==0 and startup[0]['same'] and startup[1]['active']==2 and not startup[1]['same']
assert startup[2]['bounds']==[(-64,120),(-20,42)] and startup[2]['active']==1 and not startup[2]['same']
assert startup[3]['count']==3 and startup[3]['active']==1 and not startup[3]['same']
assert len(moving)>=2
assert moving[0]['sample']==1 and moving[0]['ordinal']==45057 and moving[0]['active']==1 and not moving[0]['same']
assert moving[-1]['ordinal']==61441 and moving[-1]['active']==0 and moving[-1]['same']
assert moving[-1]['atMs']-moving[0]['atMs']>=500
print('P121_STAGE744_CONTRACT_BUDGET_PASS startup cap=8 exhausted; moving budget reset after exact marker, later paced inactive witness')
