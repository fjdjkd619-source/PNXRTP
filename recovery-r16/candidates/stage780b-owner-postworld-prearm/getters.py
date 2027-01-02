import sys,zipfile,hashlib
h=lambda b:hashlib.sha256(b).hexdigest()
def parse(b,targets):
 out={};p=8
 def take(k):
  nonlocal p
  v=int.from_bytes(b[p:p+k],'big');p+=k;return v
 u1=lambda:take(1);u2=lambda:take(2);u4=lambda:take(4)
 cp=[None]*u2();i=1
 while i<len(cp):
  t=u1()
  if t==1:
   ln=u2();cp[i]=(t,b[p:p+ln].decode(errors='replace'));p+=ln
  elif t in (3,4):cp[i]=(t,u4())
  elif t in (5,6):cp[i]=(t,take(8));i+=1
  elif t in (7,8,16,19,20):cp[i]=(t,u2())
  elif t in (9,10,11,12,17,18):cp[i]=(t,u2(),u2())
  elif t==15:cp[i]=(t,u1(),u2())
  else:raise ValueError(t)
  i+=1
 def c(k):
  e=cp[k];t=e[0]
  if t==1:return e[1]
  if t==7:return c(e[1])
  if t==12:return c(e[1])+c(e[2])
  if t in (9,10,11):return c(e[1])+'.'+c(e[2])
  if t in (17,18):return c(e[2])
  return str(e)
 p+=6;cnt=u2();p+=2*cnt
 def attributes():
  nonlocal p
  cnt=u2()
  for k in range(cnt):
   name=c(u2());l=u4();d=b[p:p+l];p+=l;yield name,d
 for _ in range(u2()):p+=6;list(attributes())
 for _ in range(u2()):
  access=u2();nam=c(u2());desc=c(u2());attrs=dict(attributes())
  if nam not in targets:continue
  d=attrs['Code'];code=d[8:8+int.from_bytes(d[4:8],'big')]
  assert len(code)==5 and code[0]==0x2a and code[1]==0xb4 and code[-1]==0xb0;out[nam]=(h(code),c(int.from_bytes(code[2:4],'big')))
 return out

for path,serversha in ((sys.argv[1],"8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b"),(sys.argv[2],"e75f7f2b60289ef28a2fbcbd5b3b013c1241aa2909f2f50a3a887c297a701518")):
 with zipfile.ZipFile(path) as z:
  b=z.read("org/powernukkitx/Server.class");l=z.read("org/powernukkitx/level/Level.class")
  assert h(b)==serversha and h(l)=="1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01"
  assert parse(b,{"getDefaultLevel"})=={"getDefaultLevel":("2483286f66f3cccf8d00a622e131b1672c64ab6afea0a3a95a9097a002351178","org/powernukkitx/Server.defaultLevelLorg/powernukkitx/level/Level;")}
  assert parse(l,{"getGenerator"})=={"getGenerator":("e79d57eb8d6dc0dfbb026dbbe6342e08dc4c772b2aafad9e2abe28af457cd333","org/powernukkitx/level/Level.generatorLorg/powernukkitx/level/generator/Generator;")}
print("P121_STAGE780B_GETTERS_EXACT frozen and traced default Level/generator field-only; no acquisition or attach")
