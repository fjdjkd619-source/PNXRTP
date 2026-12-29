"""The Prism Colossus, an immense inhabited crystal automaton.
Walk the lower reliquary, twin leg galleries, ribcage heart, descending arm
bridges, and helmet observatory. All geometry is original authored voxels;
no external build, no decorative-only 'boss' claim.
"""
from architecture import *
from architecture_study08 import supported_spiral
from architecture_study03 import supported_stair
ROOT='fantasy_prism_engine'
COPPER2='oxidized_cut_copper';COPPER3='exposed_cut_copper';BLACK='black_stained_glass';RUBY='red_stained_glass';CRYSTAL='light_blue_stained_glass'
CHESTS={
    (-19,1,16):('Apprentice of the Prism',[(4,'compass',1),(11,'amethyst_shard',4),(22,'bread',3)]),
    (20,-11,11):('Buried Core Reliquary',[(4,'diamond_pickaxe',1),(14,'diamond',2),(23,'echo_shard',3)]),
    (-18,39,6):('Workshop of the First Maker',[(4,'diamond_axe',1),(12,'gold_ingot',4),(22,'amethyst_shard',5)]),
    (18,63,0):('The Heart of the Colossus',[(4,'diamond_chestplate',1),(15,'echo_shard',3),(22,'gold_ingot',6)]),
    (-53,43,0):('Left Hand of the Titan',[(4,'bow',1),(12,'arrow',16),(20,'experience_bottle',4)]),
    (53,43,0):('Right Hand of the Titan',[(4,'diamond_sword',1),(11,'emerald',3),(21,'diamond',1)]),
    (0,90,8):('Crown of the First Maker',[(4,'diamond_helmet',1),(15,'amethyst_shard',6),(22,'gold_ingot',8)]),
}
SPAWNERS={(-20,-11,8):'minecraft:skeleton',(19,39,-2):'minecraft:stray'}
TRIAL=(-18,63,0);VAULT=(0,-11,5)
ENTRY=40

def oval(v,cx,cz,y,rx,rz,m,inner=0):
    for z in range(cz-rz,cz+rz+1):
        n=round(rx*math.sqrt(max(0,1-((z-cz)/max(1,rz))**2)))
        if inner and rx-inner>0 and rz-inner>0 and abs(z-cz)<=rz-inner:
            h=round((rx-inner)*math.sqrt(max(0,1-((z-cz)/(rz-inner))**2)))
            if n>h:v.box(cx-n,y,z,cx-h-1,y,z,m);v.box(cx+h+1,y,z,cx+n,y,z,m)
        else:v.box(cx-n,y,z,cx+n,y,z,m)

def gear(v,cx,cy,cz,r,axis='z',mat=TEAL):
    # Chunk-safe stepped rings: face in X/Y or Z/Y, raised teeth and hub.
    for dy in range(-r-3,r+4):
        for d in range(-r-3,r+4):
            dist=math.hypot(d,dy);a=math.atan2(dy,d);tooth=(int((a+math.pi)*16/math.tau)%2)==0
            if not (r-2<=dist<=r+2+(1 if tooth else -1) or dist<=2 or (min(abs(d),abs(dy))<=1 and dist<=r-1)):continue
            color=GOLD if dist>=r+1 else IVORY if dist>=r-1 else LIGHT if dist<=2 else mat
            for depth in (0,1):
                x,z=(cx+d,cz+depth) if axis=='z' else (cx+depth,cz+d)
                v.set(x,cy+dy,z,color)

def spiral_landing(v,cx,cz,y,r,tx,tz,base=STONE):
    pts=[];pts.extend((x,-r) for x in range(-r,r+1));pts.extend((r,z) for z in range(-r+1,r+1));pts.extend((x,r) for x in range(r-1,-r-1,-1));pts.extend((-r,z) for z in range(r-1,-r,-1))
    dx,dz=pts[(y-1)%len(pts)];x,z=cx+dx,cz+dz
    # First extend out of the stair ring in its normal direction, then route
    # along the landing deck; keep the adjacent next/previous treads intact.
    ox=1 if dx==r else -1 if dx==-r else 0;oz=0 if ox else (1 if dz==r else -1)
    a=(x+ox,z+oz);b=(x+ox*3,z+oz*3)
    for xx,zz in ((a[0],a[1]),(x+2*ox,z+2*oz),(b[0],b[1])):v.set(xx,y,zz,base);v.box(xx,y+1,zz,xx,y+3,zz,AIR)
    # Always route around the outside of the spiral, never through its
    # core (the next turn's treads would block the opening). Beam supports
    # attach the cantilevered landing directly to the spinal wall.
    x0,z0=b;side=1 if (ox>0 or ox==0 and dx>=0) else -1;outer=cx+side*(r+6)
    points=[(x0,z0),(outer,z0),(outer,tz),(tx,tz)]
    for (a0,b0),(a1,b1) in zip(points,points[1:]):
        if a0==a1:
            v.box(a0-1,y,min(b0,b1),a0+1,y,max(b0,b1),base)
            v.box(a0-1,y+1,min(b0,b1),a0+1,y+3,max(b0,b1),AIR)
            v.box(a0,y-1,min(b0,b1),a0,y-1,max(b0,b1),CUT)
        else:
            v.box(min(a0,a1),y,b0-1,max(a0,a1),y,b0+1,base)
            v.box(min(a0,a1),y+1,b0-1,max(a0,a1),y+3,b0+1,AIR)
            v.box(min(a0,a1),y-1,b0,max(a0,a1),y-1,b0,CUT)
    return x,z

def colossus():
    v=Voxels(radius=82,low=-15,high=143)
    # Massive stepped plinth and ceremonial avenue. Sculpture sits on this
    # engineered base rather than disconnected floating limbs.
    for y,r,mat in ((-3,36,DARK),(-2,38,SLATE),(-1,40,CUT),(0,40,STONE)):
        v.octagon(0,0,y,y,r,mat)
    v.box(-7,-3,29,7,0,ENTRY,CUT);v.box(-5,1,28,5,4,ENTRY,AIR)
    for x in range(-32,33):
        for z in range(-31,32):
            if abs(x)+abs(z)>49:continue
            if min(abs(x-z),abs(x+z),abs(x),abs(z))<=1 or abs(math.hypot(x,z)-31)<.65:v.set(x,0,z,TEAL)
            elif (x*x+z*z)%37<2:v.set(x,0,z,AMETHYST)
    for x in (-30,30):
        pillar(v,x,23,1,12,COLUMN,TEAL);finial(v,x,23,13,AMETHYST)
        pillar(v,x,-23,1,12,COLUMN,TEAL);finial(v,x,-23,13,AMETHYST)
    # Deep reliquary under the giant. Axial stair from the forecourt, two
    # side chambers, a real key vault and hidden back corridor.
    v.octagon(0,0,-13,-2,29,SLATE);v.octagon(0,0,-12,-3,26,AIR)
    v.octagon(0,0,-12,-12,26,CUT)
    for x in (-19,-10,10,19):
        for z in (-10,10):pillar(v,x,z,-11,-4,COLUMN,TEAL)
    for x in (-20,20):
        v.box(x-5,-11,12,x+5,-4,12,DARK);arch(v,x,-11,9,4,7,1,IVORY,GOLD)
        v.box(x-3,-11,9,x+3,-8,12,AIR)
        mosaic(v,x,5,-12,4,SLATE,AMETHYST)
    v.box(-4,-11,12,4,-7,16,AIR);supported_stair(v,0,29,0,16,0,-12,5,CUT)
    v.box(-2,-11,7,2,-7,16,AIR)
    # Twin armoured legs: angular calf/ankle and knee gears. Internal lower
    # galleries have individual pillars and access from the central court.
    for side in (-1,1):
        cx=side*17
        v.box(cx-10,1,-10,cx+10,7,18,DARK);v.box(cx-8,1,-8,cx+8,6,16,AIR)
        v.box(cx-11,6,-11,cx+11,8,19,CUT);v.box(cx-10,9,-10,cx+10,10,17,TEAL)
        v.box(cx-6,1,13,cx+6,5,19,AIR);arch(v,cx,1,16,5,6,1,IVORY,GOLD)
        for y in range(10,38):
            rx=9 if y<20 else 10 if y<29 else 9;rz=8 if y<24 else 9
            oval(v,cx,-2,y,rx,rz,DARK,2)
            if y%7 in (0,1):oval(v,cx,-2,y,rx+1,rz+1,CUT,2)
            for z in (-2-rz,-2+rz):v.column(cx,z,y,y,COLUMN if y%5 else LIGHT)
        # Knee wheels: recessed bright spokes and bevels, attached to calf.
        gear(v,cx,24,7,8,mat=TEAL)
        for y in (12,30,36):oval(v,cx,-2,y,10,9,IVORY,2)
        v.box(cx-6,38,-8,cx+6,38,8,CUT);v.box(cx-6,39,-8,cx+6,45,8,AIR)
    # Pelvis: double vaulted hip chamber linking the legs and main spine.
    for y in range(34,48):
        rx=24+min(4,(y-34)//3);rz=13
        oval(v,0,-2,y,rx,rz,DARK,2)
        if y%5==0:oval(v,0,-2,y,rx+1,rz+1,CUT,2)
    v.box(-25,38,-12,25,38,11,STONE);v.box(-23,39,-10,23,45,9,AIR)
    for x in (-19,-9,9,19):pillar(v,x,8,39,45,COLUMN,TEAL)
    mosaic(v,0,4,38,9,CUT,TEAL)
    # Articulated chest and ribcage. Tapered waist, massive angular shoulders,
    # light-coloured ribs, translucent front and dark articulated inner walls.
    for y in range(45,82):
        rx=24+round(10*math.sin(math.pi*(y-45)/37));rz=13+round(3*math.sin(math.pi*(y-45)/37))
        oval(v,0,-2,y,rx,rz,DARK,2)
        if y%8 in (0,1):oval(v,0,-2,y,rx+2,rz+1,CUT,2)
        if 52<=y<=74:
            a=round(13*math.sqrt(max(0,1-((y-63)/12)**2)))
            if a:v.box(-a,y,10,a,y,13,CRYSTAL);v.set(0,y,14,TEAL)
        for x in (-rx,rx):v.column(x,-2,y,y,COLUMN if y%7 else GOLD)
    # A giant front-facing optical ring, with thick ribs and mechanical teeth.
    gear(v,0,63,15,12,mat=AMETHYST)
    for d in range(-11,12):
        if abs(d)>9:v.set(d,63,17,LIGHT)
    # Chest floors and interior. A ring deck around the actual hanging heart.
    for y in (48,62,76):
        oval(v,0,-2,y,27,13,STONE)
        if y==62:oval(v,0,0,y,8,8,AIR);oval(v,0,0,y,10,10,TEAL,8)
        for x in (-22,22):v.box(x-3,y+1,-7,x+3,y+6,7,AIR)
        v.box(-24,y+1,-10,24,y+3,9,AIR)
        for x in (-20,-11,11,20):pillar(v,x,-8,y+1,y+7,COLUMN,TEAL)
        for x in (-20,20):v.box(x-2,y+2,8,x+2,y+5,9,CRYSTAL)
    for y in range(55,74):
        radius=max(1,round(8*(1-abs(y-64)/10)))
        for z in range(-radius,radius+1):
            for x in range(-radius,radius+1):
                if abs(x)+abs(z)<=radius:v.set(x,y,z,LIGHT if abs(x)+abs(z)<radius-3 else AMETHYST if (x+y+z)%4 else CRYSTAL)
    v.column(0,0,74,76,GOLD)
    # Two distinct giant arm assemblies: shoulder gears, descending galleries,
    # thick elbow ribs and functional gauntlet reliquaries at the ends.
    for side in (-1,1):
        for d in range(26,54):
            x=side*d;y=62-round(min(26,d-26)*20/26);r=8 if d<33 else 6 if d<48 else 8
            v.box(x,y-3,-r,x,y+9,r,DARK)
            v.box(x,y+1,-r+2,x,y+6,r-2,AIR)
            v.box(x,y,-r+1,x,y,r-1,CUT if d%5 else GOLD)
            if d%5==0:v.box(x,y-3,-r-1,x,y+9,-r,COLUMN);v.box(x,y-3,r,x,y+9,r+1,COLUMN)
            v.set(x,y+7,0,TEAL if d%3 else LIGHT)
        gear(v,side*33,61,9,8,mat=TEAL)
        v.octagon(side*53,0,40,52,10,DARK,2);v.octagon(side*53,0,43,50,8,AIR)
        v.octagon(side*53,0,42,42,9,CUT);v.octagon(side*53,0,52,52,10,IVORY,8)
        for z in (-5,5):pillar(v,side*54,z,43,49,COLUMN,TEAL)
        for k in (-6,-2,2,6):v.box(side*61,37,k-1,side*63,43,k+1,CUT);v.set(side*63,44,k,LIGHT)
        # Continuous walkable descending gallery, repunch after decorative ribs.
        for d in range(21,54):
            x=side*d;y=62-round(min(26,max(0,d-26))*20/26);v.box(x,y,-2,x,y,2,STONE);v.box(x,y+1,-2,x,y+3,2,AIR)
        v.box(side*52,42,-3,side*55,42,3,CUT);v.box(side*52,43,-3,side*55,46,3,AIR)
        for d in range(47,52):
            x=side*d;y=62-round(min(26,max(0,d-26))*20/26);v.box(x,42,-2,x,y-1,2,DARK)
    # Helmet: octagonal skull, neck, eye lenses and crown prongs, with a
    # fully walkable high observatory and two distinct viewport balconies.
    v.octagon(0,-2,80,85,11,TEAL,8)
    for y in range(84,108):
        r=15 if y<99 else max(8,15-(y-99)//2)
        v.octagon(0,-2,y,y,r,DARK,2)
        if y%6 in (0,1):v.octagon(0,-2,y,y,r+1,CUT,2)
    v.octagon(0,-2,89,89,14,CUT);v.octagon(0,-2,90,102,12,AIR)
    v.box(-11,94,12,-3,98,13,CYAN);v.box(3,94,12,11,98,13,CYAN)
    for x in (-7,7):v.box(x-1,95,14,x+1,97,14,LIGHT);v.box(x-4,93,13,x+4,93,15,GOLD)
    for x in (-13,13):v.column(x,-2,101,112,COLUMN);v.set(x,113,-2,LIGHT)
    v.octagon(0,-2,105,107,13,CUT,10)
    for x,z in ((-8,-10),(8,-10),(-9,6),(9,6)):
        v.column(x,z,107,114,TEAL);finial(v,x,z,115,AMETHYST)
    v.box(-11,106,-3,11,106,-3,CUT);v.box(0,106,-13,0,106,9,CUT)
    v.column(0,-3,107,115,AMETHYST);v.set(0,116,-3,LIGHT)
    # Broad rear spinal ascent. Existing body plates are opened only where
    # the supported spiral and five real deck corridors require headroom.
    for y in range(1,91):
        v.octagon(0,-13,y,y,8,SLATE,6)
        v.octagon(0,-13,y,y,6,AIR)
        if y%8 in (0,1):v.octagon(0,-13,y,y,9,CUT,7)
        v.column(0,-21,y,y,TEAL if y%5 else LIGHT)
    v.box(-4,1,-22,4,6,-18,AIR);v.box(-5,0,-23,5,0,-8,CUT)
    # The long spiral occupies its own ring and reaches each deck. The
    # landings join rooms without crossing the shaft's other spiral treads.
    supported_spiral(v,0,-13,1,89,5)
    for y,x,z,name in ((38,0,0,'hip workshop'),(48,0,0,'lower heart gallery'),(62,12,-5,'heart upper ring'),(76,0,0,'shoulder terrace'),(89,0,6,'helmet observatory')):
        sx,sz=spiral_landing(v,0,-13,y,5,x,z)
        v.goal(name,x,y+1,z);v.goal(name+' stair',sx,y+1,sz)
    # Re-apply protected stair treads after landing carving, and broad entry.
    supported_spiral(v,0,-13,1,89,5)
    v.box(-5,1,-21,-4,4,-19,AIR);v.set(-5,0,-19,CUT)
    # Regional art pass: architecture-scale armour plates, royal crystal
    # crown, asymmetrical sceptre and shield, and luminous shoulder fins.
    # These are solid geometries attached to the main automaton, not sprites.
    for side in (-1,1):
        # Sculpted angular cheeks, layered jaw and pointed brows. The interior
        # lens gallery remains unobstructed at z<11.
        for k in range(10):
            x=side*(4+k);y=86+round(k*.7);z=12+round(3*math.sin(math.pi*k/10))
            v.box(x-1,y,z,x+1,y+4,z+1,IVORY);v.set(x,y+5,z+1,GOLD)
        v.line((side*3,98,15),(side*10,100,14),CUT,1)
        v.line((side*10,100,14),(side*14,104,10),TEAL,1)
        v.line((side*5,105,4),(side*10,112,3),CUT,2)
        v.line((side*10,112,3),(side*16,124,3),IVORY,2)
        v.line((side*16,124,3),(side*19,132,0),AMETHYST,1)
        v.set(side*19,133,0,LIGHT)
        # Widen shoulder silhouette with stepped armour from body to arm.
        for k in range(16):
            x=side*(21+k);y=73+round(8*math.sin(math.pi*k/15));r=max(2,7-round(abs(k-7)*.4))
            v.box(x,y,-4-r,x,y+2,-4+r,DARK)
            v.box(x,y+3,-4-r,x,y+3,-4+r,TEAL if k%3 else CUT)
            v.column(x,-4-r,y,y+3,CUT);v.column(x,-4+r,y,y+3,CUT)
            if k%3==0:v.set(x,y+4,-4+r,LIGHT)
        v.line((side*26,73,-10),(side*38,84,-13),COLUMN,2)
        v.line((side*38,84,-13),(side*51,96,-11),TEAL,2)
        # Narrow fan of faceted crystal blades with layered dark mounts.
        for k in range(4):
            x=side*(39+k*4);y=84+k*3;z=-13
            v.line((x,y,z),(side*(x*side+5),y+9,z-2),CUT,1)
            v.line((side*(x*side+5),y+9,z-2),(side*(x*side+10),y+16,z),AMETHYST,1)
            v.set(side*(x*side+10),y+17,z,LIGHT)
        # Armour knees and ribs with genuine thickness/ornamental relief.
        for y in range(12,34,4):
            for k in range(-4,5):
                x=side*17+k;z=-10-abs(k)//2
                v.box(x,y,z,x,y+1,z-1,CUT if k%2 else TEAL)
        for d in range(9,24):
            x=side*d;y=49+round((d-9)*.5);z=12-round((d-9)*.15)
            v.box(x,y,z,x,y+2,z+2,IVORY);v.set(x,y+3,z+2,GOLD if d%3==0 else TEAL)
    # Right gauntlet holds a huge prism sceptre. Axial gold/teal shaft, four
    # braced rings and faceted crystal at the summit; hand remains explorable.
    v.box(57,42,6,60,49,9,DARK)
    for y in range(43,94):
        v.octagon(59,7,y,y,2,TEAL if y%7 else GOLD)
        if y%9 in (0,1):v.octagon(59,7,y,y,3,CUT,2)
    for y in range(94,117):
        radius=max(1,round(10*(1-abs(y-105)/12)))
        for z in range(-radius,radius+1):
            for x in range(-radius,radius+1):
                if abs(x)+abs(z)<=radius:v.set(59+x,y,7+z,LIGHT if abs(x)+abs(z)<radius-3 else AMETHYST if (x+y+z)%4 else CRYSTAL)
    v.disk(59,7,103,103,13,TEAL,11);v.disk(59,7,104,104,13,GOLD,12)
    for k in range(8):
        a=k*math.tau/8;x=59+round(12*math.cos(a));z=7+round(12*math.sin(a))
        v.line((59,94,7),(x,103,z),CUT,1);v.line((x,104,z),(59,116,7),CUT,1)
        v.set(x,105,z,LIGHT)
    # Left gauntlet supports a massive ceremonial shield with heraldic star.
    v.box(-58,42,6,-48,48,13,DARK)
    for y in range(32,59):
        for x in range(-68,-37):
            xx=x+53;dy=y-45
            if abs(xx)+abs(dy)>22 or abs(xx)>15 or abs(dy)>13:continue
            v.box(x,y,13,x,y,15,DARK if abs(xx)+abs(dy)>19 else TEAL)
            if abs(xx)+abs(dy)>18 or abs(xx) in (14,15) or abs(dy) in (12,13):v.set(x,y,16,IVORY)
            elif min(abs(xx-dy),abs(xx+dy),abs(xx),abs(dy))<=1:v.set(x,y,16,GOLD)
            elif xx*xx+dy*dy<30:v.set(x,y,16,AMETHYST)
    v.box(-55,43,16,-51,47,17,AMETHYST);v.set(-53,45,18,LIGHT)
    # Colonnaded processional gate and carved approach pylons add human scale
    # to the titan silhouette, with actual supported steps through underneath.
    arch(v,0,1,34,5,11,1,IVORY,TEAL)
    for s in (-1,1):
        pillar(v,s*9,33,1,9,COLUMN,AMETHYST);finial(v,s*9,33,10,TEAL)
        for k in range(4):v.box(s*(13+k*2)-1,1,32,s*(13+k*2)+1,2,34,CUT);v.set(s*(13+k*2),3,33,LIGHT)
    # Column fragment above the low landing remains suspended from the next deck.
    v.column(11,-8,56,61,COLUMN)
    # Dark skeleton reliquary: separate actual enclosed crypt, no luminous
    # mosaic adjacent to conventional dark-mob spawner. Entry doglegs from
    # the main vault; native light-material envelope is tested independently.
    v.box(-27,-11,1,-13,-4,15,SLATE);v.box(-26,-11,2,-14,-5,14,AIR)
    v.box(-26,-12,2,-14,-12,14,DARK)
    v.box(-14,-11,7,-8,-8,9,AIR);v.box(-14,-12,7,-8,-12,9,STONE)
    # Art-detail pass: furnish the two hip-workshop side bays without
    # reducing the central spine or any tested traversal clearance. The paired
    # bays are intentionally related but have different bench / archive roles.
    for side in (-1,1):
        cx=side*14
        # Carved maker's bench with inset work surface and metal tool rail.
        v.box(cx-4,39,-5,cx+4,39,0,DARK)
        v.box(cx-3,40,-4,cx+3,40,-1,CUT)
        v.box(cx-2,41,-4,cx+2,41,-4,GOLD if side>0 else TEAL)
        v.box(cx-2,41,-1,cx+2,41,-1,IVORY)
        for dx in (-3,3):
            v.column(cx+dx,-3,40,43,CUT)
            v.set(cx+dx,44,-3,LIGHT)
        # Recessed folio wall, stepped marble jambs and gem-set keystone.
        v.box(cx-4,40,-9,cx+4,43,-9,BOOK)
        v.column(cx-5,-9,39,44,IVORY)
        v.column(cx+5,-9,39,44,IVORY)
        for dx in (-4,-2,0,2,4):
            v.set(cx+dx,44,-9,TEAL if (dx+side)%4 else AMETHYST)
        v.set(cx,45,-9,GOLD)
        # Two intentional seats, each backed by a low carved rail.
        for dx in (-2,2):
            v.box(cx+dx,39,3,cx+dx,40,3,WOOD)
            v.box(cx+dx-1,41,3,cx+dx+1,41,3,CUT)
        v.box(cx-4,39,5,cx+4,39,5,DARK)
        for dx in (-4,0,4):
            v.set(cx+dx,40,5,GOLD if dx==0 else TEAL)
        # Small floor compass inlay marks the two work disciplines.
        for dz in range(-2,3):
            for dx in range(-2,3):
                if abs(dx)+abs(dz)<=3:
                    v.set(cx+dx,38,2+dz,AMETHYST if dx==0 or dz==0 else TEAL if dx==dz else CUT)
        v.set(cx,38,2,LIGHT)
    # The upper crown observatory receives a navigational star chart rather
    # than another generic floor medallion. It leaves the spiral landing,
    # centerline and relic chest approach open.
    for dx in range(-7,8):
        for dz in range(-7,8):
            if abs(dx)+abs(dz)<=10 and (abs(dx)==abs(dz) or dx==0 or dz==0):
                v.set(dx,89,-2+dz,TEAL if (dx+dz)%4 else GOLD)
    for dx,dz in ((-6,-6),(6,-6),(-6,6),(6,6)):
        v.box(dx-1,90,-2+dz-1,dx+1,92,-2+dz+1,SLATE)
        v.box(dx,93,-2+dz,dx,95,-2+dz,AMETHYST)
        v.set(dx,96,-2+dz,LIGHT)
    # Enclose each of the four crown bearings in a narrow ribbed frame;
    # broad windows remain visible between the ribs.
    for side in (-1,1):
        for z in (-8,4):
            x=side*9
            v.column(x,z,91,99,IVORY)
            v.column(x+side,z,92,98,TEAL if z<0 else CUT)
            v.box(x-side,91,z-1,x-side,91,z+1,GOLD)
            v.box(x-side,99,z-1,x-side,99,z+1,CUT)
    # Raised layered shield bas-relief, a unique monumental face rather
    # than a flat colored heraldic picture. Brass petals form a recessed
    # prismatic center and step out into four accented bosses.
    for k in range(8):
        a=k*math.tau/8
        for t in range(3,10):
            x=-53+round(t*math.cos(a));y=45+round(t*.85*math.sin(a))
            v.box(x,y,16,x,y,17,GOLD if t%3==0 else IVORY)
            if t==8:v.set(x,y,18,TEAL if k%2 else AMETHYST)
    for dx,dy in ((-8,0),(8,0),(0,-7),(0,7)):
        v.box(-53+dx-1,45+dy-1,16,-53+dx+1,45+dy+1,17,IVORY)
        v.set(-53+dx,45+dy,18,AMETHYST)
    # Right gauntlet art: a maker's inlaid control desk and a crystal core
    # held by mechanical ribs. Keep the existing z=-1 walk lane unmodified.
    v.box(49,43,4,56,43,5,SLATE)
    v.box(50,44,4,55,44,4,GOLD)
    for x in (50,53,55):
        v.set(x,45,4,AMETHYST if x==53 else CYAN)
    v.box(55,43,-5,57,43,-4,CUT)
    v.column(56,-5,44,47,IVORY);v.set(56,48,-5,LIGHT)
    # Add actors last and guarantee two clear adjacent approach cells.
    for pos,m in [*((p,'chest')for p in CHESTS),*((p,'mob_spawner')for p in SPAWNERS),(TRIAL,'trial_spawner'),(VAULT,'vault')]:
        x,y,z=pos;v.box(x-1,y-1,z-1,x+1,y-1,z+1,CUT);v.box(x-1,y,z-1,x+1,y+2,z+1,AIR);v.set(x,y,z,m)
    for g in [('processional gate',0,1,39),('left foot',-19,1,17),('right foot',19,1,17),('spine entrance',-5,1,-19),('buried stair head',0,1,29),('buried stair foot',0,-11,16),('skeleton trial',-20,-11,7),('buried core',20,-11,10),('key vault',0,-11,4),('maker workshop',-18,39,5),('hip guardian',19,39,-3),('heart trial',-18,63,-1),('heart relic',18,63,-1),('left gauntlet',-53,43,-1),('right gauntlet',53,43,-1),('crown relic',0,90,7)]:v.goal(*g)
    return v
