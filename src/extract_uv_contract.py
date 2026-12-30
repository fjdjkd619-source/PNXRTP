"""One-time derive *texture coordinate data*, not models or textures, from pinned Bedrock model descriptions."""
import json
from pathlib import Path
def read(p):
 j=json.loads(p.read_text())
 if 'minecraft:geometry' in j:return j['minecraft:geometry'][0]
 k,v=next((k,v) for k,v in j.items() if isinstance(v,dict) and k.startswith('geometry.'))
 return dict(v,description={'identifier':k,'texture_width':v.get('texturewidth'),'texture_height':v.get('textureheight')})
def contract(root):
 out={}
 for p in root.glob('*.json'):
  g=read(p);desc=g['description'];w,h=desc.get('texture_width'),desc.get('texture_height')
  bones=g['bones']
  if p.stem=='pufferfish':
   j=json.loads(p.read_text());bones=[dict(b,name=b['name']) for k,v in j.items() if isinstance(v,dict) and k.startswith('geometry.') for b in v['bones']];desc['identifier']='geometry.pufferfish.small/mid/large.v1.8 (shared atlas)'
  if p.stem=='sheep':
   # Legacy inherited 64x64 atlas (confirmed actual native sheep.tga size).
   j=json.loads(p.read_text());w=h=64
   bones=[dict(b,name='sheared_'+b['name']) for b in j['geometry.sheep.sheared.v1.8']['bones']]+[dict(b,name='wool_'+b['name']) for b in j['geometry.sheep.v1.8:geometry.sheep.sheared.v1.8']['bones']]
   desc['identifier']='geometry.sheep.v1.8 + geometry.sheep.sheared.v1.8'
  if p.stem=='villager_v2':w=h=64 # target native villager2/villager.png atlas dimensions
  if p.stem=='witch':
   inherited=read(root/'villager.json')['bones']; replaced={b['name']:b for b in bones}
   bones=[replaced.pop(b['name'],b) for b in inherited]+list(replaced.values())
  if not w or not h:continue
  faces=[];seen=set();errors=[]
  for b in bones:
   if b.get('neverRender'):continue
   for idx,cube in enumerate(b.get('cubes',[])):
    uv=cube.get('uv');sz=cube['size'];name=b['name']; dx,dy,dz=sz
    if isinstance(uv,list):
     u,v=uv; boxes={'east':(u,v+dz,dz,dy),'north':(u+dz,v+dz,dx,dy),'west':(u+dz+dx,v+dz,dz,dy),'south':(u+dz+dx+dz,v+dz,dx,dy),'up':(u+dz,v,dx,dz),'down':(u+dz+dx,v,dx,dz)}
    elif isinstance(uv,dict):
     boxes={key:(*x['uv'],*x.get('uv_size',(0,0))) for key,x in uv.items()}
    else:continue
    for side,(u,v,x,y) in boxes.items():
     if x==0 or y==0:continue
     a,bx=sorted([u,u+x]);q,by=sorted([v,v+y]); box=tuple(round(i) for i in (a,q,bx,by))
     if box[0]<0 or box[1]<0 or box[2]>w or box[3]>h:errors.append((name,side,box));continue
     if box in seen:continue
     seen.add(box);faces.append([name,idx,side,*box])
  out[p.stem]={'geometry':desc['identifier'],'size':[w,h],'faces':faces,'out_of_bounds':errors}
 return out
if __name__=='__main__':
 p=Path(__file__).parent; x=contract(p.parent/'references/models');(p/'uv_layout.json').write_text(json.dumps(x,separators=(',',':'),sort_keys=True)+'\n')
 print([(k,len(v['faces']),len(v['out_of_bounds'])) for k,v in sorted(x.items())])
