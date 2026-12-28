"""Two distinct original natural sky territories, not architecture.
Medium: scalloped crescent tarn island. Giant: three-lobed highland massif."""
from __future__ import annotations
import math
import numpy as np
from architecture import Voxels
from natural_designs import h,wind_tree,thick_branch,leaf_cluster

def column_geology(v,x,z,bottom,top,soil,phase):
    yy=np.arange(bottom,top+1,dtype=float)
    a=np.full(len(yy),v.idx('stone'),dtype=np.uint16)
    band=np.sin(yy*.31+x*.12+phase)+np.cos(yy*.22-z*.19)
    a[band>.78]=v.idx('andesite');a[band<-.74]=v.idx('tuff')
    a[yy<bottom+4]=v.idx('deepslate')
    a[(yy>=top-3)&(yy<top)]=v.idx('dirt' if soil in ('grass_block','moss_block') else 'clay' if soil=='clay' else 'stone')
    a[-1]=v.idx(soil)
    v.a[bottom-v.low:top-v.low+1,z+v.radius,x+v.radius]=a

def medium_island():
    """Moonwake: asymmetric crescent-shaped shelf, enclosed tarn and pine ridge."""
    v=Voxels(radius=65,low=-66,high=52)
    topo={}
    for z in range(-48,49):
        for x in range(-60,61):
            angle=math.atan2(z/44,x/54)
            # Broad western lobe, narrow eastern promontory with a swept scalloped edge.
            r=math.sqrt((x/54)**2+(z/44)**2)
            rim=1+.09*math.sin(5*angle+.3)+.06*math.cos(9*angle)+.035*math.sin(x*.31+z*.24)
            # Shallow bite from the eastern rim, still one continuous territory.
            bite=((x-42)/22)**2+((z-12)/17)**2
            if r>rim or (bite<.30 and x>34):continue
            u=max(0,1-r/rim)
            ridge=11*math.exp(-((x+22)/20)**2-((z-9)/33)**2)+5*math.sin(x*.09+z*.08)
            top=round(4+ridge+7*u+2*math.cos(z*.27))
            # Tarn is a shallow contained basin within a distinct central bowl.
            lake=((x-9)/14)**2+((z+11)/11)**2
            if lake<1.6:top=min(top,3 if lake<.76 else 5+round((lake-.76)*4))
            bottom=round(top-8-44*u**.70-4*math.sin(x*.13-z*.18)*u)
            bottom=min(bottom,top-5)
            if lake<.76:
                top=3;bottom=min(bottom,-9);soil='clay'
            elif lake<1.4:
                top=max(top,6);soil='stone'
            elif u<.12:soil='stone'
            else:soil='grass_block' if h(x,top,z)>.12 else 'moss_block'
            column_geology(v,x,z,bottom,top,soil,.8)
            topo[x,z]=top
    # Water only in explicitly enclosed basin. The rim is raised to >=6.
    for (x,z),top in topo.items():
        lake=((x-9)/14)**2+((z+11)/11)**2
        if lake<.76:
            for yy in (4,5):v.set(x,yy,z,'water')
    # Wind-bent forest line around the western ridge, mixed irregular clumps.
    for i,(x,z) in enumerate(((-30,-18),(-22,13),(-17,25),(-35,3),(-7,17),(25,-20),(29,-4),(-15,-29))):
        if (x,z) in topo:wind_tree(v,x,topo[x,z],z,9+(i%4),(-1 if i%2 else 1,1),i%3)
    # Irregular cliff needles and quartz seams.
    for x,z in ((-42,10),(-27,-34),(32,-19),(21,26),(-8,34)):
        if (x,z) not in topo:continue
        y=topo[x,z]
        for k in range(7):
            rr=max(1,4-k//2);v.disk(x,z,y+k,y+k,rr,'calcite' if k%3==0 else 'andesite')
    # The crescent bite can leave isolated needle-thin fringe columns.
    # Remove tiny geological specks only; never silently drop a substantial feature.
    from scipy.ndimage import label
    labels,count=label(v.a>1);sizes=np.bincount(labels.ravel())
    largest=1+int(np.argmax(sizes[1:]))
    for component in range(1,count+1):
        if component==largest:continue
        if sizes[component]>32:raise ValueError("unexpected disconnected island mass")
        v.a[labels==component]=0
    return v

def giant_island():
    """Aetherreach: mountainous three-lobed massif, valley, two tarns and drifting forest trail."""
    v=Voxels(radius=112,low=-83,high=66)
    topo={}
    # Three overlapping asymmetric lobes have distinct geological relief and a saddle.
    for z in range(-86,87):
        for x in range(-106,107):
            a=math.sqrt(((x+47)/57)**2+((z+7)/63)**2)
            b=math.sqrt(((x-21)/72)**2+((z-8)/75)**2)
            c=math.sqrt(((x-65)/40)**2+((z+18)/44)**2)
            raw=min(a,b,c)
            angle=math.atan2(z,x)
            rim=1+.055*math.sin(8*angle)+.035*math.cos(x*.17+z*.09)+.035*math.sin(z*.23)
            if raw>rim or abs(x)>104 or abs(z)>84:continue
            u=max(0,1-raw/rim)
            # Western basalt ridge and east highlands separated by a winding wooded valley.
            west=25*math.exp(-((x+49)/28)**2-((z-8)/36)**2)
            east=19*math.exp(-((x-47)/30)**2-((z+21)/29)**2)
            valley=8*math.exp(-((x-5-8*math.sin(z*.07))/13)**2)
            top=round(5+11*u+west+east-valley+4*math.sin(x*.086+z*.11)+2*math.cos(z*.21))
            lake1=((x+9)/16)**2+((z+21)/13)**2
            lake2=((x-47)/12)**2+((z-27)/10)**2
            lake=min(lake1,lake2)
            if lake<1.4:top=3 if lake<.75 else max(6,5+round((lake-.75)*5))
            thickness=12+58*u**.64+5*math.sin(x*.14-z*.10)*u
            bottom=max(-80,round(top-thickness))
            if lake<.75:bottom=min(bottom,-8);soil='clay'
            elif lake<1.4:soil='stone'
            elif top>32:soil='stone' if h(x,top,z)>.18 else 'calcite'
            elif u<.12:soil='stone'
            else:soil='grass_block' if h(x,top,z)>.16 else 'moss_block'
            column_geology(v,x,z,bottom,top,soil,2.1 if x<0 else -1.2)
            topo[x,z]=top
    for (x,z),top in topo.items():
        lake=min(((x+9)/16)**2+((z+21)/13)**2,((x-47)/12)**2+((z-27)/10)**2)
        if lake<.75:
            for yy in (4,5):v.set(x,yy,z,'water')
    # Varied forest corridors and small rocky pinnacles, not a scaled copy of Moonwake.
    tree_sites=[(-76,-23),(-65,16),(-42,31),(-38,-40),(-18,10),(-19,42),(4,6),(17,-12),
                (26,36),(38,-43),(57,-18),(72,9),(79,-20),(44,48),(-3,50),(58,17)]
    for i,(x,z) in enumerate(tree_sites):
        if (x,z) not in topo:continue
        lake=min(((x+9)/16)**2+((z+21)/13)**2,((x-47)/12)**2+((z-27)/10)**2)
        if lake>1.5:wind_tree(v,x,topo[x,z],z,10+i%6,(1 if i%2 else -1,(i%3)-1),i%3)
    for x,z in ((-85,4),(-56,35),(-40,-39),(2,-62),(27,58),(71,-34),(76,20)):
        if (x,z) not in topo:continue
        y=topo[x,z]
        for k in range(9):v.disk(x,z,y+k,y+k,max(1,5-k//2),'calcite' if k%3==0 else 'andesite')
    # Hanging tapered basalt formations follow the three distinct lobe centers.
    for x,z in ((-47,5),(-65,-22),(10,22),(35,-10),(68,-18),(20,-44)):
        if (x,z) not in topo:continue
        ys=[y for y in range(v.low,1) if v.at(x,y,z)>1]
        if not ys:continue
        bottom=min(ys)
        for k in range(1,11):
            if bottom-k<v.low:break
            v.disk(x,z,bottom-k,bottom-k,max(1,4-k//3),'tuff' if k%2 else 'deepslate')
    return v

NATURAL_STUDY05={'fantasy_floating_island':medium_island,'fantasy_floating_island_giant':giant_island}
