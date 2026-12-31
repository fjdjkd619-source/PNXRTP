from pathlib import Path
P=Path("recovery-r16/candidates")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage576 exact preimage "+a[:130]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=P/"stage423-control-sample-scratch/ControlSampleScratch.java";s=p.read_text()
s=once(s,' private byte[] bytes=new byte[128];',''' private byte[] bytes=new byte[128];
 private ByteBuffer decodeInput=ByteBuffer.wrap(bytes);
 private long numericReads,numericShadows;
 private static final boolean NUMERIC=Boolean.getBoolean("pnxterra.fixture.controlNumericBytes");
 static long readNumber(Path path,boolean unlimited,String label)throws IOException{return LOCAL.get().readFreshNumber(path,unlimited,label);}
 static boolean numericEnabled(){return NUMERIC;}
 record LimitSample(long direct,String fallback){
  long resolve()throws IOException{return fallback==null?direct:parseText(fallback,true,"cgroup v2 limit");}
 }
 static LimitSample readLimit(Path path)throws IOException{
  var self=LOCAL.get();int used=self.readBytes(path);long value=self.canonical(used,true);
  if(value==Long.MIN_VALUE)return new LimitSample(0,self.decode(used));
  self.witness(used,true,"cgroup v2 limit",value);return new LimitSample(value,null);
 }''')
s=once(s,''' private String readFresh(Path path)throws IOException{
  int used=0;''',''' private int readBytes(Path path)throws IOException{
  int used=0;''')
s=once(s,'''    if(used==bytes.length){if(used>=65536)throw new IOException("Oversized cgroup control: "+path);bytes=Arrays.copyOf(bytes,used*2);}''','''    if(used==bytes.length){if(used>=65536)throw new IOException("Oversized cgroup control: "+path);bytes=Arrays.copyOf(bytes,used*2);decodeInput=ByteBuffer.wrap(bytes);}''')
s=once(s,'''  if(chars.capacity()<bytes.length)chars=CharBuffer.allocate(bytes.length);
  chars.clear();decoder.reset();var input=ByteBuffer.wrap(bytes,0,used);''','''  return used;
 }
 private String readFresh(Path path)throws IOException{return decode(readBytes(path));}
 private String decode(int used)throws IOException{
  if(chars.capacity()<bytes.length)chars=CharBuffer.allocate(bytes.length);
  chars.clear();decoder.reset();
  ByteBuffer input;
  if(NUMERIC){decodeInput.clear();decodeInput.limit(used);input=decodeInput;}else input=ByteBuffer.wrap(bytes,0,used);''')
s=once(s,''' private List<Controls> paths(Path root,String membership)throws IOException{''',''' /** Only canonical ASCII nonnegative decimal/"max" uses the direct path.
  * Anything else is decoded from the SAME read, with original trim and
  * Long.parseLong behavior (including plus, unicode, malformed, overflow).
  * No descriptor or numeric quota retained across reads. */
 private long readFreshNumber(Path path,boolean unlimited,String label)throws IOException{
  int used=readBytes(path);long value=canonical(used,unlimited);
  if(value==Long.MIN_VALUE)return parseText(decode(used),unlimited,label);
  witness(used,unlimited,label,value);return value;
 }
 private long canonical(int used,boolean unlimited){
  int a=0,b=used;
  while(a<b&&bytes[a]>=0&&bytes[a]<=32)a++;
  while(b>a&&bytes[b-1]>=0&&bytes[b-1]<=32)b--;
  long value=0;boolean fast=true;
  if(unlimited&&b-a==3&&bytes[a]=='m'&&bytes[a+1]=='a'&&bytes[a+2]=='x')value=-1;
  else if(a==b)fast=false;
  else for(int i=a;i<b;i++){
   int d=bytes[i]-'0';if(d<0||d>9||value>(Long.MAX_VALUE-d)/10){fast=false;break;}
   value=value*10+d;
  }
  return fast?value:Long.MIN_VALUE;
 }
 private void witness(int used,boolean unlimited,String label,long value)throws IOException{
  long n=++numericReads;
  if(numericShadows<128||(n&65535)==0){
   long reference=parseText(decode(used),unlimited,label);
   if(reference!=value)throw new AssertionError("fresh control numeric byte mismatch");
   long sh=++numericShadows;if(sh<=8||sh==128||(sh&127)==0)System.out.println("P121_CONTROL_NUMERIC_SHADOW n="+sh+" thread="+Thread.currentThread().getName());
  }
  if(n<=8||(n&65535)==0)System.out.println("P121_CONTROL_NUMERIC n="+n+" thread="+Thread.currentThread().getName());
 }
 private static long parseText(String text,boolean unlimited,String label)throws IOException{
  if(unlimited&&text.trim().equals("max"))return -1;
  try{long n=Long.parseLong(text.trim());if(n<0)throw new IOException(label+" is negative");return n;}
  catch(NumberFormatException invalid){throw new IOException("Invalid "+label+" value",invalid);}
 }
 private List<Controls> paths(Path root,String membership)throws IOException{''')
p.write_text(s)
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java");s=p.read_text()
s=once(s,'''            String limitText=ControlSampleScratch.read(limitPath).trim();
            long current=parseCgroupBytes(ControlSampleScratch.read(currentPath),"cgroup v2 current");
            found=true;
            if("max".equals(limitText))continue;
            long limit=parseCgroupBytes(limitText,"cgroup v2 limit");''','''            long limit,current;
            if(ControlSampleScratch.numericEnabled()){
                var limitSample=ControlSampleScratch.readLimit(limitPath);
                current=ControlSampleScratch.readNumber(currentPath,false,"cgroup v2 current");
                found=true;limit=limitSample.resolve();if(limit==-1)continue;
            }else{
                String limitText=ControlSampleScratch.read(limitPath).trim();
                current=parseCgroupBytes(ControlSampleScratch.read(currentPath),"cgroup v2 current");
                found=true;if("max".equals(limitText))continue;
                limit=parseCgroupBytes(limitText,"cgroup v2 limit");
            }''')
p.write_text(s)
