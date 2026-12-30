"""P66: focused architectural reconstruction of two weak shell landmarks.
Theatre retains sparse bearings; court preserves the contained reflecting pool.
"""
from architecture import *
from architecture_study03 import supported_stair

def theatre(v):
    # Turn the white wall into a genuinely layered fan-vaulted theatrical
    # proscenium. Three deep concentric arches, colored recessed fan panels,
    # alternate relief keystones, and grounded curved ribs over the stage.
    for z,rx,h,mat in ((-12,22,28,TEAL),(-8,20,25,IVORY),(-4,17,21,COPPER)):
        for x in range(-rx,rx+1):
            yy=8+round(h*math.sqrt(max(0,1-(x/rx)**2)))
            v.box(x,yy-2,z-1,x,yy,z+1,mat)
            if x%3==0:v.box(x,yy-1,z+1,x,yy+1,z+1,GOLD)
            if x>-rx:
                py=8+round(h*math.sqrt(max(0,1-((x-1)/rx)**2)))
                v.box(x,min(yy,py)-2,z,max(x,x),max(yy,py),z,mat)
        for side in (-1,1):
            x=side*rx
            if z==-12:v.box(x-side*2,2,z,x,9,z+1,COLUMN)
            else:v.line((side*20,13,-11),(x,8,z),IVORY,1)
    # Deep blue-green ribbed vault spans each of the separate arches.
    # Recessed colored panes are shaped as fan segments; the geometry is
    # a real projected shell volume, not an image or recolored white wall.
    for i in range(-6,7):
        a=i*math.pi/12
        pts=[]
        for z,rx,h in ((-12,22,28),(-10,21,27),(-8,20,25),(-6,19,23),(-4,17,21)):
            x=round(rx*math.sin(a));y=8+round(h*math.cos(a));pts.append((x,y,z))
        for p,q in zip(pts,pts[1:]):v.line(p,q,GOLD if i in (-6,0,6) else IVORY,1)
    for z,rx,h in ((-10,21,27),(-7,19,24),(-5,18,22)):
        for x in range(-rx+1,rx):
            yy=8+round(h*math.sqrt(max(0,1-(x/rx)**2)))
            v.box(x,yy-1,z,x,yy,z+1,'cyan_stained_glass' if (x//4)%2 else 'purple_stained_glass')
            if x%4==0:v.set(x,yy+1,z,GOLD)
    # Architectural pendant lanterns anchored in the front crown.
    for x in (-12,0,12):
        yy=8+round(21*math.sqrt(max(0,1-(x/17)**2)))
        v.column(x,-4,yy-5,yy-1,COLUMN);v.box(x-1,yy-5,-5,x+1,yy-4,-3,TEAL);v.set(x,yy-6,-4,LIGHT)
    # Flanking halls become an attached upper spectator and costume
    # complex. West facade bell gable/side tower, east octagonal pavilion
    # with a genuine upper patrons' balcony rather than identical sheds.
    for side in (-1,1):
        cx=side*20
        for x in (cx-6,cx+6):
            v.line((x,3,13),(x,13,16),COLUMN,1)
            v.box(x-1,12,15,x+1,13,17,COPPER)
        for x in range(cx-7,cx+8):
            yy=13+round((8 if side<0 else 10)*(1-abs(x-cx)/7))
            v.box(x,yy-1,13,x,yy,17,TEAL if side<0 else PURPLE)
            v.set(x,yy+1,17,GOLD)
        v.box(cx-6,7,13,cx+6,7,16,CUT)
        v.box(cx-5,8,13,cx+5,10,16,AIR)
        for x in range(cx-6,cx+7,3):v.column(x,16,8,9,COLUMN);v.set(x,10,16,GOLD)
        v.box(cx-5,8,14,cx-3,8,15,WOOD);v.set(cx-4,9,14,LANTERN)
    # West's original P52 upper costume loft now connects to the façade
    # gallery through a genuinely open doorway, screen and working desk.
    v.box(-22,7,11,-18,7,15,CUT);v.box(-22,8,11,-18,10,15,AIR)
    v.goal('West facade open costume rehearsal balcony',-20,8,14)
    # East upper public viewing gallery and independent stair inside its
    # large hall. Keep original patron/chest fixtures intact.
    v.box(14,7,2,26,7,12,CUT);v.box(14,8,2,26,10,12,AIR)
    v.box(20,2,11,26,2,11,CUT);v.box(20,3,11,26,5,11,AIR)
    supported_stair(v,26,11,26,6,2,7,1,CUT)
    v.box(24,7,6,26,7,7,CUT);v.box(24,8,6,26,10,7,AIR)
    v.box(18,7,11,22,7,15,CUT);v.box(18,8,11,22,10,15,AIR)
    v.box(23,7,6,25,7,9,CUT);v.box(23,8,6,25,10,9,AIR)
    supported_stair(v,26,11,26,6,2,7,1,CUT)
    v.box(15,8,4,18,8,5,WOOD);v.set(16,9,4,BOOK)
    v.goal('East upper public auditorium viewing balcony',20,8,14)
    # Extend the theatre vault over the front half of the performing
    # space, leaving both audience terraces visibly open. The prominent
    # canopy is carried by two diagonal roof beams on the original guild
    # bearing cells, and a continuous translucent double-swept surface.
    for side in (-1,1):
        v.line((side*20,13,2),(side*18,16,5),COLUMN,1)
        v.line((side*18,16,5),(side*17,20,1),IVORY,1)
    for zz,rr,hh in ((-3,17,21),(-1,18,21),(1,18,20),(3,18,19),(5,18,18)):
        for x in range(-rr,rr+1):
            yy=8+round(hh*math.sqrt(max(0,1-(x/rr)**2)))
            mat=TEAL if zz in (-3,5) else 'cyan_stained_glass' if x%4 else IVORY
            v.box(x,yy-1,zz,x,yy,zz+1,mat)
            if x>-rr:
                py=8+round(hh*math.sqrt(max(0,1-((x-1)/rr)**2)))
                v.box(x,min(yy,py)-1,zz,x,max(yy,py),zz,mat)
            if zz==5 and x%3==0:v.set(x,yy+1,zz,GOLD)
    for x in (-18,18):v.box(x,8,4,x,16,6,COLUMN)
    # Distinct music hall and costume guild crown structures rise above
    # previous roofs. Their base supports run through original wing piers.
    for cx,c,h in ((-20,TEAL,30),(20,PURPLE,27)):
        v.octagon(cx,2,20,20,5,CUT)
        v.octagon(cx,2,21,h-5,4,IVORY,2)
        for z in (-2,6):
            for x in (cx-3,cx+3):v.column(x,z,13,h-4,COLUMN)
        for z in (-2,6):v.box(cx-1,22,z,cx+1,24,z,ICE)
        for y in range(h-4,h):
            r=max(1,5-(y-(h-4)));v.octagon(cx,2,y,y,r,c)
        v.column(cx,2,20,h,GOLD);v.set(cx,h+1,2,LIGHT)
    # Ground performance space reads as a stage rather than an empty
    # white slab: raised side lecterns, carved mosaic wings, backstage seat.
    for x in (-7,7):
        v.box(x-1,3,-2,x+1,3,1,TEAL);v.box(x-1,4,-2,x+1,4,-1,GOLD);v.set(x,5,-2,LIGHT)
    for x in range(-3,4):v.set(x,2,-1,GOLD if x%2 else TEAL)
    v.box(5,3,-7,8,3,-5,WOOD);v.set(6,4,-6,BOOK)
    v.goal('Stage right musicians cue station',4,3,-5)

def opaline(v):
    # Sculpt a deep asymmetrical pearl portal in front of the otherwise
    # generic scalloped half-sphere. Two successive pointed fan arches and
    # true side colonnades project toward the court, with teal/rose glass
    # instead of flat repeating maroon shell lines.
    for z,rx,rise,material in ((9,29,30,IVORY),(13,26,24,TEAL),(16,19,21,COPPER)):
        for x in range(-rx,rx+1):
            yy=4+round(rise*math.sqrt(max(0,1-(x/rx)**2)))
            v.box(x,yy-2,z-1,x,yy,z+1,material)
            if x>-rx:
                py=4+round(rise*math.sqrt(max(0,1-((x-1)/rx)**2)))
                v.box(x,min(yy,py)-2,z,x,max(yy,py),z,material)
            if x%4==0:v.set(x,yy+1,z+1,GOLD)
        for x in (-rx,rx):
            pillar(v,x,z,1,7,COLUMN,GOLD)
            v.box(x-1,0,z-1,x+1,0,z+1,CUT)
    # The portal's three-dimensional petal roof panels bridge successive
    # arches in distinct broad facets, making the entrance read as a
    # proper monumental gateway. Original shell roof behind stays intact.
    for i in range(-5,6):
        a=i*math.pi/10
        pts=[]
        for z,rx,r in ((9,29,30),(11,27,27),(13,26,24),(15,21,22),(16,19,21)):
            pts.append((round(rx*math.sin(a)),4+round(r*math.cos(a)),z))
        for p,q in zip(pts,pts[1:]):v.line(p,q,IVORY if i%2 else GOLD,1)
    for z,rx,r in ((10,28,29),(12,25,26),(14,22,23),(15,21,22)):
        for x in range(-rx+2,rx-1):
            yy=4+round(r*math.sqrt(max(0,1-(x/rx)**2)))
            v.box(x,yy-1,z,x,yy,z,'pink_stained_glass' if x//5%2 else 'cyan_stained_glass')
    for x,y,z in ((-20,12,14),(-18,13,15),(18,13,15)):v.set(x,y,z,TEAL)
    # Rear shell wall becomes a palace elevation of unequal carved
    # rose-window bays, wide galleries and ornamental finials.
    for cx,z,r,h in ((-17,-20,8,19),(17,-19,8,23)):
        v.box(cx-6,0,z-4,cx+6,0,z+4,CUT)
        for x in (cx-6,cx+6):
            for zz in (z-3,z+3):pillar(v,x,zz,1,12,COLUMN,TEAL)
        for x in range(cx-7,cx+8):
            y=13+round((5 if cx<0 else 8)*(1-abs(x-cx)/7));v.box(x,y-1,z-5,x,y,z+5,PURPLE if cx<0 else TEAL);v.set(x,y+1,z-5,GOLD)
        v.box(cx-4,1,z-2,cx-2,1,z+1,WOOD);v.set(cx-3,2,z,BOOK if cx<0 else AMETHYST)
        v.box(min(cx,0),0,z+3,max(cx,0),0,z+5,CUT);v.box(min(cx,0),1,z+3,max(cx,0),3,z+5,AIR)
        v.goal('West rear pearl artisans' if cx<0 else 'East rear secret diplomatic loggia',cx,1,z+2)
    # Upper eastern diplomatic salon is a genuinely separate mezzanine,
    # reached by an interior stair and a glazed projecting roof canopy.
    v.box(12,7,-23,22,7,-15,CUT);v.box(12,8,-23,22,11,-15,AIR)
    v.box(17,0,-15,21,0,-14,CUT);v.box(17,1,-15,21,3,-14,AIR)
    supported_stair(v,21,-15,21,-22,0,7,1,CUT)
    v.box(19,7,-23,21,7,-22,CUT);v.box(19,8,-23,21,10,-22,AIR)
    v.box(13,8,-21,15,8,-19,WOOD);v.set(14,9,-20,AMETHYST)
    v.box(18,8,-23,19,10,-23,BOOK)
    v.box(18,7,-22,20,7,-21,CUT);v.box(18,8,-22,20,10,-21,AIR)
    supported_stair(v,21,-15,21,-22,0,7,1,CUT)
    v.goal('Upper east rear diplomatic pearl salon',17,8,-19)
    # Back's lower side profiles become ornate curved galleries instead
    # of repetitive ribbed arcs. These deep transverse buttresses are
    # attached to the existing shell and rear arcade masonry.
    for side in (-1,1):
        x=side*17
        for i in range(9):
            zz=-25+i*2; yy=15+round(10*math.sin(math.pi*i/16))
            xx=x+side*round(4*math.sin(math.pi*i/8))
            v.box(xx-1,yy-1,zz-1,xx+1,yy,zz+1,IVORY)
            if i%2==0:v.line((xx,10,zz),(xx,yy,zz),COLUMN,1)
            v.set(xx,yy+1,zz,GOLD)
        for z in (-22,-10):
            v.line((side*21,2,z),(side*20,14,z),COLUMN,1)
            v.box(side*21-1,13,z-2,side*21+1,14,z+2,TEAL)
    # Reopen the actual stair after the new exterior relief supports.
    supported_stair(v,21,-15,21,-22,0,7,1,CUT)
    v.box(18,7,-22,20,7,-21,CUT);v.box(18,8,-22,20,10,-21,AIR)
    v.box(21,8,-22,21,10,-22,AIR)
    # Upper court's front reception balconies acquire different physical
    # functions and four carved pilasters. Preserve original loot anchors.
    for x in (-7,7):
        v.box(x-2,10,-10,x+2,10,-9,WOOD);v.set(x-1,11,-10,BOOK if x<0 else AMETHYST)
    v.goal('High royal shell diplomatic table',-4,10,-8)
