"""P68: inhabited crown city and celestial upper ring as real multi-level districts."""
from architecture import *
from architecture_study03 import supported_stair

def everbloom(v):
    from flagship_everbloom_city import branch_deck,thick_branch,BARK,HEART
    r0=v.radius; trunk=v.a[90-v.low:123-v.low,r0-11:r0+12,r0-11:r0+12].copy()
    # Transform the formerly largely empty canopy above the established
    # city into a second inhabited crown district with different public
    # buildings, real streets at y122, and branching structural supports.
    for side in (-1,1):
        cx=side*33
        thick_branch(v,[((side*8,106,0),(side*20,111,0),4),((side*20,111,0),(cx,116,0),4)],BARK)
        branch_deck(v,cx,0,122,13,TEAL if side<0 else GOLD)
        v.box(min(side*9,cx),120,-3,max(side*9,cx),122,3,HEART)
        v.box(min(side*9,cx),122,-2,max(side*9,cx),122,2,CUT)
        v.box(min(side*9,cx),123,-2,max(side*9,cx),126,2,AIR)
        # Carved ornate gallery with supporting timber arch ribs. Clear
        # only this exact public lane, not the existing organic canopy.
        for k in range(13,31,5):
            x=side*k
            for z in (-3,3):pillar(v,x,z,123,131,COLUMN,TEAL if side<0 else COPPER)
            arch(v,x,123,0,2,7,1,IVORY,GOLD)
            v.box(x-1,131,-3,x+1,132,3,TEAL if side<0 else COPPER)
        v.box(min(side*9,cx),123,-2,max(side*9,cx),125,2,AIR)
    # West crown council is a split-level Gothic arboreal archive, its
    # white stone and dark teal silhouette clearly visible between leaves.
    v.box(-43,122,-10,-24,122,10,CUT)
    v.box(-43,123,-10,-24,136,10,IVORY);v.box(-42,123,-9,-25,135,9,AIR)
    v.box(-26,123,-3,-23,127,3,AIR)
    for z in (-8,-1,7):
        for x in (-43,-24):
            pillar(v,x,z,123,137,COLUMN,TEAL)
            v.box(x,127,z-1,x,132,z+1,ICE)
            v.box(x-1,126,z-2,x+1,126,z+2,COPPER)
            v.box(x-1,133,z-2,x+1,133,z+2,CUT)
    for x in range(-44,-22):
        y=137+round(10*(1-abs(x+33.5)/11));v.box(x,y-2,-11,x,y,11,TEAL)
        v.set(x,y+1,-11,GOLD)
    v.box(-41,129,-8,-26,129,8,CUT);v.box(-41,130,-8,-26,134,8,AIR)
    supported_stair(v,-39,8,-39,0,122,129,3,CUT)
    v.box(-40,129,-1,-38,129,0,CUT);v.box(-40,130,-1,-38,132,0,AIR)
    v.box(-31,130,-7,-28,130,-5,WOOD);v.set(-30,131,-6,BOOK)
    v.box(-41,130,-7,-40,133,-4,BOOK)
    v.box(-40,123,-6,-37,123,-4,WOOD);v.set(-39,124,-5,AMETHYST)
    v.goal('West crown council civic archive room',-33,123,1)
    v.goal('West crown council upper charter gallery',-34,130,-3)
    # East crown living conservatory is an entirely different spatial
    # plan: open radial petals, glazed dome, climbing botanical gallery.
    v.octagon(33,0,122,122,12,CUT)
    for k in range(8):
        a=k*math.tau/8;x=33+round(11*math.cos(a));z=round(11*math.sin(a))
        pillar(v,x,z,123,136,COLUMN,COPPER)
        v.box(x-1,129,z-1,x+1,132,z+1,ICE)
    for yy in range(137,149):
        r=max(1,round(13*(1-(yy-137)/12)**.65));v.octagon(33,0,yy,yy,r,'cyan_stained_glass',max(0,r-2))
        if yy%3==0:v.octagon(33,0,yy,yy,r+1,TEAL,r)
    v.column(33,0,147,150,GOLD);finial(v,33,0,151,AMETHYST)
    # Existing crown foliage is carved only inside the actual building
    # volume and the entrance; intentional living planters stay supported.
    v.octagon(33,0,123,135,9,AIR)
    v.box(21,123,-3,25,127,3,AIR)
    for x,z in ((28,-5),(38,5),(38,-5)):
        v.box(x-2,123,z-2,x+2,123,z+2,GARDEN);v.set(x,124,z,LEAF2)
    v.box(30,129,-7,40,129,-1,CUT);v.box(30,130,-7,40,133,-1,AIR)
    supported_stair(v,39,7,39,0,122,129,1,IVORY)
    v.box(38,129,-1,40,129,0,CUT);v.box(38,130,-1,40,132,0,AIR)
    v.box(32,130,-5,35,130,-3,WOOD);v.set(33,131,-4,BOOK)
    v.goal('East crown glass botanical public court',33,123,4)
    v.goal('East crown upper botanical research gallery',36,130,-3)
    # Preserve the entire previously validated axial spiral and landing.
    v.a[90-v.low:123-v.low,r0-11:r0+12,r0-11:r0+12]=trunk
    # Preserve the exact crown passage from its spiral landing.
    v.box(-13,123,-2,-5,125,2,AIR)
    v.box(5,123,-2,13,125,2,AIR)
    # Reconnect five ornamental arch shoulders above the deliberately
    # cleared street, with structural pillars off its central lane.
    for x,z in ((-17,-2),(17,-2),(-22,2),(-17,2),(17,2)):
        v.column(x,z,127,131,COLUMN)
        v.box(x,131,z,x,131,z+(-1 if z>0 else 1),TEAL)
    v.disk(33,0,147,147,3,TEAL);v.column(33,0,147,151,GOLD)

def astral(v):
    from flagship_astral_sky_citadel import LIFT
    y=LIFT+94
    a=v.radius; towers={side:v.a[LIFT+61-v.low:y+2-v.low,a-8:a+9,a+side*39-8:a+side*39+9].copy() for side in (-1,1)}
    # The upper ring originally has ceremonial stations but largely open
    # disconnected-looking ends. Add two genuine urban neighborhoods
    # joined directly to the existing observatory deck at x=±39.
    for side in (-1,1):
        cx=side*53
        v.octagon(cx,0,y-3,y-1,10,SLATE);v.octagon(cx,0,y,y,11,CUT)
        for z in (-6,6):
            v.line((side*40,y-9,z),(side*50,y-3,z),IVORY,2)
            v.line((side*50,y-3,z),(side*58,y,z),TEAL,1)
        v.box(min(side*38,cx),y,-3,max(side*38,cx),y,3,CUT)
        v.box(min(side*38,cx),y+1,-3,max(side*38,cx),y+3,3,AIR)
        v.box(cx-8,y+1,-7,cx+8,y+9,7,IVORY if side<0 else DARK)
        v.box(cx-7,y+1,-6,cx+7,y+8,6,AIR)
        v.box(cx-side*7,y+1,-3,cx-side*9,y+4,3,AIR)
        for z in (-7,7):
            for x in (cx-7,cx,cx+7):pillar(v,x,z,y+1,y+10,COLUMN,TEAL if side<0 else GOLD)
            for x in (cx-4,cx+4):
                v.box(x-1,y+4,z,x+1,y+7,z,CYAN)
                v.box(x-2,y+3,z-1,x+2,y+3,z+1,COPPER)
                v.box(x-2,y+8,z-1,x+2,y+8,z+1,CUT)
        for x in range(cx-9,cx+10):
            yy=y+10+round((6 if side<0 else 8)*(1-abs(x-cx)/9))
            v.box(x,yy-2,-8,x,yy,8,TEAL if side<0 else PURPLE)
            v.set(x,yy+1,-8,GOLD)
        v.box(cx-5,y+1,-5,cx-3,y+1,-3,WOOD);v.set(cx-4,y+2,-4,BOOK if side<0 else AMETHYST)
        v.box(cx+5,y+1,3,cx+6,y+4,5,BOOK)
        v.goal('West high orbital astronomical library' if side<0 else 'East high orbital celestial council',cx,y+1,0)
        # Raised mezzanines are actually reachable, not hollow roofs.
        v.box(cx-6,y+5,-5,cx+6,y+5,5,CUT);v.box(cx-6,y+6,-5,cx+6,y+8,5,AIR)
        sx=cx+side*5
        supported_stair(v,sx,5,sx,0,y,y+5,1,CUT)
        v.box(sx-1,y+5,-1,sx+1,y+5,0,CUT);v.box(sx-1,y+6,-1,sx+1,y+8,0,AIR)
        v.box(cx-5,y+6,-4,cx-3,y+6,-2,WOOD);v.set(cx-4,y+7,-3,BOOK)
        v.goal('West orbital upper planetary chart loft' if side<0 else 'East orbital upper diplomatic observation room',cx,y+6,-1)
    # Stronger celestial underside: a genuinely three-dimensional sweep
    # of carved buttress fins and rail supports under the high district
    # instead of a thin disk and repeated identical towers.
    for side in (-1,1):
        for i in range(-12,13,6):
            v.line((side*48,y-9,i),(side*58,y-4,i),COLUMN,1)
            v.line((side*58,y-4,i),(side*60,y,i),GOLD,1)
    # Preserve exactly the established paired spiral shafts and upper
    # observatory landing. New entries start outside their old bounds.
    for side in (-1,1):
        v.a[LIFT+61-v.low:y+2-v.low,a-8:a+9,a+side*39-8:a+side*39+9]=towers[side]
        x=side*48;v.box(min(x,side*46),y,-3,max(x,side*46),y,3,CUT)
        v.box(min(x,side*46),y+1,-3,max(x,side*46),y+3,3,AIR)
    # Restore the original central upper crystal shafts, which are
    # deliberately off the landing coordinates.
    for x in (-39,39):v.column(x,0,y,y+8,AMETHYST)
