from pathlib import Path
p=Path("recovery-r16/candidates/stage423-control-sample-scratch/ControlSampleScratch.java")
s=p.read_text()
a=' private byte[] bytes=new byte[128];'
b=' private byte[] bytes=new byte[128];\n private long reads;'
assert s.count(a)==1;s=s.replace(a,b)
a='  chars.flip();return chars.toString();'
b='''  chars.flip();
  long n=++reads;if(n==1||(n&65535)==0)System.out.printf("P121_CONTROL_SCRATCH n=%d thread=%s%n",n,Thread.currentThread().getName());
  return chars.toString();'''
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
