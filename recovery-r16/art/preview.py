#!/usr/bin/env python3
"""Draw actual authored voxel faces and audit walkable routes. Not in-game screenshots."""
import argparse, json, math, collections
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from architecture import DESIGNS
# Deliberately approximate colors of real native material identifiers; no external texture assets.
PALETTE={'air':(0,0,0),'smooth_quartz':(225,227,221),'quartz_bricks':(189,197,196),'quartz_pillar':(225,220,204),'stone_bricks':(116,124,134),'polished_andesite':(162,168,173),'polished_deepslate':(62,71,82),'deepslate_tiles':(55,58,66),'polished_basalt':(80,83,91),'blue_stained_glass':(47,93,164),'cyan_stained_glass':(76,166,185),'light_blue_stained_glass':(126,199,223),'dark_prismarine':(38,97,103),'prismarine_bricks':(92,162,155),'sea_lantern':(224,248,244),'gold_block':(224,177,74),'amethyst_block':(153,101,197),'purple_stained_glass':(154,111,205),'moss_block':(115,143,80),'azalea_leaves':(83,126,60),'flowering_azalea_leaves':(129,154,90),'dark_oak_planks':(110,77,52),'stripped_dark_oak_log':(103,77,56),'water':(58,111,180),'pink_petals':(228,156,190),'smooth_sandstone':(212,188,153),'cut_copper':(169,104,75),'calcite':(235,231,211),'bookshelf':(124,82,57),'lantern':(238,179,93),'bricks':(156,91,78),'mossy_stone_bricks':(107,128,100),'glass':(180,221,233),'snow_block':(244,248,252)}

def route_audit(v):
    # Flat native-like background: below Y=0 solid, other unwritten cells empty.
    # Record explicitly carved interior paths separately from native placement.
    x0,y0,z0,x1,y1,z1=v.bounds();r=v.radius; lo=v.low
    blocked=v.a>1; blocked[:0-lo] |= v.a[:0-lo]==0
    supported=blocked[:-2] & ~blocked[1:-1] & ~blocked[2:]
    coords={(int(x-r),int(y+lo+1),int(z-r)) for y,z,x in zip(*np.where(supported)) if x0<=x-r<=x1 and z0<=z-r<=z1}
    def neighbors(p):
        x,y,z=p
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            for dy in (0,-1,1):
                q=(x+dx,y+dy,z+dz)
                if q in coords:
                    if dy==1 and v.at(x,y+2,z)>1:continue
                    if dy==-1 and v.at(q[0],y+1,q[2])>1:continue
                    yield q
    goals={g[0]:tuple(g[1:]) for g in v.goals}; start=next(iter(goals.values()));seen={start} if start in coords else set();q=collections.deque(seen)
    while q:
        for n in neighbors(q.popleft()):
            if n not in seen:seen.add(n);q.append(n)
    return {'flat_walkable_cells':len(coords),'reachable_from_entry':len(seen),'goals':[{'label':k,'position':list(p),'walkable':p in coords,'reachable':p in seen} for k,p in goals.items()],'note':'closed geometry on flat synthetic terrain; full Bedrock movement and natural terrain not tested'}

def render(v,path,angle=0,compact=False,max_pixels=900):
    coords=[(x,y,z,m) for x,y,z,m in v.entries() if m!='air']; rot=lambda x,z: ((x,z),(-z,x),(-x,-z),(z,-x))[angle%4]
    mapping={(rx,y,rz):m for x,y,z,m in coords for rx,rz in (rot(x,z),)}
    xs=[x for x,y,z in mapping];zs=[z for x,y,z in mapping];ys=[y for x,y,z in mapping]
    scale=min(8,max_pixels/max(1,max(xs)-min(xs)+max(zs)-min(zs)))
    def pj(x,y,z):return ((x-z)*0.866*scale,(x+z)*0.5*scale-y*scale)
    corners=[pj(x,y,z) for x in (min(xs),max(xs)+1) for y in (min(ys),max(ys)+1) for z in (min(zs),max(zs)+1)]
    minx=min(p[0] for p in corners);miny=min(p[1] for p in corners);maxx=max(p[0] for p in corners);maxy=max(p[1] for p in corners)
    padding=42;size=(math.ceil(maxx-minx)+2*padding,math.ceil(maxy-miny)+2*padding)
    # Calm dark atmospheric background makes silhouettes and stonework readable.
    img=Image.new('RGB',size,(24,37,48));d=ImageDraw.Draw(img)
    for y in range(size[1]):
        t=y/max(1,size[1]); d.line((0,y,size[0],y),fill=(int(30+20*t),int(48+14*t),int(64+12*t)))
    def project(p):a,b=pj(*p);return (round(a-minx+padding),round(b-miny+padding))
    def tone(c,mul,x,y,z):
        texture=(((x*73856093)^(y*19349663)^(z*83492791))&7)-3
        return tuple(max(0,min(255,round(i*mul+texture))) for i in c)
    # Draw visible physical faces back-to-front along the view vector (1,1,1).
    for (x,y,z),mat in sorted(mapping.items(),key=lambda kv:(sum(kv[0]),kv[0][1],kv[0][0])):
        c=PALETTE.get(mat,(158,145,130))
        if (x+1,y,z) not in mapping:
            poly=[(x+1,y,z),(x+1,y+1,z),(x+1,y+1,z+1),(x+1,y,z+1)];d.polygon([project(p) for p in poly],fill=tone(c,.73,x,y,z))
        if (x,y,z+1) not in mapping:
            poly=[(x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)];d.polygon([project(p) for p in poly],fill=tone(c,.87,x,y,z))
        if (x,y+1,z) not in mapping:
            poly=[(x,y+1,z),(x+1,y+1,z),(x+1,y+1,z+1),(x,y+1,z+1)];d.polygon([project(p) for p in poly],fill=tone(c,1.05,x,y,z))
    img.save(path)
    return img

def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    report={};images=[]
    for sid,fn in list(DESIGNS.items())[:5]:
        v=fn();report[sid]=route_audit(v);print(sid,report[sid]);im=render(v,a.out/(sid+'.png'));images.append((sid,im))
    (a.out/'routes.json').write_text(json.dumps(report,indent=2)+'\n')
    W=1500;H=1480;sheet=Image.new('RGB',(W,H),(18,28,40));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',29);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    d.text((35,28),'FANTASY R16  /  ARCHITECTURE STUDY 01',font=font,fill=(227,238,237));d.text((36,72),'Actual block geometry • palette approximation • no shaders or concept-art substitution',font=small,fill=(142,178,188))
    labels={'fantasy_star_dome':'ASTERION  /  OBSERVATORY','fantasy_astral_gate':'MOONWEAVER  /  GATE','fantasy_ancient_sanctuary':'DAWNWATER  /  SANCTUARY','fantasy_ancient_city':'AURELIAN CROWN  /  CITY','fantasy_ashen_sky_observatory':'CINDER ORRERY  /  SKY KEEP'}
    for i,(sid,im) in enumerate(images):
        row=i//3;col=i%3;cell=500 if row==0 else 750;im.thumbnail((cell-36,590),Image.Resampling.LANCZOS);x=col*cell+(cell-im.width)//2;y=110+row*680+(570-im.height)//2;sheet.paste(im,(x,y));d.text((col*cell+20,690+row*680),labels.get(sid,sid),font=small,fill=(232,235,227));d.text((col*cell+20,716+row*680),'Authored voxel sample — not a game screenshot',font=small,fill=(142,178,188))
    sheet.save(a.out/'contact.png')
if __name__=='__main__':main()
