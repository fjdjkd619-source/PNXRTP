import pathlib,sys
source,target=map(pathlib.Path,sys.argv[1:])
old="try{a=begin(level.isClosing());}catch(RuntimeException ignored){/* observer declines */}"
new="try{if(OwnerPersistenceGuard779b.permit(level))a=begin(false);}catch(RuntimeException ignored){/* observer declines */}"
s=source.read_text();assert s.count(old)==1
d=s.replace(old,new,1);assert d.count(new)==1 and d.replace(new,old,1)==s
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(d)
print('P121_STAGE779B_SOURCE_INVERSE scheduled guard only, exact')
