#!/usr/bin/env python3
"""Check optional private arithmetic envelopes with the actual packaged TerraScript parser and real Java numeric function."""
import argparse,hashlib,itertools,os,subprocess,sys,tempfile,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'tools'))
import generate_bounds_profiles as g
from scoped_block_proof import analyze
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--adapter',required=True,type=Path);p.add_argument('--core',required=True,type=Path);a=p.parse_args()
addon='addons/Terra-structure-terrascript-loader-1.2.0-BETA+016961c19-all.jar'
with tempfile.TemporaryDirectory(prefix='r16-scoped-arithmetic-') as tmp:
 t=Path(tmp);j=t/'real-parser.jar'
 with zipfile.ZipFile(a.adapter) as z:j.write_bytes(z.read(addon))
 cp=os.pathsep.join(map(str,[j,a.adapter.resolve(),a.core.resolve(),t]))
 subprocess.run(['javac','-proc:none','-cp',cp,'-d',str(t),str(here/'ScopedArithmeticWitness.java')],check=True)
 cases=['10-2*3+4','10-2*3-4','10-(2*3)+4','10-(2*3+4)','(10-2)*3+4','round(0.49999999999999994)','round(-0.5)','round(1.5)']
 for x,y,z in itertools.product('+-*/',repeat=3):
  cases+=['16'+x+'3'+y+'2'+z+'1','16'+x+'(3'+y+'2)'+z+'1','(16'+x+'3)'+y+'(2'+z+'1)']
 check=[]
 for e in cases:
  try:b=analyze('block('+e+',0,0,"minecraft:stone",true);','numeric-witness',g).writes.x
  except g.AnalysisError as exc:
   if 'division by interval containing zero' in str(exc):continue
   raise
  check.append(e+'\t'+str(float(b.low))+'\t'+str(float(b.high)))
 print('Nested parser SHA-256:',hashlib.sha256(j.read_bytes()).hexdigest(),flush=True)
 subprocess.run(['java','-XX:ActiveProcessorCount=1','-cp',cp,'ScopedArithmeticWitness'],input='\n'.join(check)+'\n',text=True,check=True)
