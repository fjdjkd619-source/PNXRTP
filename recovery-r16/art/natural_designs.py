"""Natural landmark authoring: varied irregular silhouettes, connected geology and wood.
No architecture count; deterministic source positions, actual voxel maps serialized by architecture.py.
"""
from __future__ import annotations
import math
from architecture import Voxels, AIR, STONE, MOSS, LEAF, LEAF2, LOG, LIGHT

def h(x,y,z):
    return ((x*73856093 ^ y*19349663 ^ z*83492791)&0xffff)/65535

def leaf_cluster(v,cx,cy,cz,rx,ry,rz,theme=0):
    for y in range(cy-ry,cy+ry+1):
        for z in range(cz-rz,cz+rz+1):
            for x in range(cx-rx,cx+rx+1):
                q=((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
                n=.11*math.sin(x*.71+z*.55)+.09*math.cos(z*.93+y*.7)
                if q>1+n or v.at(x,y,z)>1:continue
                if q>.76 and h(x,y,z)<.06:continue
                m='oak_leaves' if theme==0 else LEAF if theme==1 else LEAF2
                if h(x,y,z)<.08:m=LEAF2
                v.set(x,y,z,m)

def elder_crown_lobe(v,cx,cy,cz,rx,ry,rz,theme=0):
    """Layered ragged oak foliage: broad crown, hanging skirts and irregular edges."""
    for y in range(cy-ry-2,cy+ry+2):
        for z in range(cz-rz-2,cz+rz+2):
            for x in range(cx-rx-2,cx+rx+2):
                if v.at(x,y,z)>1:continue
                q=((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
                # Several scales avoid the spherical/checkered silhouette of an ellipsoid.
                r=.19*math.sin(x*.31+z*.48)+.12*math.cos(z*.65-y*.37)+.08*math.sin(y*.92+x*.67)
                taper=.08 if y>cy+ry*.55 else 0
                if q>1+r-taper:continue
                if q>.72 and h(x,y,z)<.11:continue
                m='oak_leaves' if theme==0 else LEAF if theme==1 else LEAF2
                if h(x,y,z)<.06:m=LEAF2
                v.set(x,y,z,m)


def thick_branch(v,points,m='oak_log'):
    for a,b,r in points:
        steps=max(abs(b[k]-a[k]) for k in range(3));steps=max(1,steps)
        for t in range(steps+1):
            x,y,z=[round(a[k]+(b[k]-a[k])*t/steps) for k in range(3)]
            for dy in range(-r,r+1):
                for dz in range(-r,r+1):
                    for dx in range(-r,r+1):
                        if dx*dx+dy*dy+dz*dz<=r*r:v.set(x+dx,y+dy,z+dz,m)

def elder_tree():
    v=Voxels(radius=43,low=-9,high=87)
    # Root flares extend into terrain, irregular trunk has stepped broad base and bark ribs.
    for y in range(-3,61):
        cx=round(2.4*math.sin(y*.08));cz=round(1.7*math.sin(y*.11+1))
        rad=max(2,round(8-0.108*(y+3)))
        for z in range(cz-rad-1,cz+rad+2):
            for x in range(cx-rad-1,cx+rad+2):
                q=math.hypot(x-cx,z-cz);angle=math.atan2(z-cz,x-cx)
                if q>rad+.65*math.sin(5*angle+y*.13):continue
                edge=q>rad-1.6
                m='oak_wood' if edge and (x+z+y)%4==0 else 'oak_log'
                if edge and y<8 and h(x,y,z)<.09:m='moss_block'
                v.set(x,y,z,m)
    for i,(dx,dz) in enumerate(((15,5),(-15,8),(3,18),(-10,-15),(16,-10),(-18,-3),(6,-17))):
        thick_branch(v,[((0,5,0),(round(dx*.4),2,round(dz*.4)),3),((round(dx*.4),2,round(dz*.4)),(round(dx*.75),0,round(dz*.75)),2),((round(dx*.75),0,round(dz*.75)),(dx,-2,dz),1)])
        for k in range(3):
            x,z=round(dx*(.6+k*.15)),round(dz*(.6+k*.15))
            if any(v.at(x+dx,-2+dy,z+dz)>1 for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):
                v.set(x,-2,z,'rooted_dirt')
    # Nine crooked branches deliberately differ in height, length and curvature.
    tips=[(27,43,9),(-26,38,10),(7,49,28),(-10,52,-24),(24,55,-16),(-23,58,-14),(13,63,18),(-17,66,2),(4,70,-3)]
    for i,(x,y,z) in enumerate(tips):
        by=17+i*3;mid=(round(x*.42),by+7,round(z*.42));elbow=(round(x*.75),round((by+y)/2)+3,round(z*.70))
        thick_branch(v,[((0,by,0),mid,3),(mid,elbow,2),(elbow,(x,y,z),1)])
        # Forks hold leaves even at canopy edge; no disconnected spheres.
        fork=(x+round(4*math.sin(i*1.7)),y-1,z+round(5*math.cos(i*1.4)))
        thick_branch(v,[((x,y,z),fork,1)])
        elder_crown_lobe(v,x,y+1,z,10+i%3,4+i%3,9+(i+1)%3,i%3)
        elder_crown_lobe(v,*fork,7,5,8,(i+1)%3)
        # A lateral, lower fork overlaps the primary lobe and breaks the ball-on-a-stick look.
        side=(round(x*.8+5*math.sin(i*1.1)),y-4,round(z*.78-5*math.cos(i*1.2)))
        thick_branch(v,[(elbow,side,1)])
        elder_crown_lobe(v,*side,8+i%2,4,8,(i+1)%3)
    # Broad central umbrella with overlapping lower lobes and supporting forks.
    for i,(cx,cy,cz) in enumerate(((2,66,0),(-8,65,6),(10,63,-7),(-10,59,-7),(8,58,8))):
        thick_branch(v,[((0,48,0),(cx,cy-2,cz),2 if i==0 else 1)])
        elder_crown_lobe(v,cx,cy,cz,14 if i==0 else 10,7 if i==0 else 5,13 if i==0 else 10,i%3)
    # A few natural drooping clusters, supported by boughs above.
    for x,y,z in tips[:5]:
        for dx,dz in ((3,2),(-2,3),(-4,-2)):
            xx,zz=x+dx,z+dz
            for yy in range(y-8,y+5):
                if v.at(xx,yy,zz)>1:
                    if v.at(xx,yy-1,zz)==0:
                        v.set(xx,yy-1,zz,'hanging_roots')
                        if h(xx,yy,zz)<.4 and v.at(xx,yy-2,zz)==0:v.set(xx,yy-2,zz,'hanging_roots')
                    break
    return v


def wind_tree(v,cx,cy,cz,height,lean,theme):
    dx,dz=lean
    thick_branch(v,[((cx,cy,cz),(cx+dx,cy+height//2,cz+dz),1),((cx+dx,cy+height//2,cz+dz),(cx+2*dx,cy+height,cz+2*dz),1)])
    end=(cx+2*dx,cy+height,cz+2*dz)
    for sx,sz in ((-3,1),(3,-1),(0,4)):
        tip=(end[0]+sx,end[1]-1,end[2]+sz)
        thick_branch(v,[(end,tip,1)])
        leaf_cluster(v,*tip,4,3,4,theme)
    leaf_cluster(v,*end,5,4,5,theme)


def floating_island_small():
    v=Voxels(radius=43,low=-48,high=42)
    # Zephyr's Garden: sweeping uneven rim, sculpted cliff faces, a contained tarn,
    # rocky outcrops and wind-shaped trees rather than a concentric pile of grass.
    topmap={}
    for z in range(-33,34):
        for x in range(-39,40):
            angle=math.atan2(z/29,x/35);q=(x/35)**2+(z/29)**2
            outline=1+.09*math.sin(5*angle)+.055*math.cos(9*angle+0.9)+.05*math.sin(x*.33+z*.16)
            if q>outline:continue
            u=max(0,1-q/outline);ridge=5*math.sin((x+7)*.09)+4*math.cos((z-5)*.11)+2.5*math.sin((x-z)*.19)
            top=round(3+9*u+ridge*u+2*math.sin(x*.41+z*.37));bottom=round(-5-28*u**.66 + 3*math.sin(x*.37)+2*math.cos(z*.51))
            if top<bottom+3:top=bottom+3
            # Contained tarn; its edge gently steps up to a true sealed rim.
            lake=((x-7)/9)**2+((z+4)/7)**2
            if lake<1.38:top=2 if lake<.84 else 5
            topmap[x,z]=top
            for y in range(bottom,top+1):
                if y==top:
                    m='grass_block' if u>.20 else 'stone'
                    if lake<1.38:m='clay' if lake<.84 else 'stone'
                    elif u>.35 and h(x,y,z)<.14:m='moss_block'
                    elif u<.24 and h(x,y,z)<.20:m='calcite'
                elif y>=top-3:m='dirt' if lake>=1.38 else 'clay'
                else:
                    n=math.sin(y*.42+x*.17)+math.cos(z*.23+y*.17)
                    m='andesite' if n>.63 else 'tuff' if n<-.70 else 'stone'
                    if y<bottom+3 and h(x,y,z)<.12:m='calcite'
                v.set(x,y,z,m)
            if lake<.84:
                v.set(x,3,z,'water');v.set(x,4,z,'water')
            elif u>.2 and lake>=1.38 and h(x,top,z)<.045:
                v.set(x,top+1,z,'azure_bluet' if h(x,top+1,z)<.5 else 'fern')
    # Wind-shaped trees and rock needles at deliberate non-lake locations.
    for i,(x,z) in enumerate(((-16,-11),(-14,12),(18,13),(-5,17),(14,-17))):
        if (x,z) in topmap and ((x-7)/9)**2+((z+4)/7)**2>1.5:
            wind_tree(v,x,topmap[x,z],z,7+i%4,(1 if i%2==0 else -1,1),i%3)
    for x,z in ((-29,3),(24,11),(-3,-25),(26,-8),(-22,19)):
        if (x,z) not in topmap:continue
        y=topmap[x,z]
        for k in range(5):v.disk(x,z,y+k,y+k,max(1,3-k//2),'calcite' if k%2 else 'andesite')
    # Uneven basal pointed formations, only inside the horizontal island silhouette.
    for x,z in ((-17,11),(12,6),(-3,-13),(22,-3),(-25,-3)):
        if (x,z) not in topmap:continue
        # Find actual bottom, then attach tapering stalactite (not isolated blocks).
        ys=[y for y in range(-47,0) if v.at(x,y,z)>1]
        if not ys:continue
        y=min(ys)
        for k in range(1,8):
            if y-k<v.low:break
            v.disk(x,z,y-k,y-k,max(1,3-k//3),'tuff' if k%2 else 'andesite')
    return v

NATURAL_DESIGNS={'fantasy_elder_tree':elder_tree,'fantasy_floating_island_small':floating_island_small}
