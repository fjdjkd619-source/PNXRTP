from pathlib import Path
p=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java')
s=p.read_text()
old='''            var pos=new BlockVector3(x,y,z);
            for(var cursor=tx;cursor!=null&&(base==null||fluid==null);cursor=cursor.parent){
                if(base==null&&cursor.staged.isCached(pos,0))base=cursor.staged.getBlockStateAt(x,y,z,0);
                if(fluid==null&&cursor.staged.isCached(pos,1))fluid=cursor.staged.getBlockStateAt(x,y,z,1);
            }
            if(base==null&&level.isCached(pos,0))base=level.getBlockStateAt(x,y,z,0);
            if(fluid==null&&level.isCached(pos,1))fluid=level.getBlockStateAt(x,y,z,1);'''
new='''            for(var cursor=tx;cursor!=null&&(base==null||fluid==null);cursor=cursor.parent){
                if(base==null)base=cursor.staged.getExactCachedStateOrNull(x,y,z,0);
                if(fluid==null)fluid=cursor.staged.getExactCachedStateOrNull(x,y,z,1);
            }
            if(base==null)base=level.getExactCachedStateOrNull(x,y,z,0);
            if(fluid==null)fluid=level.getExactCachedStateOrNull(x,y,z,1);'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
