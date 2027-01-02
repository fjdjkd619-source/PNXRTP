"""Read-only coarse host snapshots when driver sees actual Java phase boundary."""
from pathlib import Path
import time

def host_snapshot(cg,cpus):
    stamp=time.time_ns()//1000000
    try:
        stat={k:int(v) for k,v in (l.split() for l in (cg/'cpu.stat').read_text().splitlines())}
        assert set(('usage_usec','nr_periods','nr_throttled','throttled_usec'))<=stat.keys()
        rows={}
        for line in Path('/proc/stat').read_text().splitlines():
            p=line.split()
            if p and p[0] in {f'cpu{i}' for i in cpus}:
                assert len(p)>=9
                rows[p[0]]=[int(v) for v in p[1:9]]
        assert set(rows)=={f'cpu{i}' for i in cpus}
        return {'observedMs':stamp,'cpuStat':stat,'nativeCpuTicks':rows}
    except Exception as e:
        return {'observedMs':stamp,'error':type(e).__name__+': '+str(e)}
