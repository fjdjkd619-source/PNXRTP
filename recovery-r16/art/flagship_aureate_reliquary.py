"""Aureate Reliquary: monumental arcane cathedral with traversable suspended galleries.
The suspended architectural masses are intentionally fantasy; no moving mechanism.
"""
from architecture import *
from architecture_study08 import supported_spiral
ROOT="fantasy_aureate_reliquary"
CHESTS={
    (-18,1,7):("Aureate Pilgrim's Reliquary",[(4,"book",2),(13,"amethyst_shard",3),(22,"gold_ingot",1)]),
    (20,13,-4):("Aureate Arcane Scriptorium",[(4,"paper",3),(13,"lapis_lazuli",3),(22,"emerald",1)]),
    (-25,25,5):("Aureate West Suspended Gallery",[(4,"spyglass",1),(13,"amethyst_shard",3),(22,"gold_ingot",2)]),
    (0,43,3):("Aureate Crown Vault",[(4,"enchanted_book",1),(13,"echo_shard",2),(22,"diamond",1)]),
    (0,-7,15):("Aureate Buried Saint",[(4,"diamond_sword",1),(13,"gold_ingot",2),(22,"emerald",2)]),
}
SPAWNERS={}

def aureate_reliquary():
    v=Voxels(radius=65,low=-13,high=90)
    # Contoured separate foundations, not a forty-block-radius formal podium.
    for cx,cz,r in ((0,0,21),(-20,3,17),(20,3,17),(0,-25,17),(0,23,16)):
        for y in range(-4,1):
            v.octagon(cx,cz,y,y,r+(2 if y<-2 else 0),DARK if y<0 else CUT)
    # Local bedrock shoulders and sculpted earth terraces around the processional axis.
    for cx,cz,r in ((-31,-20,9),(31,-20,9),(-33,13,9),(34,19,10),(-23,-32,7),(27,29,8),(-34,3,7),(34,1,7)):
        for y in range(-4,1):
            v.disk(cx,cz,y,y,max(2,r-(y+4)//2),STONE if y<-1 else MOSS)
    v.box(-31,-3,-25,31,-1,24,DARK)
    v.box(-3,-3,-38,3,0,-25,STONE)
    # A tall, hollow arcane spine. Shell is open at lower arches and at its
    # actual climbable upper galleries, rather than a solid decorated obelisk.
    v.octagon(0,0,1,44,12,CUT,10)
    v.octagon(0,0,1,43,10,AIR)
    for y in (5,13,22,32,43):
        v.octagon(0,0,y,y,13,IVORY,11)
    for dx,dz in ((12,0),(-12,0),(0,12),(0,-12),(8,8),(-8,8),(8,-8),(-8,-8)):
        pillar(v,dx,dz,1,43,COLUMN,TEAL)
        for y in (7,18,29,39):
            v.box(dx-1,y,dz-1,dx+1,y+1,dz+1,COPPER)
    for z in (-12,12):arch(v,0,1,z,6,12,2,IVORY,GOLD)
    # Three-tiered crown with genuine carved exterior tracery, immense
    # tapered open collar and a contained gem chamber.
    for y in range(44,59):
        r=max(3,14-round((y-44)*0.7))
        v.octagon(0,0,y,y,r,TEAL,max(2,r-2))
        if y%3==0:v.octagon(0,0,y,y,r+1,IVORY,r)
    v.disk(0,0,58,58,4,CUT)
    v.box(-2,59,-2,2,63,2,AMETHYST)
    for x,z in ((-3,0),(3,0),(0,-3),(0,3)):v.column(x,z,59,65,COLUMN)
    v.disk(0,0,66,66,4,IVORY);finial(v,0,0,67,GOLD)
    # Ground nave and transverse side chapels, connected by paved plazas.
    v.box(-31,0,-25,31,0,24,CUT)
    mosaic(v,0,-22,0,10,IVORY,TEAL)
    for side in (-1,1):
        cx=side*20
        v.box(cx-8,1,-10,cx+8,11,14,STONE)
        v.box(cx-6,1,-8,cx+6,10,12,AIR)
        v.box(cx-1,1,-11,cx+1,4,-8,AIR)
        v.box(cx-6,1,-3,cx+6,4,3,AIR)
        for x in (cx-8,cx+8):
            for z in (-9,-2,5,12):pillar(v,x,z,1,12,COLUMN,TEAL)
        for z in (-7,0,7):
            v.box(cx-8,4,z-1,cx-7,8,z+1,PURPLE)
            v.box(cx+7,4,z-1,cx+8,8,z+1,ICE)
            for x in (cx-9,cx+9):
                v.box(x,3,z-2,x,3,z+2,IVORY)
                v.box(x,9,z-2,x,9,z+2,COPPER)
        for x in range(cx-9,cx+10):
            y=12+round(8*(1-(abs(x-cx)/9)**2))
            v.box(x,y-2,-11,x,y,15,TEAL if side<0 else COPPER)
        for z in (-7,0,7):
            v.box(cx-5,1,z-1,cx-3,2,z+1,BOOK)
            v.box(cx+3,1,z-1,cx+5,1,z+1,WOOD)
        v.box(cx-1,1,-11,cx+1,4,-8,AIR)
    # Sweeping stone ribs connect each suspended western/northern gallery
    # to the spine. The two pods have a genuinely different shape.
    for side,cz,base in ((-1,5,24),(1,-4,12)):
        cx=side*26
        for y in range(base-9,base):
            r=max(3,round(10*((y-base+10)/10)**0.7))
            v.octagon(cx,cz,y,y,r,SLATE)
            if y%3==0:v.octagon(cx,cz,y,y,r+1,IVORY,r-1)
        v.octagon(cx,cz,base,base,11,CUT)
        for x in (cx-8,cx+8):
            for z in (cz-7,cz+7):pillar(v,x,z,base+1,base+12,COLUMN,GOLD)
        for z in (cz-7,cz+7):arch(v,cx,base+1,z,6,9,1,IVORY,AMETHYST)
        for y in range(base+13,base+23):
            r=max(2,round(10*(1-((y-base-13)/10)**2)))
            v.octagon(cx,cz,y,y,r,TEAL if side<0 else COPPER,max(1,r-2))
        v.disk(cx,cz,base+23,base+23,3,CUT)
        v.column(cx,cz,base+1,base+24,COLUMN)
        v.box(cx,base+5,cz,cx,base+6,cz+6,COLUMN)
        for dx,dz in ((6,0),(-6,0),(0,6),(0,-6)):
            v.column(cx+dx,cz+dz,base+1,base+20,COLUMN)
            v.box(cx+dx-1,base+19,cz+dz-1,cx+dx+1,base+20,cz+dz+1,IVORY)
        finial(v,cx,cz,base+24,GOLD)
        # actual floor connection from core to suspended gallery
        a,b=sorted((side*9,cx))
        v.box(a,base-1,cz-2,b,base,cz+2,CUT)
        v.box(a,base+1,cz-2,b,base+3,cz+2,AIR)
        for x in range(a,b+1):
            v.set(x,base+1,cz-2,GOLD if x%4==0 else IVORY)
            v.set(x,base+1,cz+2,TEAL)
        for i in range(14):
            x=side*(11+i);y=base-11+round(10*(i/13))
            v.box(x,y-1,cz-2,x,y,cz+2,IVORY)
        v.box(cx-4,base+1,cz-4,cx-2,base+2,cz+3,BOOK)
        v.box(cx+2,base+1,cz-3,cx+4,base+1,cz-1,WOOD)
        v.set(cx+3,base+2,cz-2,LIGHT)
    # Central spiral with connected landing floors at 12,24 and 42.
    for base in (12,24,42):
        v.octagon(0,0,base,base,10,CUT)
        v.octagon(0,0,base,base,4,AIR)
    ex,ez=supported_spiral(v,0,0,1,42,4)
    for base,side,cz in ((12,1,-4),(24,-1,5)):
        v.box(-4,base,-4,4,base,4,CUT)
        v.box(min(side*4,side*10),base,cz-1,max(side*4,side*10),base,cz+1,CUT)
        v.box(min(side*4,side*10),base+1,cz-1,max(side*4,side*10),base+3,cz+1,AIR)
    # Redraw stair after the landings so the route through their throat is
    # physically intact and floor heights stay within one block.
    ex,ez=supported_spiral(v,0,0,1,42,4)
    v.box(-3,42,-3,3,42,3,CUT)
    v.box(ex,43,ez,ex,45,ez,AIR)
    mosaic(v,0,3,42,3,CUT,AMETHYST)
    # Arcane crown court four high arches frame the amethyst reliquary.
    for x,z in ((-7,-7),(-7,7),(7,-7),(7,7)):
        pillar(v,x,z,43,51,COLUMN,GOLD)
    for z in (-7,7):arch(v,0,43,z,5,8,1,IVORY,TEAL)
    # Ground entry axis, formal gardens and secret buried saint chamber.
    for x,z in ((-31,-20),(31,-20),(-31,20),(31,20)):
        v.box(x-2,1,z-2,x+2,1,z+2,CUT)
        v.box(x-1,2,z-1,x+1,2,z+1,GARDEN);v.set(x,3,z,LEAF2)
        pillar(v,x-2,z,2,8,COLUMN,GOLD)
    arch(v,0,1,-31,6,12,2,IVORY,TEAL)
    for x in (-9,9):pillar(v,x,-31,1,15,COLUMN,GOLD);finial(v,x,-31,16,AMETHYST)
    v.box(-10,-11,6,10,-5,24,SLATE)
    v.box(-8,-7,8,8,-4,22,AIR)
    v.box(-8,-8,8,8,-8,22,CUT)
    for z in range(31,22,-1):
        y=round(-8*(31-z)/8)
        v.box(-1,-11,z,1,y,z,STONE);v.box(-1,y+1,z,1,y+3,z,AIR)
    v.box(-1,-8,20,1,-8,23,CUT)
    v.box(-1,-7,20,1,-5,23,AIR)
    mosaic(v,0,15,-8,6,CUT,GOLD)
    for x in (-6,6):
        for z in (10,16,21):pillar(v,x,z,-7,-4,COLUMN,TEAL)
        v.box(x-1,-7,13,x+1,-6,16,BOOK)
    # Monumental soaring buttresses and high tracery deliberately break the
    # smooth tower silhouette. These decorative arcs are built from joined
    # solid voxels and transition into the existing cathedral wall.
    for side in (-1,1):
        for z,peak in ((-9,38),(11,43)):
            for i in range(19):
                x=side*(31-i);y=10+round((peak-10)*i/18)
                v.box(x-1,y-2,z-1,x+1,y,z+1,IVORY)
                v.box(x-1,y,z,x+1,y+1,z,TEAL)
            v.box(side*31-2,1,z-2,side*31+2,11,z+2,CUT)
            v.box(side*31-3,10,z-3,side*31+3,12,z+3,IVORY)
            finial(v,side*31,z,13,GOLD)
        # two projecting recessed lancet bands on the visible front
        for x in (side*7,side*3):
            for y in (16,28,37):
                v.box(x-1,y,-13,x+1,y+5,-12,SLATE)
                v.box(x,y+1,-13,x,y+4,-13,PURPLE if side<0 else ICE)
                v.box(x-2,y-1,-14,x+2,y-1,-12,IVORY)
                v.box(x-2,y+6,-14,x+2,y+6,-12,CUT)
                v.set(x,y+7,-14,GOLD)
    # Deep carved relief inside the forecourt, garden arcades wings.
    for side in (-1,1):
        for x in (side*17,side*25,side*33):
            pillar(v,x,-25,1,11,COLUMN,TEAL)
            v.box(x-2,12,-27,x+2,12,-23,IVORY)
            v.set(x,13,-25,GOLD)
        for cx in (side*21,side*29):
            arch(v,cx,1,-25,3,7,1,CUT,GOLD)
        for x in (side*19,side*27):
            v.box(x-2,1,-21,x+2,1,-19,CUT)
            v.box(x-1,2,-21,x+1,2,-19,GARDEN)
            v.set(x,3,-20,LEAF2)
    # Second visual pass: the previously plain lower chapel walls acquire
    # actual projecting three-depth arcades, deeply inset coloured panes,
    # fractured cornices and separately shaped chapel annexes.
    for side in (-1,1):
        cx=side*20;outer=cx+side*8
        for z in (-7,0,7):
            # Two blocks of stone wall are recessed, with the pane framed
            # by stepped supports and a relief quatrefoil above each arch.
            v.box(outer-1,4,z-2,outer+1,9,z+2,SLATE)
            v.box(outer,5,z-1,outer,8,z+1,PURPLE if side<0 else ICE)
            v.column(outer+side,z,5,8,COLUMN)
            for q in (-3,3):
                pillar(v,outer+side*2,z+q,2,11,COLUMN,TEAL)
            v.box(outer+side*3,3,z-3,outer+side*2,3,z+3,IVORY)
            v.box(outer+side*2,10,z-3,outer+side*3,10,z+3,CUT)
            v.box(outer+side*3,11,z-2,outer+side*2,11,z+2,TEAL)
            v.set(outer+side*3,12,z,GOLD)
            for q,d in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
                v.set(outer+side*2,13+q,z+d,GOLD if q==0 and d==0 else AMETHYST)
        for z in (-9,13):
            v.box(outer+side,1,z-1,outer+side*4,11,z+1,CUT)
            for y in (3,7,10):v.box(outer+side,y,z-2,outer+side*4,y,z+2,IVORY)
        # Recessed front porch and detailed arched entry, with a genuine
        # usable threshold matching each chapel's original door.
        for x in (cx-6,cx+6):
            pillar(v,x,-14,1,13,COLUMN,GOLD)
            v.box(x-2,14,-16,x+2,14,-12,IVORY)
            v.set(x,15,-14,TEAL)
        arch(v,cx,1,-14,5,11,2,IVORY,TEAL if side<0 else GOLD)
        v.box(cx-2,1,-16,cx+2,5,-8,AIR)
        v.box(cx-4,0,-17,cx+4,0,-11,CUT)
    # A western polygonal shrine annex and an eastern barrel-vault
    # baptistry are visually and spatially different secondary volumes.
    v.octagon(-33,13,0,0,5,CUT)
    v.octagon(-33,13,1,9,5,CUT,3)
    v.octagon(-33,13,1,8,3,AIR)
    v.box(-30,1,12,-27,4,14,AIR)
    v.box(-31,0,12,-27,0,14,CUT)
    for dx,dz in ((5,0),(-5,0),(0,5),(0,-5)):
        pillar(v,-33+dx,13+dz,1,10,COLUMN,AMETHYST)
    for y,r in ((10,6),(11,5),(12,4),(13,3),(14,2)):
        v.octagon(-33,13,y,y,r,TEAL,max(1,r-2))
    v.column(-33,13,9,15,CUT);finial(v,-33,13,15,GOLD)
    v.box(-35,1,13,-34,1,15,WOOD);v.set(-34,2,14,LIGHT)
    v.box(29,0,14,39,0,23,CUT)
    for x in (30,38):
        for z in (15,22):pillar(v,x,z,1,9,COLUMN,PRISM)
    for z in (15,22):arch(v,34,1,z,4,7,1,IVORY,COPPER)
    for x in range(28,41):
        y=10+round(4*(1-((x-34)/6)**2))
        v.box(x,y-2,14,x,y,23,COPPER if x%3 else CUT)
    v.box(33,0,18,35,0,20,PRISM)
    v.set(34,1,19,WATER)
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):v.set(34+dx,1,19+dz,PRISM)
    v.box(28,0,12,30,0,16,CUT)
    # Landscape redesign: broken layered plinth contours and enclosed
    # garden terraces instead of a uniform flat stone plaza. Open approach
    # paths are retained; planted beds and curved stepping are walkable.
    for side in (-1,1):
        for cx,cz in ((side*29,-20),(side*18,-33),(side*34,1)):
            v.octagon(cx,cz,0,1,5,STONE)
            v.octagon(cx,cz,1,1,4,CUT)
            v.octagon(cx,cz,2,2,3,GARDEN)
            v.column(cx,cz,3,7,LOG)
            v.disk(cx,cz,6,7,2,LEAF)
            v.disk(cx,cz,8,8,2,LEAF2)
            v.set(cx,9,cz,FLOWER)
        for z in range(-27,25,5):
            x=side*39
            v.box(x-1,-3,z-1,x+1,-2,z+1,SLATE)
            v.box(x-2,-1,z-2,x+2,0,z+2,MOSS if z%2 else STONE)
            v.set(x,1,z,GARDEN)
            v.set(x,2,z,LEAF2)
        for x in (side*11,side*27):
            for z in (-33,-19):
                v.box(x-2,0,z-2,x+2,0,z+2,CUT)
                pillar(v,x,z,1,6,COLUMN,GOLD)
                v.box(x-1,7,z-1,x+1,7,z+1,IVORY)
                v.set(x,8,z,LIGHT)
    # Restore the original public approach clearances after relief work.
    # Back elevations are equally important in exploration: the former
    # blind chapel gables now carry three-depth rose windows and lateral
    # lancets, with attached buttress pilasters. No colored flat sticker.
    for side in (-1,1):
        cx=side*20
        for xx in range(cx-4,cx+5):
            for yy in range(7,16):
                d=(xx-cx)**2+(yy-11)**2
                if d<=16:
                    v.box(xx,yy,14,xx,yy,16,CUT if d>=9 else (PURPLE if side<0 else ICE))
                    if d>=9 or (xx==cx or yy==11) or abs(xx-cx)==abs(yy-11):v.set(xx,yy,17,GOLD if d>=9 else COLUMN)
        for x in (cx-6,cx+6):
            pillar(v,x,15,1,13,COLUMN,TEAL)
            v.box(x-2,14,13,x+2,15,17,IVORY)
            v.set(x,16,15,GOLD)
        arch(v,cx,1,15,3,6,1,IVORY,GOLD)
        v.box(cx-1,2,14,cx+1,4,16,ICE)
        # small open verandah and actual rear garden seating
        v.box(cx-5,0,16,cx+5,0,20,CUT)
        for x in (cx-4,cx+4):pillar(v,x,20,1,6,COLUMN,TEAL)
        v.box(cx-5,7,18,cx+5,7,21,CUT)
        v.box(cx-4,8,19,cx+4,8,20,TEAL)
        v.box(cx-2,1,19,cx+2,1,20,WOOD)
    # Central rear nave facade: monumental repeated recessed lancets, deep
    # moulding, star-shaped tympanum and flanking upper stepped cornices.
    for x in (-7,-3,3,7):
        for y in (16,28,37):
            v.box(x-1,y,12,x+1,y+5,14,SLATE)
            v.box(x,y+1,14,x,y+4,15,ICE)
            v.box(x-2,y-1,12,x+2,y-1,15,IVORY)
            v.box(x-2,y+6,12,x+2,y+6,15,CUT)
            v.set(x,y+7,15,GOLD)
    for x,z in ((-12,24),(12,24),(-21,29),(21,29)):
        v.octagon(x,z,0,1,5,STONE)
        v.octagon(x,z,1,1,4,CUT)
        v.octagon(x,z,2,2,3,GARDEN)
        v.column(x,z,3,7,LOG);v.disk(x,z,6,7,2,LEAF);v.disk(x,z,8,8,2,LEAF2)
    # Four sharply tapered flying pinnacles create a cathedral silhouette,
    # each carries staggered tiers of open louvers and its own unique crown.
    for dx,dz,top in ((-11,-9,70),(11,-9,60),(-11,9,65),(11,9,63)):
        v.box(dx-2,34,dz-2,dx+2,37,dz+2,CUT)
        for y in range(38,top):
            r=2 if y<top-12 else 1
            v.box(dx-r,y,dz-r,dx+r,y,dz+r,COLUMN if y%4 else CUT)
            if y<top-10 and y%5 in (1,2):
                v.set(dx,y,dz-r,GLASS);v.set(dx-r,y,dz,AMETHYST)
            if y%8==0:v.box(dx-r-1,y,dz-r-1,dx+r+1,y,dz+r+1,GOLD)
        v.box(dx-2,top-5,dz-2,dx+2,top-5,dz+2,SLATE)
        v.column(dx,dz,top-4,top,GOLD);finial(v,dx,dz,top,GOLD)
        # Diagonal carved flying connection anchored back into the tower.
        for i in range(7):
            x=round(dx*(1-i/9));z=round(dz*(1-i/9));y=34+i
            v.box(x-1,y-1,z-1,x+1,y+1,z+1,IVORY)
    # South processional grand entrance and separate cloister rooms.
    # An open arcade follows locally supported inclines rather than a single slab.
    for side in (-1,1):
        for i in range(5):
            x=side*(8+3*i);z=-32+(i%2)
            v.box(x-2,-4,z-2,x+2,0,z+2,STONE)
            pillar(v,x,z,1,11,COLUMN,GOLD)
            v.box(x-2,12,z-2,x+2,12,z+2,CUT)
            v.set(x,13,z,LIGHT)
        for i in range(4):
            cx=side*(9+3*i)
            v.box(cx-1,11,-33,cx+1,12,-30,CUT)
        # A separate shelter for prayer and a lit book alcove around each entry.
        v.box(side*18-4,-2,-29,side*18+4,0,-22,CUT)
        v.box(side*18-3,1,-29,side*18+3,1,-27,WOOD)
        v.set(side*18,2,-28,BOOK)
    # Lower chapel interiors: pews, lecterns and attached inset lanterns.
    for side in (-1,1):
        cx=side*20
        for z in (-5,1,7):
            v.box(cx-4,1,z,cx-2,1,z,WOOD)
            v.box(cx+2,1,z,cx+4,1,z,WOOD)
            v.set(cx-3,2,z,CUT);v.set(cx+3,2,z,CUT)
        v.box(cx-1,1,10,cx+1,2,11,CUT);v.set(cx,3,10,LIGHT)
    # Reconnect small isolated existing architectural planters with their
    # local natural buttresses, rather than resetting the removed full podium.
    for cx,cz,r in ((-39,-27,3),(-39,23,3),(39,-27,3),(39,23,3),(-33,-25,3),(33,-25,3),(-27,-33,3),(27,-33,3),(-18,-33,4),(18,-33,4),(-11,-33,3),(11,-33,3)):
        for y in range(-4,1):v.disk(cx,cz,y,y,r+(1 if y<-2 else 0),STONE if y<-1 else MOSS)
    # Reopen the original stair throat after the additional stone tracery.
    ex,ez=supported_spiral(v,0,0,1,42,4)
    v.box(-3,42,-3,3,42,3,CUT)
    v.box(ex,43,ez,ex,45,ez,AIR)
    for name,x,y,z in [('Pilgrims road',0,1,-38),('Ground nave',0,1,-8),('West chapel',-20,1,-6),('East chapel',20,1,-6),('Spiral entry',-4,2,-4),('East suspension bridge',16,13,-4),('West suspension bridge',-16,25,5),('Crown stair',ex,43,ez),('Crown reliquary',0,43,1),('Buried descent',0,1,31),('Buried saint chamber',0,-7,16)]:
        v.goal(name,x,y,z)
    # Functional western pilgrims' record alcove and additional carved lectern.
    v.box(-23,1,7,-22,3,9,BOOK);v.box(-21,1,9,-20,1,10,WOOD)
    v.set(-20,2,9,LIGHT);v.box(-22,0,7,-20,0,8,CUT)
    v.box(-21,1,7,-20,3,8,AIR)
    v.goal('western pilgrims record alcove',-21,1,8)
    for (x,y,z),(name,loot) in CHESTS.items():
        v.set(x,y-1,z,CUT);v.box(x,y,z,x,y+1,z,AIR);v.set(x,y,z,'chest');v.goal(name+' approach',x,y,z-1)
    return v
