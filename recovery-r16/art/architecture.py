#!/usr/bin/env python3
"""Original hand-designed Fantasy R16 architecture, deterministic voxel authoring.
The same final cell map is serialized to TerraScript and used for engineering previews.
No external models, resource pack files, or live worlds are read/modified.
"""
from __future__ import annotations
import argparse, hashlib, json, math, collections, re
from pathlib import Path
import numpy as np

# Minecraft Java-style IDs are resolved against the actual PNX/Terra native registry.
AIR='air'; IVORY='smooth_quartz'; CUT='quartz_bricks'; COLUMN='quartz_pillar'; STONE='stone_bricks'; ANDESITE='polished_andesite'
DARK='polished_deepslate'; SLATE='deepslate_tiles'; BASALT='polished_basalt'; BLUE='blue_stained_glass'; CYAN='cyan_stained_glass'; ICE='light_blue_stained_glass'
TEAL='dark_prismarine'; PRISM='prismarine_bricks'; LIGHT='sea_lantern'; GOLD='gold_block'; AMETHYST='amethyst_block'; PURPLE='purple_stained_glass'
GARDEN='moss_block'; LEAF='azalea_leaves'; LEAF2='flowering_azalea_leaves'; WOOD='dark_oak_planks'; LOG='stripped_dark_oak_log'; WATER='water'; FLOWER='pink_petals'; SAND='smooth_sandstone'; COPPER='cut_copper'; WHITE='calcite'; BOOK='bookshelf'; LANTERN='lantern'; BRICK='bricks'; MOSS='mossy_stone_bricks'; GLASS='glass'; SNOW='snow_block'

class Voxels:
    def __init__(self, radius=100, low=-12, high=105):
        self.radius=radius; self.low=low; self.high=high
        self.names=['','air']; self.ids={'':0,'air':1}
        self.a=np.zeros((high-low+1, 2*radius+1,2*radius+1),dtype=np.uint16) # y,z,x
        self.goals=[]
    def idx(self, material):
        if material not in self.ids:
            self.ids[material]=len(self.names);self.names.append(material)
        return self.ids[material]
    def at(self,x,y,z):
        if not (-self.radius<=x<=self.radius and -self.radius<=z<=self.radius and self.low<=y<=self.high): return 0
        return int(self.a[y-self.low,z+self.radius,x+self.radius])
    def box(self,x0,y0,z0,x1,y1,z1,m):
        x0,x1=sorted((int(x0),int(x1)));y0,y1=sorted((int(y0),int(y1)));z0,z1=sorted((int(z0),int(z1)))
        assert -self.radius<=x0<=x1<=self.radius and -self.radius<=z0<=z1<=self.radius and self.low<=y0<=y1<=self.high,(x0,y0,z0,x1,y1,z1)
        self.a[y0-self.low:y1-self.low+1,z0+self.radius:z1+self.radius+1,x0+self.radius:x1+self.radius+1]=self.idx(m)
    def set(self,x,y,z,m): self.box(x,y,z,x,y,z,m)
    def column(self,x,z,y0,y1,m):self.box(x,y0,z,x,y1,z,m)
    def layer(self,y,cx,cz,r,inner,material,ellipse=None):
        r=int(r);z,x=np.ogrid[-r:r+1,-r:r+1];mask=x*x+z*z<=r*r
        if inner>0:mask &= x*x+z*z>=inner*inner
        v=self.a[y-self.low,cz-r+self.radius:cz+r+self.radius+1,cx-r+self.radius:cx+r+self.radius+1]
        v[mask]=self.idx(material)
    def disk(self,cx,cz,y0,y1,r,m,inner=0):
        for y in range(y0,y1+1):self.layer(y,cx,cz,r,inner,m)
    def octagon(self,cx,cz,y0,y1,r,m,inner=0):
        z,x=np.ogrid[-r:r+1,-r:r+1];cut=math.floor(r*1.50);mask=(np.abs(x)+np.abs(z)<=cut)
        if inner:
            mask &= ~((np.abs(x)<=inner)&(np.abs(z)<=inner)&(np.abs(x)+np.abs(z)<=math.floor(inner*1.50)))
        self.a[y0-self.low:y1-self.low+1,cz-r+self.radius:cz+r+self.radius+1,cx-r+self.radius:cx+r+self.radius+1][:,mask]=self.idx(m)
    def line(self,a,b,m,thick=0):
        steps=max(abs(b[i]-a[i]) for i in range(3));steps=max(1,steps)
        for i in range(steps+1):
            x,y,z=[round(a[k]+(b[k]-a[k])*i/steps) for k in range(3)]
            self.box(x-thick,y,z-thick,x+thick,y,z+thick,m)
    def entries(self):
        ys,zs,xs=np.where(self.a!=0)
        for y,z,x in zip(ys,zs,xs):yield int(x-self.radius),int(y+self.low),int(z-self.radius),self.names[int(self.a[y,z,x])]
    def bounds(self):
        ys,zs,xs=np.where(self.a>1);return [int(xs.min()-self.radius),int(ys.min()+self.low),int(zs.min()-self.radius),int(xs.max()-self.radius),int(ys.max()+self.low),int(zs.max()-self.radius)]
    def goal(self,label,x,y,z):self.goals.append((label,x,y,z))

# Individually authored details; all blocks are placed at final coordinates and clearances are explicit.
def pillar(v,x,z,y0,y1,m=IVORY,trim=CUT):
    v.box(x-1,y0,z-1,x+1,y0,z+1,trim)
    v.set(x,y0+1,z,trim);v.column(x,z,y0+2,y1-2,m)
    v.box(x-1,y1-1,z-1,x+1,y1,z+1,trim)

def finial(v,x,z,y,m=TEAL):
    v.box(x-1,y,z-1,x+1,y,z+1,IVORY);v.set(x,y+1,z,m);v.set(x,y+2,z,LIGHT);v.set(x,y+3,z,GOLD)

def lantern(v,x,z,y):
    v.box(x-1,y,z-1,x+1,y,z+1,STONE);v.column(x,z,y+1,y+3,DARK);v.set(x,y+4,z,LIGHT);v.box(x-1,y+5,z-1,x+1,y+5,z+1,CUT);v.set(x,y+6,z,TEAL)

def rail(v,points,y,m=IVORY):
    for i,(x,z) in enumerate(points):
        v.set(x,y,z,m)
        if i%4==0:v.set(x,y+1,z,CUT)

def circle_points(cx,cz,r):
    return sorted({(cx+round(r*math.cos(t*math.pi/180)),cz+round(r*math.sin(t*math.pi/180))) for t in range(360)},key=lambda q:math.atan2(q[1]-cz,q[0]-cx))

def mosaic(v,cx,cz,y,r,base=IVORY,accent=TEAL):
    v.disk(cx,cz,y,y,r,base)
    for z in range(-r,r+1):
        for x in range(-r,r+1):
            d=x*x+z*z
            if d>r*r:continue
            q=abs(x)+abs(z)
            if (r-2)**2<=d or abs(x)==abs(z) or (x==0 or z==0) or q in (r//2,r):v.set(cx+x,y,cz+z,accent)
            if d<=4:v.set(cx+x,y,cz+z,GOLD if d==4 else LIGHT)

def spiral(v,cx,cz,start_y,top_y,r=3,material=IVORY):
    # Square/octagonal single-block ascent around a clear inner core. Three blocks per level circuit segment.
    route=[]
    for x in range(-r,r+1):route.append((x,-r))
    for z in range(-r+1,r+1):route.append((r,z))
    for x in range(r-1,-r-1,-1):route.append((x,r))
    for z in range(r-1,-r,-1):route.append((-r,z))
    for t,y in enumerate(range(start_y,top_y+1)):
        x,z=route[t%len(route)];v.set(cx+x,y,cz+z,material)
        # Do not fill below steps: clear overhead only. Full block stair has 1-block rise.
        for h in (1,2,3):v.set(cx+x,y+h,cz+z,AIR)
    return (cx+route[(top_y-start_y)%len(route)][0],cz+route[(top_y-start_y)%len(route)][1])

def stair(v,x0,z0,x1,z1,y0,y1,width=3,m=IVORY):
    # Broad axial stairs with a rise of at most one block per horizontal step.
    dx=x1-x0;dz=z1-z0;assert dx==0 or dz==0
    dist=max(abs(dx),abs(dz));assert dist>=abs(y1-y0)
    for i in range(dist+1):
        x=round(x0+dx*i/dist);z=round(z0+dz*i/dist);y=round(y0+(y1-y0)*i/dist)
        if dx==0:v.box(x-width//2,y,z,x+width//2,y,z,m);v.box(x-width//2,y+1,z,x+width//2,y+3,z,AIR)
        else:v.box(x,y,z-width//2,x,y,z+width//2,m);v.box(x,y+1,z-width//2,x,y+3,z+width//2,AIR)

def arch(v,cx,y0,z,half,height,depth=2,stone=IVORY,band=GOLD):
    # A true layered pointed arch, with a walkable opening and stepped voussoirs.
    shoulder=y0+height//2;apex=y0+height
    for y in range(y0,apex+1):
        inward=0 if y<=shoulder else round(half*(y-shoulder)/(apex-shoulder))
        clear=max(0,half-inward)
        for dx in range(-half-2,half+3):
            d=abs(dx)
            if clear and d<clear:v.box(cx+dx,y,z-depth,cx+dx,y,z+depth,AIR)
            elif clear<=d<=clear+2:
                v.box(cx+dx,y,z-depth,cx+dx,y,z+depth,stone)
                if d==clear+2:v.set(cx+dx,y,z-depth-1,band);v.set(cx+dx,y,z+depth+1,band)
    v.box(cx-1,apex+1,z-depth-1,cx+1,apex+1,z+depth+1,CUT)
    v.set(cx,apex+2,z,LIGHT)

def tower(v,cx,cz,base,wall_top,r=7,roof_top=None,accent=TEAL,entry='south'):
    # Hollow octagonal tower, stepped cornices, recessed windows, crenellated gallery and conical roof.
    v.octagon(cx,cz,base-2,base,r+1,STONE)
    v.octagon(cx,cz,base+1,wall_top,r,CUT,r-2)
    v.octagon(cx,cz,base+1,wall_top-1,r-2,AIR)
    for yy in (base+3,base+9,wall_top-3,wall_top):
        v.octagon(cx,cz,yy,yy,r+1,IVORY,r-1)
    for dx,dz in ((r,0),(-r,0),(0,r),(0,-r)):
        for yy in range(base+5,wall_top-3,7):
            # Recessed colored lancet with a dark stone surround, projected ivory sill,
            # narrow mullion and a stepped crown. The facade has actual geometric depth.
            if dx:
                outward=1 if dx>0 else -1;xx=cx+dx
                v.box(xx,yy-1,cz-2,xx,yy+4,cz+2,DARK)
                v.box(xx,yy,cz-1,xx,yy+3,cz+1,ICE)
                v.column(xx,cz,yy,yy+3,CYAN)
                v.box(xx+outward,yy-1,cz-2,xx+outward,yy-1,cz+2,IVORY)
                for z in (cz-2,cz+2):v.column(xx+outward,z,yy,yy+3,IVORY)
                v.box(xx+outward,yy+4,cz-1,xx+outward,yy+4,cz+1,accent)
                v.set(xx+outward,yy+5,cz,LIGHT)
            else:
                outward=1 if dz>0 else -1;zz=cz+dz
                v.box(cx-2,yy-1,zz,cx+2,yy+4,zz,DARK)
                v.box(cx-1,yy,zz,cx+1,yy+3,zz,ICE)
                v.column(cx,zz,yy,yy+3,CYAN)
                v.box(cx-2,yy-1,zz+outward,cx+2,yy-1,zz+outward,IVORY)
                for x in (cx-2,cx+2):v.column(x,zz+outward,yy,yy+3,IVORY)
                v.box(cx-1,yy+4,zz+outward,cx+1,yy+4,zz+outward,accent)
                v.set(cx,yy+5,zz+outward,LIGHT)
        # Buttresses outside wall; do not obstruct cardinal doorway.
    for sx,sz in ((1,1),(-1,1),(1,-1),(-1,-1)):
        xx=cx+sx*(r-2);zz=cz+sz*(r-2)
        v.box(xx-1,base+1,zz-1,xx+1,wall_top-3,zz+1,IVORY)
        v.box(xx-1,wall_top-2,zz-1,xx+1,wall_top-1,zz+1,accent)
    if entry in ('south','north'):
        sign=1 if entry=='south' else -1;v.box(cx-1,base+1,cz+sign*(r-2),cx+1,base+4,cz+sign*(r+1),AIR)
    else:
        sign=1 if entry=='east' else -1;v.box(cx+sign*(r-2),base+1,cz-1,cx+sign*(r+1),base+4,cz+1,AIR)
    # Spiral is accessible from floor and ends at the upper gallery.
    v.octagon(cx,cz,wall_top,wall_top,r+1,IVORY)
    # staircase opening at the last two treads is made after gallery placement.
    ex,ez=spiral(v,cx,cz,base+1,wall_top,r-3,STONE)
    v.box(ex,wall_top+1,ez,ex,wall_top+3,ez,AIR)
    for i,(x,z) in enumerate(circle_points(cx,cz,r+1)):
        if i%3<=1:v.column(x,z,wall_top+1,wall_top+2,CUT)
        else:v.set(x,wall_top+1,z,TEAL)
    if roof_top:
        for yy in range(wall_top+3,roof_top+1):
            t=(yy-(wall_top+3))/max(1,roof_top-(wall_top+3)); rr=max(1,round((r+1)*(1-t)**0.78))
            v.octagon(cx,cz,yy,yy,rr,accent,max(0,rr-1))
            if yy%4==0:v.octagon(cx,cz,yy,yy,rr,IVORY,max(0,rr-1))
        finial(v,cx,cz,roof_top+1,accent)
    return ex,ez

def garden(v,cx,cz,y,r=5,theme='blue'):
    v.disk(cx,cz,y,y,r,STONE);v.disk(cx,cz,y,y,r-1,GARDEN)
    for dx,dz in ((-2,-2),(2,-2),(-2,2),(2,2)):
        v.set(cx+dx,y+1,cz+dz,LEAF2 if (dx+dz)%4==0 else LEAF)
    v.set(cx,y+1,cz,LOG);v.set(cx,y+2,cz,LOG)
    v.disk(cx,cz,y+3,y+4,2,LEAF2);v.disk(cx,cz,y+5,y+5,1,LEAF)

def basin(v,cx,cz,y,r,accent=CYAN):
    v.disk(cx,cz,y,y,r,CUT);v.disk(cx,cz,y+1,y+1,r,IVORY,r-1)
    # Blue glass over a reflective darker mosaic: no uncontrolled liquid flow.
    v.disk(cx,cz,y+1,y+1,r-2,accent)
    v.set(cx,y+1,cz,LIGHT)


def star_dome():
    v=Voxels(radius=42,high=69)
    # Asterion, observatory: a circular colonnaded mountain institute and ribbed celestial dome.
    for y,r,m in [(-3,34,STONE),(-2,36,CUT),(-1,37,IVORY),(0,36,DARK),(1,34,STONE),(2,31,IVORY)]:v.disk(0,0,y,y,r,m)
    mosaic(v,0,0,3,28,IVORY,TEAL)
    # Clear all occupied interior volumes explicitly; decorative courtyard is walkable under a raised gallery.
    v.disk(0,0,4,22,18,AIR)
    v.disk(0,0,4,22,20,CUT,18)
    # Four entry arches in round walls and four stairs to plateau.
    for sign in (-1,1):
        v.box(-2,4,sign*18,-2+4,11,sign*21,AIR);v.box(sign*18,4,-2,sign*21,11,2,AIR)
        stair(v,0,sign*38,0,sign*30,0,3,5);stair(v,sign*38,0,sign*30,0,0,3,5)
    # Pilasters and inset colored lancets, radially distributed; doorway axis stays open.
    for i in range(16):
        a=(i+.5)*math.tau/16;x=round(20*math.cos(a));z=round(20*math.sin(a))
        pillar(v,x,z,4,22,IVORY,STONE)
        for yy in (8,15):
            for k in range(-1,2):
                ax=round(19*math.cos(a+0.07*k));az=round(19*math.sin(a+0.07*k))
                v.column(ax,az,yy,yy+3,ICE if k==0 else CYAN)
        finial(v,x,z,23,TEAL)
    for yy,r,m in [(5,21,DARK),(12,21,IVORY),(20,21,TEAL),(22,22,IVORY),(23,22,CUT)]:v.disk(0,0,yy,yy,r,m,19)
    # Wide upper ring gallery and its spiral stair tower on courtyard side.
    v.disk(0,0,13,13,18,IVORY,12);v.disk(0,0,14,14,12,TEAL,11)
    for x,z in circle_points(0,0,12)[::4]:v.set(x,15,z,LIGHT)
    v.disk(-12,10,4,12,4,CUT,3);v.disk(-12,10,4,12,2,AIR);v.box(-13,4,13,-11,7,14,AIR);spiral(v,-12,10,4,13,2,IVORY)
    # Dome: a true curved glass shell with thick stone/teal ribs and horizontal cornice rings.
    radius=20
    for y in range(23,43):
        k=y-23;outer=max(1,round(math.sqrt(max(0,radius**2-k*k))));inner=max(0,outer-2)
        for z in range(-outer,outer+1):
            for x in range(-outer,outer+1):
                d=x*x+z*z
                if d>outer*outer or d<inner*inner:continue
                if abs(x)+abs(z)<2 and k<17:continue
                t=(math.atan2(z,x)+math.tau)%math.tau; rib=abs(round(t/(math.pi/8))-t/(math.pi/8))<.075
                material=IVORY if rib else TEAL if k in (4,10,15) else CYAN if int(t/(math.pi/4))%2 else ICE
                v.set(x,y,z,material)
    v.disk(0,0,43,43,4,IVORY);v.disk(0,0,44,44,3,TEAL);v.disk(0,0,45,45,2,IVORY);v.column(0,0,46,49,AMETHYST);v.set(0,50,0,LIGHT);v.set(0,51,0,GOLD)
    # Ornate floor orrery, open viewing routes all around.
    v.disk(0,0,4,4,5,DARK);v.disk(0,0,5,5,4,IVORY);v.column(0,0,6,9,AMETHYST);v.set(0,10,0,LIGHT)
    for x,z in circle_points(0,0,5):v.set(x,7,z,GOLD if (x+z)%2==0 else TEAL)
    for x,z in ((-27,-22),(27,-22),(-27,22),(27,22)):
        tower(v,x,z,2,19,5,31,TEAL,'east' if x<0 else 'west')
        # buttressed diagonal gallery bridge at ground height; true passage under arch.
        near=(round(x*.64),3,round(z*.64));v.line((x,3,z),near,IVORY,2)
        garden(v,round(x*.55),round(z*.95),3,3)
    for x,z in ((-27,0),(27,0),(0,-27),(0,27)):
        for xx,zz in ((x+4,z),(x-4,z)):lantern(v,xx,zz,3)
    # Reopen the real four door throats after every wall ornament/cornice is laid.
    for sign in (-1,1):
        v.box(-2,4,sign*17,2,10,sign*23,AIR);v.box(sign*17,4,-2,sign*23,10,2,AIR)
        for yy in (11,12):
            v.box(-3,yy,sign*20,3,yy,sign*21,IVORY);v.box(sign*20,yy,-3,sign*21,yy,3,IVORY)
    # Low colonnaded perimeter accents echo the dome ribs; leave the cardinal steps clear.
    for k in range(16):
        a=(k+.5)*math.tau/16;x=round(32*math.cos(a));z=round(32*math.sin(a))
        lantern(v,x,z,2)
    for label,x,z in [('north approach',0,-30),('south approach',0,30),('west approach',-30,0),('east approach',30,0),('orrery aisle',0,7)]:v.goal(label,x,4,z)
    v.goal('upper observatory gallery',0,14,16)
    return v


def astral_gate():
    v=Voxels(radius=48,high=78)
    # Moonweaver Gate: approach court, vaulted transit gate, twin inhabited towers and rear shrine cloister.
    v.box(-39,-3,-30,39,-1,30,STONE);v.box(-40,0,-31,40,0,31,IVORY)
    v.box(-37,1,-29,37,1,29,DARK);v.box(-5,1,-30,5,1,29,IVORY)
    for z in range(-27,29,4):v.box(-3,1,z,3,1,z,TEAL);v.set(0,1,z,LIGHT)
    for x in (-17,17):
        tower(v,x,0,1,34,8,48,PURPLE,'south')
        # High faceted tapered portal tower has blue/purple glass and distinct gold star finials.
        v.box(x-2,35,-2,x+2,35,2,AMETHYST)
    # Broad portal on a central axis with physically separate buttress depth, hollow arch.
    for z in (-4,4):
        arch(v,0,2,z,10,31,2,IVORY,TEAL)
        # strengthening vertical ribs at jambs and gem caps
        for x in (-13,13):pillar(v,x,z,2,33,STONE,IVORY);finial(v,x,z,34,PURPLE)
    for x in (-12,12):v.box(x-1,2,-5,x+1,32,5,CUT)
    # Upper gallery bridging the towers; passage below is never glazed shut.
    v.box(-17,34,-4,17,34,4,IVORY);v.box(-16,35,-3,16,39,3,AIR)
    for z in (-4,4):
        for x in range(-13,14):
            v.set(x,35,z,TEAL);v.set(x,39,z,IVORY)
            if x%4==0:pillar(v,x,z,35,39,IVORY,CUT)
            else:v.set(x,37,z,ICE)
    v.box(-18,40,-5,18,40,5,CUT)
    for x in range(-15,16,5):finial(v,x,0,41,PURPLE)
    # Side courtyards and colonnades, no box-like flat enclosure.
    for side in (-1,1):
        cx=side*28
        basin(v,cx,-18,1,6,BLUE);garden(v,cx,18,1,6)
        for z in range(-24,25,8):
            pillar(v,side*37,z,2,12,IVORY,STONE)
            v.box(side*38,12,z-2,side*34,12,z+2,TEAL)
            if z<24:v.line((side*37,12,z),(side*37,12,z+8),IVORY,0)
        for z in (-26,26):
            for x in (side*29,side*21):lantern(v,x,z,1)
    # Wing screens: decorative open arches and stepped wall buttresses, not solid barriers.
    for side in (-1,1):
        for z in (-18,0,18):
            x=side*33
            v.box(x-2,2,z-2,x+2,3,z+2,CUT)
            v.box(x-1,4,z-1,x+1,10,z+1,DARK)
            for k in (-1,1):v.column(x+k,z,4,10,IVORY)
            v.box(x-2,11,z-2,x+2,11,z+2,IVORY);v.box(x-1,12,z-1,x+1,12,z+1,PURPLE);finial(v,x,z,13,TEAL)
        # Above-ground aqueduct-like balustrade links the wing pilasters into a coherent facade.
        v.line((side*37,12,-24),(side*37,12,24),IVORY)
        v.line((side*37,13,-24),(side*37,13,24),TEAL)
    # Portal keystone ornament: an actual stepped, concentric star on both elevations.
    for z in (-7,7):
        for dy in range(-4,5):
            for dx in range(-4,5):
                d=abs(dx)+abs(dy)
                if d in (4,5):v.set(dx,31+dy,z,IVORY if d==5 else GOLD)
                elif d<4 and (dx==0 or dy==0):v.set(dx,31+dy,z,AMETHYST)
        v.set(0,31,z,LIGHT)
    # Rear sanctuary: octagonal pedestal and open crystal altar pavilion.
    v.octagon(0,21,1,2,8,IVORY);mosaic(v,0,21,3,7,IVORY,PURPLE)
    for dx,dz in ((-5,-5),(-5,5),(5,-5),(5,5)):
        pillar(v,dx,21+dz,4,12,IVORY,STONE)
    for y,r in ((12,7),(13,6),(14,5),(15,4),(16,2)):
        v.octagon(0,21,y,y,r,TEAL,max(0,r-1))
    v.column(0,21,4,7,AMETHYST);v.set(0,8,21,LIGHT);finial(v,0,21,17,PURPLE)
    stair(v,0,29,0,26,1,3,3);stair(v,0,13,0,16,1,3,3)
# Rebuild the two stair wells after decorative braces and gallery arches. This
    # avoids a cross-wing ornament intersecting an actual step in the inhabited towers.
    for x in (-17,17):
        v.octagon(x,0,2,33,5,AIR)
        v.box(x-1,2,-9,x+1,5,-4,AIR)
        v.box(x-5,34,-4,x+5,34,4,IVORY)
        spiral(v,x,0,2,34,4,IVORY)
    v.box(-15,35,-2,15,37,2,AIR)
    for label,x,y,z in [('processional entrance',0,2,-27),('portal passage',0,2,0),('sanctuary forecourt',0,2,12),('left pool court',-26,2,-12),('right pool court',26,2,-12),('altar aisle',0,4,17),('upper connecting gallery',0,35,0)]:v.goal(label,x,y,z)
    return v


def sanctuary():
    v=Voxels(radius=39,high=55)
    # Dawnwater: long rectangular temple with paired cloisters and an open-air sanctum.
    v.box(-29,-3,-32,29,-1,32,SAND);v.box(-30,0,-33,30,0,33,STONE);v.box(-28,1,-31,28,1,31,IVORY)
    v.box(-25,2,-28,25,2,28,SAND)
    for z in range(-27,28):
        v.box(-2,2,z,2,2,z,IVORY)
        if z%4==0:v.set(0,2,z,TEAL)
    # Long nave with central vaulted roof, four cut window bays each side, side aisles.
    v.box(-13,2,-14,13,3,13,STONE);v.box(-12,4,-13,12,17,12,AIR)
    for x in (-13,13):
        v.box(x,4,-14,x,17,13,IVORY)
        for z in (-9,-3,3,9):
            v.box(x,7,z-1,x,13,z+1,CYAN);v.set(x,14,z,LIGHT);pillar(v,x+(1 if x>0 else -1),z-3,4,18,CUT,STONE)
        v.box(x,15,-14,x,15,13,TEAL)
    for z in (-14,13):
        v.box(-13,4,z,13,17,z,IVORY);arch(v,0,4,z,4,11,1,CUT,TEAL)
    # Gabled roof with stone ribs and layered eaves, crown ridge and stained clerestory.
    for t in range(14):
        y=18+t;xx=13-t
        for x in (-xx,xx):v.box(x-1,y,-16,x+1,y,15,TEAL)
        if t in (0,4,8,12):
            for x in (-xx,xx):v.box(x,y+1,-16,x,y+1,15,IVORY)
        # Gable ends fan into a colored inset beneath the roof, with raised central crest.
        for z in (-14,13):v.box(-xx,y,z,xx,y,z,CUT)
    v.box(-1,32,-16,1,32,15,CUT)
    for z in (-14,-7,0,7,14):finial(v,0,z,33,COPPER)
    # Projecting transept chapels, with their own vaulted cross roofs, ornate bases and windows.
    for side in (-1,1):
        ax=side*18
        v.box(ax-4,2,-6,ax+4,3,6,STONE)
        v.box(ax-3,4,-5,ax+3,12,5,AIR)
        for z in (-6,6):
            v.box(ax-4,4,z,ax+4,12,z,CUT)
            v.box(ax-1,6,z,ax+1,10,z,CYAN);v.set(ax,11,z,LIGHT)
        edge=side*22;v.box(edge,4,-6,edge,12,6,IVORY)
        v.box(edge,6,-2,edge,10,2,ICE);v.set(edge,11,0,TEAL)
        for z in (-5,5):pillar(v,edge+side,z,4,12,IVORY,STONE)
        # Cross-gable roof descends toward the chapel walls; contrast trim on the eaves.
        for t in range(7):
            for z in (-(6-t),6-t):v.box(ax-5,13+t,z,ax+5,13+t,z,TEAL)
            v.box(edge,13+t,-(6-t),edge,13+t,6-t,CUT)
        v.line((ax-5,20,0),(ax+5,20,0),IVORY);finial(v,edge,0,21,COPPER)
        # Walkable joining throat with a real stone threshold and explicit air.
        v.box(side*12,3,-2,side*15,3,2,IVORY);v.box(side*12,4,-2,side*15,9,2,AIR)
        v.set(ax,4,4,BOOK);v.set(ax,4,-4,BOOK)
    # Front and rear rose windows, a raised carved frame, and small flanking spires.
    for z in (-16,15):
        for dy in range(-4,5):
            for dx in range(-4,5):
                d=dx*dx+dy*dy
                if 9<=d<=18:v.set(dx,23+dy,z,IVORY)
                elif d<9:v.set(dx,23+dy,z,CYAN if dx*dy>=0 else ICE)
        for x in (-10,10):
            pillar(v,x,z,4,18,IVORY,CUT)
            v.box(x-1,19,z-1,x+1,19,z+1,TEAL);v.column(x,z,20,24,CUT);finial(v,x,z,25,COPPER)
        # Re-carve entrance after ornamentation.
        v.box(-2,4,z-2,2,10,z+2,AIR)
    # Interior arched aisle pillars and lamp pendants; room floor mosaic with side benches.
    mosaic(v,0,0,3,9,IVORY,TEAL)
    for z in (-10,-4,2,8):
        for x in (-8,8):pillar(v,x,z,4,15,COLUMN,SAND);v.set(x,16,z,LIGHT)
        for x in (-5,5):v.box(x-1,4,z-1,x+1,4,z+1,WOOD)
    v.box(-4,4,9,4,4,12,SAND);v.box(-2,5,10,2,5,11,IVORY);v.column(0,11,6,9,AMETHYST);v.set(0,10,11,LIGHT)
    # Open rectangular cloisters surrounding four flower gardens and two sunlit reflecting courtyards.
    for side in (-1,1):
        for z in range(-22,23,7):
            pillar(v,side*24,z,3,11,IVORY,STONE)
            if z<21:v.line((side*24,11,z),(side*24,11,z+7),TEAL,1)
        for z in (-23,23):
            for x in (side*18,side*24):pillar(v,x,z,3,11,IVORY,STONE)
        garden(v,side*19,-22,2,5);garden(v,side*19,22,2,5);basin(v,side*20,0,2,5,CYAN)
        for z in (-28,28):lantern(v,side*10,z,2)
    # A little independent bell tower at the entrance, with actual interior and gallery.
    tower(v,-17,-25,2,19,4,25,COPPER,'east')
    stair(v,0,-32,0,-28,0,2,5);stair(v,0,-18,0,-15,2,3,3)
    stair(v,0,18,0,14,2,3,3)
    for label,x,y,z in [('front avenue',0,3,-26),('nave entrance',0,4,-12),('nave centre',0,4,0),('altar',0,4,7),('west cloister',-18,3,-7),('east cloister',18,3,7),('rear garden',0,3,23),('west transept',-18,4,0),('east transept',18,4,0)]:v.goal(label,x,y,z)
    return v


def house(v,cx,cz,rx,rz,base,height,wall=IVORY,roof=TEAL,entry='south',style=0):
    # Distinct neighborhood buildings: local plan/roof/wall theme and real doorway.
    v.box(cx-rx-1,base-3,cz-rz-1,cx+rx+1,base,cz+rz+1,STONE)
    v.box(cx-rx,base+1,cz-rz,cx+rx,base+height,cz+rz,wall)
    v.box(cx-rx+1,base+1,cz-rz+1,cx+rx-1,base+height-1,cz+rz-1,AIR)
    for y in (base+1,base+height):
        for z in (cz-rz,cz+rz):v.box(cx-rx-1,y,z,cx+rx+1,y,z,STONE if y==base+1 else CUT)
        for x in (cx-rx,cx+rx):v.box(x,y,cz-rz-1,x,y,cz+rz+1,CUT)
    for x in range(cx-rx+2,cx+rx-1,4):
        for z in (cz-rz,cz+rz):v.box(x,base+3,z,x+1,min(base+height-2,base+5),z,ICE if style%2==0 else CYAN)
    for z in range(cz-rz+2,cz+rz-1,4):
        for x in (cx-rx,cx+rx):v.box(x,base+3,z,x,min(base+height-2,base+5),z+1,ICE)
    for x in (cx-rx,cx+rx):
        for z in (cz-rz,cz+rz):v.column(x,z,base+1,base+height,LOG if style%2 else IVORY)
    for t in range(rx+1):
        xx=rx-t;y=base+height+1+t
        for x in (cx-xx,cx+xx):v.box(x,y,cz-rz-1,x,y,cz+rz+1,roof)
        for z in (cz-rz,cz+rz):v.box(cx-xx,y,z,cx+xx,y,z,wall)
    v.box(cx,base+height+rx+2,cz-rz-1,cx,base+height+rx+2,cz+rz+1,CUT if style%2==0 else WOOD)
    if entry in ('south','north'):
        f=1 if entry=='south' else -1;v.box(cx-1,base+1,cz+f*(rz-1),cx+1,base+3,cz+f*(rz+1),AIR)
    else:
        f=1 if entry=='east' else -1;v.box(cx+f*(rx-1),base+1,cz-1,cx+f*(rx+1),base+3,cz+1,AIR)
    # Functional furnishings in a clear interior.
    v.box(cx-rx+2,base+1,cz-rz+2,cx-rx+3,base+1,cz-rz+4,WOOD)
    if style%3==0:v.box(cx+rx-2,base+1,cz-rz+2,cx+rx-2,base+3,cz-rz+4,BOOK)
    v.set(cx,base+height-1,cz,LIGHT)


def stall(v,x,z,base,accent):
    v.box(x-3,base,z-2,x+3,base,z+2,WOOD)
    for dx in (-3,3):
        for dz in (-2,2):v.column(x+dx,z+dz,base+1,base+4,LOG)
    for dx in range(-4,5):v.box(x+dx,base+5,z-3,x+dx,base+5,z+3,accent if dx%2 else IVORY)
    v.box(x-2,base+1,z+2,x+2,base+1,z+2,STONE)


def ancient_city():
    v=Voxels(radius=91,high=95)
    # Aurelian Crown: a rare blue-and-ivory city, multi-district, plazas, gates and palace.
    # Footprint matches the existing 171-block city scale; build upward rather than spreading arbitrarily.
    v.octagon(0,0,-5,-3,81,STONE)
    v.octagon(0,0,-2,-1,83,CUT)
    v.octagon(0,0,0,0,85,ANDESITE)
    # Central processional avenue and circumferential roads, with raised tiled sidewalks.
    for x in (-38,0,38):
        width=9 if x==0 else 5
        v.box(x-width//2,1,-80,x+width//2,1,80,IVORY)
        v.line((x,1,-80),(x,1,80),TEAL)
    for z in (-38,0,38):
        width=9 if z==0 else 5
        v.box(-80,1,z-width//2,80,1,z+width//2,IVORY)
        v.line((-80,1,z),(80,1,z),TEAL)
    # Outer segmented wall with layered masonry, crenellation and four traversable gatehouses.
    for side in (-1,1):
        for q in range(-60,61):
            v.box(q,1,side*82,q,13,side*80,CUT)
            v.box(side*82,1,q,side*80,13,q,CUT)
            if q%5<3:
                v.box(q,14,side*83,q,15,side*79,IVORY);v.box(side*83,14,q,side*79,15,q,IVORY)
        for q in range(-55,56,11):
            if abs(q)<9:continue
            pillar(v,q,side*83,1,14,IVORY,DARK);pillar(v,side*83,q,1,14,IVORY,DARK)
        # Chamfered corner curtain walls connecting octagonal towers.
        for q in range(60,83):
            z=142-q
            for sx in (-1,1):
                v.box(sx*q,1,side*z,sx*q,13,side*(z-2),STONE)
                if q%4<2:v.box(sx*q,14,side*z,sx*q,15,side*(z-2),IVORY)
    for x,z in ((-70,-70),(-70,70),(70,-70),(70,70)):
        tower(v,x,z,1,24,7,37,TEAL,'east' if x<0 else 'west')
    # Open gatelines, arch coping and decorative towers set back from gates.
    for side in (-1,1):
        v.box(-4,2,side*78,4,11,side*85,AIR);v.box(side*78,2,-4,side*85,11,4,AIR)
        for x in (-8,8):tower(v,x,side*77,1,18,4,26,TEAL,'north' if side>0 else 'south')
        for z in (-8,8):tower(v,side*77,z,1,18,4,26,TEAL,'west' if side>0 else 'east')
        arch(v,0,2,side*82,5,16,2,IVORY,TEAL)
        # X-facing gate uses an explicit transposed stepped arch.
        for y in range(2,19):
            c=5 if y<=10 else max(0,5-round((y-10)*5/8))
            for z in range(-7,8):
                if abs(z)<c:v.box(side*80,y,z,side*84,y,z,AIR)
                elif c<=abs(z)<=c+2:v.box(side*80,y,z,side*84,y,z,IVORY)
        v.box(-3,1,side*80,3,1,side*85,IVORY);v.box(side*80,1,-3,side*85,1,3,IVORY)
    # Palace: multi-tiered rectangular composition, courtyard front, central nave and two wings.
    v.box(-30,1,-66,30,3,-18,STONE);v.box(-28,4,-64,28,4,-20,IVORY)
    # Three volumes on a palatial foundation, two levels of accessible chambers.
    for cx,rx in ((0,13),(-21,7),(21,7)):
        v.box(cx-rx,5,-62,cx+rx,29,-22,CUT)
        v.box(cx-rx+1,5,-61,cx+rx-1,28,-23,AIR)
        v.box(cx-rx+1,15,-61,cx+rx-1,15,-23,IVORY)
        # galleries and alternating vertical pilasters frame recessed blue glass
        for x in range(cx-rx+3,cx+rx,6):
            for z in (-62,-22):
                v.box(x-1,8,z,x+1,13,z,BLUE);v.box(x-1,18,z,x+1,25,z,CYAN)
                pillar(v,x-3,z-1 if z<0 else z+1,5,28,IVORY,DARK)
        for x in (cx-rx,cx+rx):
            for z in range(-56,-23,8):
                v.box(x,8,z-1,x,13,z+1,ICE);v.box(x,18,z-1,x,25,z+1,CYAN)
        v.box(cx-rx-1,14,-63,cx+rx+1,14,-21,IVORY);v.box(cx-rx-1,29,-63,cx+rx+1,29,-21,IVORY)
        # Hollow tiered roof with distinct central lantern vs side pavilions.
        for y in range(30,40 if cx==0 else 35):
            t=y-30;xx=max(2,rx-t);zz0=-62+t;zz1=-22-t
            for x in (cx-xx,cx+xx):v.box(x,y,zz0,x,y,zz1,TEAL)
            for z in (zz0,zz1):v.box(cx-xx,y,z,cx+xx,y,z,TEAL)
            if t%3==0:
                v.box(cx-xx,y,zz0,cx+xx,y,zz0,IVORY);v.box(cx-xx,y,zz1,cx+xx,y,zz1,IVORY)
        # ground-level access from central forecourt, per-wing interiors
        v.box(cx-2,5,-23,cx+2,11,-20,AIR)
    # Massive recessed main entrance and star-window; central palace steps.
    arch(v,0,5,-21,6,19,2,IVORY,TEAL)
    v.box(-3,5,-25,3,13,-16,AIR)
    stair(v,0,-12,0,-20,1,4,9)
    for x in (-21,21):stair(v,x,-16,x,-22,1,4,5)
    # Raised interior connection between central/wings and wide mezzanine access.
    for side in (-1,1):
        v.box(side*12,5,-45,side*15,12,-38,AIR)
        v.box(side*12,16,-45,side*15,22,-38,AIR)
    # Central grand double stair (actual 1-step rises) to 2nd floor; opening clears headroom.
    v.box(-4,15,-52,4,15,-30,AIR)
    stair(v,-2,-27,-2,-43,4,15,3);stair(v,2,-27,2,-43,4,15,3)
    v.box(-5,15,-48,5,15,-43,IVORY)
    mosaic(v,0,-54,4,6,IVORY,TEAL)
    v.box(-3,5,-59,3,5,-56,DARK);v.box(-1,6,-58,1,7,-57,GOLD)
    # Central crowning circular dome/tall lantern and four independent spires.
    v.disk(0,-42,39,40,9,IVORY,7);v.disk(0,-42,41,49,8,CUT,6)
    for z in (-49,-35):v.box(-2,43,z,2,48,z,CYAN)
    for x in (-7,7):v.box(x,43,-44,x,48,-40,ICE)
    for yy in range(50,63):
        rr=max(1,round(10*(1-(yy-50)/13)**.8));v.disk(0,-42,yy,yy,rr,TEAL,max(0,rr-1))
        if yy%3==0:v.disk(0,-42,yy,yy,rr,IVORY,max(0,rr-1))
    finial(v,0,-42,63,AMETHYST)
    for x,z in ((-29,-63),(29,-63),(-29,-22),(29,-22)):
        tower(v,x,z,4,35,5,55,TEAL,'east' if x<0 else 'west')
    # Palace processional gardens: rectangular pool courts and tiled lower terraces.
    for x in (-18,18):
        basin(v,x,-3,1,10,BLUE)
        for z in (-15,9):lantern(v,x,z,1)
        for z in (-12,12):garden(v,x,z,1,4)
    mosaic(v,0,16,1,11,IVORY,TEAL);basin(v,0,16,1,7,CYAN)
    # Pedestrian bypass across the edge of the ornamental court.
    v.box(-3,1,-13,3,1,7,IVORY);v.box(-11,1,15,11,1,17,IVORY)
    for x in (-9,9):v.box(x-2,1,7,x+2,1,27,IVORY)
    # Market district west: rows of different timber/stone guild houses and richly patterned stalls.
    house(v,-54,-20,9,8,1,11,SAND,BRICK,'east',1)
    house(v,-58,-3,7,6,1,8,IVORY,TEAL,'east',2)
    house(v,-52,19,10,8,1,12,CUT,SLATE,'east',3)
    for x,z in ((-72,0),(-70,13),(-44,12),(-44,25)):stall(v,x,z,1,TEAL if (x+z)%2 else COPPER)
    v.box(-70,1,32,-45,1,33,IVORY)
    # Eastern scholarly district: long archive, smaller domed pavilion, smithy and classrooms.
    house(v,55,-18,12,10,1,14,IVORY,TEAL,'west',0)
    house(v,60,8,8,9,1,10,STONE,COPPER,'west',2)
    house(v,53,25,11,7,1,9,CUT,SLATE,'west',3)
    v.octagon(45,5,1,1,5,STONE);v.octagon(45,5,2,10,5,CUT,3);v.octagon(45,5,2,9,2,AIR)
    v.box(40,2,4,42,6,6,AIR)
    for yy,r in ((11,6),(12,5),(13,4),(14,3),(15,2)):v.octagon(45,5,yy,yy,r,TEAL,max(0,r-1))
    finial(v,45,5,16,PRISM)
    # Northern residences and southern craft/inn districts; scale and silhouettes vary by role.
    house(v,-51,-53,11,8,1,13,SAND,TEAL,'south',1)
    house(v,51,-53,10,8,1,15,IVORY,BLUE,'south',2)
    house(v,-52,54,10,10,1,10,WOOD,BRICK,'east',1)
    house(v,-19,54,10,8,1,11,SAND,COPPER,'north',1)
    house(v,21,54,11,9,1,13,CUT,TEAL,'north',0)
    house(v,52,54,12,10,1,9,STONE,SLATE,'west',2)
    for x,z in ((-70,-35),(70,-35),(-29,-75),(29,-75),(-67,36),(67,36),(-18,70),(18,70),(0,30)):
        garden(v,x,z,1,4)
    for x in (-38,38):
        for z in (-70,-35,0,35,70):lantern(v,x-4,z,1)
    # Low raised connecting ramps from roads into the four districts.
    for x,z in ((-38,-20),(-38,19),(38,-18),(38,25),(-38,54),(38,54),(-51,-38),(51,-38)):
        v.box(x-1,1,z-1,x+1,1,z+1,IVORY)
    # Clear four monumental gate throats last so ornamentation never blocks routes.
    for side in (-1,1):
        v.box(-3,2,side*78,3,8,side*85,AIR);v.box(side*78,2,-3,side*85,8,3,AIR)
    # Keep objective routes to district doors and palace interiors; no claim of terrain integration.
    for label,x,y,z in [('south gate',0,2,80),('north gate',0,2,-80),('west gate',-80,2,0),('east gate',80,2,0),('west market',-38,2,-20),('east archive',38,2,-18),('south inn district',-19,2,38),('palace forecourt',0,2,-11),('palace entrance',0,5,-24),('palace hall',0,5,-51),('palace upper hall',0,16,-56)]:v.goal(label,x,y,z)
    return v


def ashen_observatory():
    v=Voxels(radius=61,high=112)
    # The Cinder Orrery, a tall astronomers' keep with supported ring walks and sky bridges.
    # Distinct from the low blue-domed Asterion: open vertical instrument, four pylons, dark ash/gold palette.
    for y,r,m in [(-4,39,SLATE),(-3,41,DARK),(-2,43,CUT),(-1,43,IVORY),(0,42,DARK),(1,39,STONE)]:v.disk(0,0,y,y,r,m)
    mosaic(v,0,0,2,36,DARK,IVORY)
    for sign in (-1,1):
        stair(v,0,sign*45,0,sign*37,0,2,5);stair(v,sign*45,0,sign*37,0,0,2,5)
    # Central hollow shaft with continuous spiral, faceted windows, and ringed instrument chamber.
    v.octagon(0,0,2,65,10,SLATE,8);v.octagon(0,0,3,64,7,AIR)
    for yy in (5,17,34,51,65):v.octagon(0,0,yy,yy,11,IVORY,9)
    for sx,sz in ((1,1),(-1,1),(1,-1),(-1,-1)):
        x,z=sx*7,sz*7;v.box(x-1,3,z-1,x+1,64,z+1,BASALT)
        for yy in (8,21,34,47,60):v.box(x-2,yy,z-2,x+2,yy,z+2,IVORY)
    for yy in (7,21,39,55):
        for side in (-1,1):
            v.box(-2,yy,side*10,2,yy+7,side*10,ICE);v.box(side*10,yy,-2,side*10,yy+7,2,CYAN)
            v.column(0,side*11,yy,yy+8,IVORY);v.column(side*11,0,yy,yy+8,IVORY)
    for y in (18,36,54,65):
        v.octagon(0,0,y,y,10,IVORY)
        # balcony at each deck elevation, supported by continuous center walls
        v.disk(0,0,y,y,13,IVORY,10);v.disk(0,0,y+1,y+1,13,DARK,12)
    # Root access and a true staircase with repeated landing openings.
    v.box(-2,3,-12,2,8,-7,AIR);v.box(-2,3,7,2,8,12,AIR)
    spiral(v,0,0,3,65,5,IVORY)
    # Four deliberately tall exterior pylons connect all three radial observation decks.
    for x,z in ((-34,0),(34,0),(0,-34),(0,34)):
        entry='south' if z<0 else 'north' if z>0 else 'east' if x<0 else 'west'
        tower(v,x,z,2,67,7,78,SLATE,entry)
        for yy in (18,36,54):
            # Stone ring supported on an outward pylon, wide open safe paths and handrails.
            if x:
                v.box(min(x,0),yy,-2,max(x,0),yy,2,IVORY)
                for zz in (-3,3):v.box(min(x,0),yy+1,zz,max(x,0),yy+1,zz,DARK)
                v.box(min(x,0),yy+1,-2,max(x,0),yy+3,2,AIR)
            else:
                v.box(-2,yy,min(z,0),2,yy,max(z,0),IVORY)
                for xx in (-3,3):v.box(xx,yy+1,min(z,0),xx,yy+1,max(z,0),DARK)
                v.box(-2,yy+1,min(z,0),2,yy+3,max(z,0),AIR)
            # Sculpted diagonal masonry struts; span remains walkable above.
            v.line((x,yy-8,z),(round(x*.55),yy-1,round(z*.55)),CUT,1)
    for yy,rr in ((18,31),(36,35),(54,31)):
        v.disk(0,0,yy,yy,rr+2,IVORY,rr-2)
        v.disk(0,0,yy-1,yy-1,rr+1,DARK,rr-1)
        for x,z in circle_points(0,0,rr+2):v.set(x,yy+1,z,SLATE)
        for x,z in circle_points(0,0,rr-2):v.set(x,yy+1,z,IVORY)
        for x,z in circle_points(0,0,rr+2)[::8]:v.set(x,yy+2,z,LIGHT)
        # Remove rail crossing obstructions at all four radial bridges.
        for s in (-1,1):
            v.box(-2,yy+1,s*(rr-3),2,yy+3,s*(rr+3),AIR)
            v.box(s*(rr-3),yy+1,-2,s*(rr+3),yy+3,2,AIR)
    # High sky instrument: a broad vertical star loop and a smaller offset loop, actual stone rings.
    for cx,cz,yc,rr,axis in ((0,0,80,15,'x'),(0,0,80,12,'z')):
        for k in range(360):
            a=k*math.pi/180;d=round(rr*math.cos(a));y=yc+round(rr*math.sin(a))
            x=d if axis=='x' else 0;z=0 if axis=='x' else d
            v.box(x-1,y,z-1,x+1,y,z+1,IVORY if k%30<12 else GOLD)
            if k%45==0:v.set(x,y+1,z,LIGHT)
    v.disk(0,0,65,66,13,SLATE);v.disk(0,0,67,67,10,IVORY);v.column(0,0,68,80,BASALT);v.box(-2,79,-2,2,81,2,AMETHYST);v.set(0,82,0,LIGHT)
    # Four diagonal flying buttresses connect tall pylons to the lower round decks.
    for s1,s2 in ((1,1),(1,-1),(-1,1),(-1,-1)):
        for i in range(25):
            x=round(s1*(6+i*.87));z=round(s2*(6+i*.87));y=66-round(24*math.sin(i*math.pi/48))
            v.box(x-1,y,z-1,x+1,y+1,z+1,IVORY)
        garden(v,s1*26,s2*26,2,5)
    # Reopen core and preserve annular landings after the bridges: a continuous
    # spine stair connects all three observation decks and the upper instrument.
    v.octagon(0,0,3,65,7,AIR)
    for yy in (18,36,54,65):v.disk(0,0,yy,yy,10,IVORY,6)
    v.box(-2,3,-12,2,8,-5,AIR);v.box(-2,3,5,2,8,12,AIR)
    spiral(v,0,0,3,67,5,IVORY)
    for label,x,y,z in [('north approach',0,3,-37),('south approach',0,3,37),('east approach',37,3,0),('west approach',-37,3,0),('central shaft',0,3,-5),('first ring walk',20,19,0),('second ring walk',20,37,0),('third ring walk',20,55,0),('instrument balcony',0,68,8)]:v.goal(label,x,y,z)
    return v


def cliffside_library():
    v=Voxels(radius=42,low=-18,high=68)
    # Windscript Archive: asymmetrical terraced archive cut into a stone escarpment.
    v.box(-29,-4,-22,29,-1,22,STONE);v.box(-30,0,-23,30,0,23,IVORY)
    for y in range(-10,30):
        reach=8 if y<5 else 6 if y<15 else 3
        for x in range(-29,30):
            dz=round(2*math.sin(x*.31)+math.sin(x*.77))
            v.box(x,y,-24+dz,x,y,-24+reach+dz,MOSS if (x+y)%11==0 else STONE)
    v.box(-24,1,-17,24,1,18,CUT);v.box(-22,2,-14,22,10,14,AIR)
    for x in (-23,23):
        v.box(x,2,-16,x,12,16,IVORY)
        for z in range(-12,13,6):
            v.box(x,4,z-1,x,9,z+1,ICE);pillar(v,x+(-1 if x<0 else 1),z-3,2,12,COLUMN,STONE)
    v.box(-23,2,-16,23,12,-16,CUT)
    for z in (-12,0,12):
        for x in (-17,17):
            v.box(x-2,2,z-2,x+2,6,z-1,BOOK);v.box(x-2,2,z+2,x+2,2,z+3,WOOD)
    for x in (-18,-9,0,9,18):
        pillar(v,x,16,2,12,IVORY,STONE)
        if x<18:arch(v,x+4,2,16,3,9,1,IVORY,TEAL)
        v.set(x,12,17,LIGHT)
    # Three inhabited floors, balconies and ramps. Facade shape follows the rock terrace.
    v.box(-24,13,-17,24,13,16,IVORY);v.box(-20,14,-14,20,24,12,AIR)
    for x in (-21,21):
        v.box(x,14,-15,x,25,13,CUT)
        for z in (-10,-3,4,11):
            v.box(x,16,z-1,x,21,z+1,CYAN);v.set(x,22,z,LIGHT)
    v.box(-21,14,-15,21,25,-15,STONE)
    for x in range(-18,20,6):
        pillar(v,x,13,14,25,COLUMN,STONE);v.box(x-1,15,12,x+1,21,12,ICE)
    for x in (-15,15):
        for z in (-10,-4,2,8):v.box(x-1,14,z-1,x+1,18,z,BOOK)
    v.box(-16,26,-14,16,26,10,IVORY);v.box(-15,27,-13,15,36,9,AIR)
    for x in (-16,16):v.box(x,27,-14,x,36,10,CUT)
    v.box(-16,27,-14,16,36,-14,CUT)
    for x in (-12,-6,0,6,12):pillar(v,x,10,27,36,IVORY,CUT)
    for t in range(10):
        xx=16-t;y=37+t
        for x in (-xx,xx):v.box(x-1,y,-15,x+1,y,11,TEAL)
        for z in (-14,10):v.box(-xx,y,z,xx,y,z,STONE)
        if t%3==0:
            for x in (-xx,xx):v.box(x,y+1,-15,x,y+1,11,IVORY)
    v.box(-7,46,-15,7,46,11,CUT)
    for x in (-6,0,6):finial(v,x,-3,47,TEAL)
    v.box(-6,13,-11,0,13,10,AIR);stair(v,-3,10,-3,-5,1,13,3);v.box(-4,13,-8,0,13,-5,IVORY)
    v.box(-1,26,-10,5,26,12,AIR);stair(v,2,-7,2,9,13,26,3);v.box(0,26,9,5,26,12,IVORY)
    for x in (-26,26):
        v.box(x-2,0,20,x+2,0,23,IVORY);garden(v,x,20,1,3)
    stair(v,0,23,0,16,0,1,5);v.box(-3,2,15,3,9,18,AIR)
    v.box(-21,13,14,21,13,18,IVORY);v.box(-21,14,18,21,14,18,TEAL)
    v.box(-15,26,11,15,26,16,IVORY);v.box(-15,27,16,15,27,16,TEAL)
    for x in range(-18,19,6):v.set(x,15,18,LIGHT)
    for x in range(-12,13,6):v.set(x,28,16,LIGHT)
    for label,x,y,z in [('terrace entry',0,2,18),('west book aisle',-12,2,-5),('east book aisle',12,2,5),('second floor',4,14,-7),('second balcony',4,14,15),('upper reading room',7,27,2),('upper lookout',7,27,13)]:v.goal(label,x,y,z)
    return v


def aspen_moot_hall():
    v=Voxels(radius=34,high=48)
    # Amberleaf, a welcoming forest meeting hall with hand-hewn timber, carved roof ridge,
    # inset hearth, side porches, council chamber and mezzanine.
    v.box(-25,-3,-17,25,-1,17,STONE);v.box(-26,0,-18,26,0,18,MOSS)
    v.box(-21,1,-12,21,1,12,WOOD);v.box(-20,2,-11,20,15,11,AIR)
    for z in (-12,12):
        v.box(-21,2,z,21,13,z,SAND)
        for x in range(-20,21,5):
            v.column(x,z,2,14,LOG);v.box(x-1,2,z-1,x+1,3,z+1,STONE)
            if x+3<=20:v.box(x+1,5,z,x+3,9,z,CYAN)
        v.box(-22,10,z,22,10,z,LOG);v.box(-22,14,z,22,14,z,WOOD)
    for x in (-21,21):
        v.box(x,2,-12,x,13,12,SAND)
        for z in (-10,-5,5,10):v.column(x,z,2,14,LOG);v.box(x,5,z-1,x,8,z+1,ICE)
        v.box(x,2,-2,x,7,2,AIR)
    for t in range(13):
        zz=12-t;y=15+t
        for z in (-zz,zz):
            v.box(-23,y,z,23,y,z,WOOD)
            for x in (-22,-15,-7,0,7,15,22):v.box(x,y+1,z,x,y+1,z,LOG)
        for x in (-21,21):v.box(x,y,-zz,x,y,zz,SAND)
    v.box(-24,28,0,24,28,0,LOG)
    for x in (-24,-18,-9,0,9,18,24):v.set(x,29,0,GOLD if x%9==0 else COPPER)
    for x in (-22,22):
        for z in range(-5,6):
            yy=17+abs(z);v.set(x,yy,z,COPPER);v.set(x,yy+1,z,GOLD if z%2 else IVORY)
        v.box(x,18,-2,x,22,2,ICE);v.column(x,0,18,22,LOG)
    # Safe luminous hearth, community benches and council dais.
    v.box(-4,1,-4,4,1,4,STONE);v.box(-3,2,-3,3,2,3,DARK);v.box(-2,3,-2,2,3,2,LIGHT)
    for x in (-7,7):
        v.box(x-1,2,-9,x+1,2,9,WOOD)
        for z in (-8,-4,4,8):v.column(x,z,3,4,LOG)
    v.box(12,2,-8,19,2,8,CUT);v.box(16,3,-3,18,3,3,WOOD);v.box(18,4,-3,18,5,3,LOG)
    v.box(-19,9,-10,-10,9,10,WOOD);v.box(-19,10,-10,-10,14,10,AIR)
    for z in range(-10,11):v.set(-10,10,z,LOG)
    v.box(-12,9,-8,-10,9,1,AIR);stair(v,-11,2,-11,-7,1,9,3);v.box(-14,9,-10,-10,9,-7,WOOD)
    for s in (-1,1):
        v.box(s*22,1,-6,s*26,1,6,WOOD)
        for z in (-5,5):pillar(v,s*25,z,2,8,LOG,STONE)
        v.box(s*22,8,-7,s*27,8,7,WOOD)
        stair(v,s*28,0,s*23,0,0,1,5);v.box(s*20,2,-2,s*25,6,2,AIR)
    for x,z in ((-19,-16),(19,-16),(-19,16),(19,16)):
        garden(v,x,z,1,3)
        v.disk(x,z,5,6,2,LEAF);v.disk(x,z,7,7,1,LEAF2)
    for x in (-13,13):
        for z in (-15,15):
            lantern(v,x,z,1);v.box(x,4,z-1,x,6,z,'yellow_wool' if x<0 else 'orange_wool')
    for label,x,y,z in [('west entrance',-23,2,0),('east entrance',23,2,0),('hearth aisle',0,2,6),('council',15,3,6),('loft',-16,10,-6),('north porch',-23,2,4)]:v.goal(label,x,y,z)
    return v


def aqueduct():
    v=Voxels(radius=67,low=-12,high=55)
    # Silver Run: a long two-tier aqueduct, functional enclosed water channel and separate
    # pedestrian ridge. Each pier is ornamented and grounded, arches have actual openings.
    for x in range(-54,55,18):
        v.box(x-4,-6,-5,x+4,0,5,STONE);v.box(x-3,1,-4,x+3,26,4,CUT)
        v.box(x-4,2,-5,x+4,3,5,IVORY);v.box(x-4,12,-5,x+4,13,5,STONE)
        v.box(x-4,23,-5,x+4,24,5,IVORY)
        for z in (-5,5):
            pillar(v,x,z,4,12,COLUMN,STONE);pillar(v,x,z,14,23,IVORY,CUT)
            v.set(x,13,z,LIGHT);v.set(x,24,z,TEAL)
    # Vaults in every span, separated by the upper arcade cornice.
    for x in range(-45,46,18):
        for z in (-3,3):
            arch(v,x,1,z,6,12,1,STONE,IVORY)
            arch(v,x,14,z,6,10,1,CUT,TEAL)
        # Clear the complete vault depth, preserve both arch surrounds above.
        v.box(x-4,1,-4,x+4,7,4,AIR);v.box(x-4,14,-4,x+4,19,4,AIR)
    v.box(-58,25,-6,58,25,6,STONE)
    v.box(-59,26,-7,59,26,7,IVORY);v.box(-58,27,-4,58,27,4,CUT)
    # Retained water channel with bottom/end caps, no free-flowing unsupported source.
    v.box(-55,28,-1,55,28,1,WATER)
    v.box(-56,28,-2,56,28,-2,TEAL);v.box(-56,28,2,56,28,2,TEAL)
    v.box(-56,28,-1,-56,28,1,CUT);v.box(56,28,-1,56,28,1,CUT)
    for z in (-5,5):
        v.box(-58,27,z-1,58,27,z+1,IVORY)
        v.box(-58,28,z+(-1 if z<0 else 1),58,28,z+(-1 if z<0 else 1),CUT)
        for x in range(-54,55,6):v.set(x,29,z+(-1 if z<0 else 1),LIGHT)
    # Independent end towers/stair cores with landings leading to both top walks.
    for x in (-60,60):
        v.octagon(x,0,-1,29,6,CUT,4);v.octagon(x,0,1,26,4,AIR);v.octagon(x,0,0,0,6,IVORY)
        v.box(x-2,1,-7,x+2,6,-3,AIR);v.octagon(x,0,27,27,6,IVORY)
        spiral(v,x,0,1,27,3,STONE)
        for y in (8,17,25):
            for z in (-6,6):v.box(x-1,y,z,x+1,y+4,z,ICE);v.set(x,y+5,z,LIGHT)
        v.box(x-6,28,-5,x+6,30,5,AIR)
        v.box(x-6,27,-5,x+6,27,5,IVORY)
        for z in (-6,6):pillar(v,x,z,28,36,IVORY,STONE)
        v.box(x-6,36,-7,x+6,36,7,TEAL);finial(v,x,0,37,TEAL)
        spiral(v,x,0,1,27,3,STONE)
    # Lower inspection path along south side links bases; piers remain solid.
    v.box(-62,0,-9,62,0,-7,ANDESITE)
    for x in (-54,-18,18,54):lantern(v,x,-10,0)
    for label,x,y,z in [('west base',-60,1,-7),('lower inspection path',0,1,-8),('east base',60,1,-7),('west stair landing',-60,28,-3),('ridge walk',0,28,-5),('east ridge',55,28,-5)]:v.goal(label,x,y,z)
    return v


def sky_burial():
    v=Voxels(radius=38,low=-22,high=62)
    # Whitewind Necropolis: a high plateau memorial, open processional court, seven crypt
    # chambers and a lower pilgrimage vault. Monument is not a recolored tower.
    v.octagon(0,0,-4,0,33,STONE);v.octagon(0,0,1,1,31,IVORY)
    for y,r,m in ((2,28,CUT),(3,25,IVORY),(4,22,STONE)):
        v.octagon(0,0,y,y,r,m)
    mosaic(v,0,0,5,20,IVORY,SLATE)
    # Central stepped obelisk and four winged open shrine niches.
    for y,r in ((6,8),(7,7),(8,6),(9,5),(10,4)):
        v.octagon(0,0,y,y,r,CUT)
    for y in range(11,39):
        r=3 if y<22 else 2 if y<33 else 1;v.box(-r,y,-r,r,y,r,IVORY)
        if y%5==0:v.box(-r-1,y,-r-1,r+1,y,r+1,TEAL)
    v.box(-1,39,-1,1,39,1,AMETHYST);v.set(0,40,0,LIGHT);v.set(0,41,0,GOLD)
    for s1,s2 in ((1,1),(1,-1),(-1,1),(-1,-1)):
        x,z=s1*13,s2*13
        v.box(x-4,5,z-4,x+4,5,z+4,STONE)
        for dx,dz in ((-3,-3),(-3,3),(3,-3),(3,3)):pillar(v,x+dx,z+dz,6,14,IVORY,CUT)
        for y,r in ((14,4),(15,3),(16,2),(17,1)):v.octagon(x,z,y,y,r,TEAL,max(0,r-1))
        v.box(x-1,6,z-2,x+1,6,z+2,IVORY);v.set(x,7,z,AMETHYST);finial(v,x,z,18,TEAL)
    for s in (-1,1):
        stair(v,0,s*34,0,s*18,0,5,5);stair(v,s*34,0,s*18,0,0,5,5)
    # Underground tombs with supported stone floors and complete explicit carving.
    v.box(-20,-17,-18,20,-7,18,DARK);v.box(-18,-16,-16,18,-8,16,AIR)
    v.box(-19,-16,-2,19,-8,2,AIR);v.box(-2,-16,-17,2,-8,17,AIR)
    for x in (-12,0,12):
        for z in (-10,10):
            v.box(x-4,-17,z-4,x+4,-17,z+4,CUT)
            v.box(x-3,-16,z-3,x+3,-9,z+3,AIR)
            for dx,dz in ((-3,-3),(-3,3),(3,-3),(3,3)):pillar(v,x+dx,z+dz,-16,-9,COLUMN,STONE)
            v.box(x-1,-16,z-1,x+1,-16,z+1,IVORY);v.set(x,-15,z,LIGHT)
    # Lower axial corridor and a stair from south court into the burial vault.
    v.box(-3,-16,-18,3,-5,-9,AIR)
    v.box(-3,-17,7,3,6,31,AIR);stair(v,0,30,0,7,0,-17,5);v.box(-2,1,31,2,1,31,IVORY);v.box(-2,2,31,2,4,31,AIR)
    # Keep a roof above crypt. Stair enters via an isolated south-side trench.
    v.box(-3,-16,3,3,-12,7,AIR);v.box(-3,-17,3,3,-17,7,IVORY)
    # Entrance under a stone gate and paths toward raised shrines.
    arch(v,0,1,29,4,10,1,IVORY,TEAL)
    for x,z in ((-23,-18),(23,-18),(-23,18),(23,18)):lantern(v,x,z,1)
    for label,x,y,z in [('south court',0,1,33),('east terrace',18,6,0),('west terrace',-18,6,0),('upper memorial',0,6,-12),('crypt lower landing',0,-16,6),('west burial chamber',-12,-16,-13),('east burial chamber',12,-16,13)]:v.goal(label,x,y,z)
    return v


def silk_prison():
    v=Voxels(radius=35,low=-24,high=27)
    # The Silken Bastille: two full underground levels, guard's court, cell corridors,
    # service escape passage and a lower ritual chamber. Not a one-room box.
    for yy in (-19,-10,-1):
        v.box(-26,yy,-22,26,yy,22,SLATE)
    # Outer retaining masonry, sealed roofs and individually separated inmate chambers.
    v.box(-26,-18,-22,-25,-2,22,DARK);v.box(25,-18,-22,26,-2,22,DARK)
    v.box(-24,-18,-22,24,-2,-21,DARK);v.box(-24,-18,21,24,-2,22,DARK)
    for base in (-19,-10):
        v.box(-24,base+1,-20,24,base+8,20,AIR)
        v.box(-24,base+8,-20,24,base+8,20,STONE)
        v.box(-4,base,-20,4,base,20,CUT)
        for x in (-18,-8,8,18):
            # Four-by-two actual cells, with movable player clearance and iron bar partitions.
            for z in (-12,12):
                v.box(x-4,base+1,z-5,x+4,base+7,z+5,STONE)
                v.box(x-3,base+1,z-4,x+3,base+6,z+4,AIR)
                front=z+(-5 if z>0 else 5)
                for xx in range(x-3,x+4,2):v.column(xx,front,base+1,base+4,'iron_bars')
                v.box(x-1,base+1,front,x+1,base+3,front,AIR)
                v.box(x-2,base+1,z-2,x,base+1,z-1,WOOD)
                v.set(x,base+5,z,LIGHT)
        for z in (-18,-6,6,18):
            for x in (-5,5):pillar(v,x,z,base+1,base+7,COLUMN,STONE);v.set(x,base+6,z,LIGHT)
        # Wide cross corridor remains unblocked, even in completely solid host terrain.
        v.box(-24,base+1,-3,24,base+5,3,AIR);v.box(-3,base+1,-20,3,base+5,20,AIR)
    # Individual cell niches: broken webs, reading shelves, stone benches and varying
    # floor insets keep the underground plan legible without adding unverified actors.
    for base in (-19,-10):
        for x in (-18,-8,8,18):
            for z in (-12,12):
                if (x*z)>0:
                    v.box(x+2,base+1,z-2,x+2,base+2,z,BOOK)
                    v.set(x-2,base+5,z+3,'cobweb')
                else:
                    v.box(x+1,base+1,z-2,x+2,base+1,z-1,CUT)
                    v.set(x+2,base+5,z+3,'cobweb')
                v.set(x,base,z,SLATE)
        for z in (-16,-10,10,16):
            v.box(-2,base,z,2,base,z,IVORY)
            v.set(0,base,z,TEAL if base==-10 else AMETHYST)
    # Isolated watch desk and checkered lower seal. No untested loot or mob actors.
    v.box(-2,-9,12,2,-9,14,WOOD);v.set(0,-8,14,LIGHT)
    for x in range(-23,-16):
        for z in range(-3,4):
            if (x+z)%2==0:v.set(x,-19,z,SLATE)
            else:v.set(x,-19,z,AMETHYST)
    # Surface forecourt with an actual entrance pavilion and stairs through both slabs.
    v.box(-13,0,-16,13,0,16,CUT);v.box(-12,1,-15,12,6,15,AIR)
    for x in (-10,10):
        for z in (-12,12):pillar(v,x,z,1,10,IVORY,DARK)
    v.box(-12,10,-14,12,10,14,SLATE);arch(v,0,1,-15,5,8,1,STONE,TEAL)
    v.box(-3,-10,-17,3,-1,2,AIR);stair(v,0,-16,0,-3,0,-10,5)
    # Next flight turns east, separate from the first stair, down to lower prison.
    v.box(2,-18,3,16,-9,7,AIR);stair(v,2,5,16,5,-10,-19,5)
    # Lower ceremonial hall with escape corridor at north edge and central seal.
    v.box(-24,-18,-4,-16,-12,4,AIR)
    v.box(-23,-19,-3,-17,-19,3,CUT);v.box(-22,-18,-2,-20,-18,2,AMETHYST);v.set(-21,-17,0,LIGHT)
    v.box(15,-18,-22,19,-14,-19,AIR);v.box(15,-19,-26,19,-19,-21,STONE)
    v.box(15,-18,-26,19,-14,-19,AIR)
    for label,x,y,z in [('entry',0,1,-16),('first lower floor',-4,-9,-3),('first cell wing',-18,-9,0),('lower level',16,-18,5),('lower west corridor',-12,-18,0),('ritual chamber',-19,-18,2),('escape passage',17,-18,-25)]:v.goal(label,x,y,z)
    return v

DESIGNS={'fantasy_star_dome':star_dome,'fantasy_astral_gate':astral_gate,'fantasy_ancient_sanctuary':sanctuary,'fantasy_ancient_city':ancient_city,'fantasy_ashen_sky_observatory':ashen_observatory,'fantasy_cliffside_library':cliffside_library,'fantasy_aspen_moot_hall':aspen_moot_hall,'fantasy_aqueduct':aqueduct,'fantasy_sky_burial':sky_burial,'fantasy_silk_prison':silk_prison}


def cuboids(v):
    # Exact disjoint serialization: merge x-runs across z, then across y. O(number of voxels).
    active={};out=[];r=v.radius;ys,zs,xs=np.where(v.a!=0)
    ymin,ymax=int(ys.min()),int(ys.max());zmin,zmax=int(zs.min()),int(zs.max());xmin,xmax=int(xs.min()),int(xs.max())
    for yy in range(ymin,ymax+2):
        rects=[];zactive={}
        if yy<=ymax:
            for zz in range(zmin,zmax+2):
                runs=set()
                if zz<=zmax:
                    row=v.a[yy,zz,xmin:xmax+1];changes=np.flatnonzero(np.r_[True,row[1:]!=row[:-1],True])
                    for a,b in zip(changes,changes[1:]):
                        mat=int(row[a]);
                        if mat:runs.add((int(a)+xmin,int(b)-1+xmin,mat))
                for key in list(zactive):
                    if key not in runs:
                        start=zactive.pop(key);rects.append((key[0],key[1],start,zz-1,key[2]))
                for key in runs:zactive.setdefault(key,zz)
        keys=set(rects)
        for key in list(active):
            if key not in keys:
                start=active.pop(key);x0,x1,z0,z1,m=key;out.append((x0-r,start+v.low,z0-r,x1-r,yy-1+v.low,z1-r,v.names[m]))
        for key in keys:active.setdefault(key,yy)
    return sorted(out,key=lambda a:(a[1],a[2],a[0],a[4],a[5],a[3],a[6]))


def write_script(v,path):
    boxes=cuboids(v);lines=['// Original Fantasy R16 architecture: deterministic, disjoint cells; authoring source recovery-r16/art/architecture.py.']
    for x0,y0,z0,x1,y1,z1,mat in boxes:
        coords=[];loops=[]
        for axis,lo,hi in zip('xyz',(x0,y0,z0),(x1,y1,z1)):
            if lo==hi:coords.append(str(lo))
            else:coords.append(axis);loops.append(f'for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{')
        lines.append(''.join(loops)+f'block({",".join(coords)},"minecraft:{mat}",true);'+'}'*len(loops))
    path.write_text('\n'.join(lines)+'\n')
    return len(boxes)


def metrics(v):
    b=v.bounds();counts=collections.Counter();h=hashlib.sha256();
    for x,y,z,m in sorted(v.entries()):counts[m]+=1;h.update(f'{x},{y},{z},minecraft:{m}\n'.encode())
    return {'bounds_nonair':b,'dimensions':[b[i+3]-b[i]+1 for i in range(3)],'explicit_cells':sum(counts.values()),'occupied_nonair':sum(n for m,n in counts.items() if m!='air'),'air_clearance':counts.get('air',0),'distinct_materials':len([k for k in counts if k!='air']),'counts':dict(sorted(counts.items())),'voxel_sha256':h.hexdigest(),'goals':v.goals}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);args=ap.parse_args();d=args.out;d.mkdir(parents=True,exist_ok=False)
    records={}
    for sid,fn in DESIGNS.items():
        v=fn();p=d/(sid+'.tesf');n=write_script(v,p);info=metrics(v);info['cuboids']=n;info['tesf_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();records[sid]=info
        print(sid,info['dimensions'],info['occupied_nonair'],n,info['distinct_materials'])
    (d/'metrics.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':main()
