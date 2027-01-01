#!/usr/bin/env python3
"""Reuse exact Stage711b driver. Add only a passive Java class observation agent."""
from pathlib import Path
import importlib.util,os,sys,hashlib
old=Path(__file__).resolve().parents[1]/'stage711b-exact-certificate-cloud-pair/run.py'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='d63f95f4bc24e3775fdd2b96788d3a159a7992e7768dc578a54639adad3e5030'
spec=importlib.util.spec_from_file_location('stage711b',old)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
original=m.run_args
agent=Path('Stage711cOriginAgent.jar').resolve();assert agent.is_file()
def wrapped(cg,cpus,argv):
    if '-jar' in argv and any(str(x).startswith('-Dpnxterra.stage711.phase=') for x in argv):
        phase=[str(x).split('=',1)[1] for x in argv if str(x).startswith('-Dpnxterra.stage711.phase=')]
        assert phase in (['fresh'],['cold'])
        arm=[str(x).split('=',1)[1] for x in argv if str(x).startswith('-Dpnxterra.stage711.expressionScratch=')]
        assert arm in (['true'],['false'])
        out=Path('pair-evidence').resolve()/('on' if arm==['true'] else 'off')/(phase[0]+'-origins')
        assert out.parent.is_dir() and not out.exists()
        argv=[argv[0],'-javaagent:'+str(agent)+'='+str(out),*argv[1:]]
    return original(cg,cpus,argv)
m.run_args=wrapped
sys.exit(m.main())
