"""Duskglass Star Compass Citadel: a large navigators' fortress around
a sculpted eight-point celestial compass, actual radial halls and secret vault."""
from architecture import *
from architecture_study03 import supported_stair
ROOT='fantasy_duskglass_star_compass_citadel'
CHESTS={
 (-26,1,-7):('Duskglass map merchant reserve',[(4,'paper',5),(13,'bread',4),(22,'enchanted_book',1)]),
 (26,1,-7):('The compass metalwright chest',[(4,'iron_ingot',4),(13,'gold_ingot',3),(22,'spyglass',1)]),
 (0,15,4):('The high star compass seal',[(4,'amethyst_shard',4),(13,'emerald',3),(22,'enchanted_book',1)]),
 (5,-7,-13):('The hidden meridian record',[(4,'book',3),(13,'echo_shard',2),(22,'enchanted_book',1)])
}
def duskglass_star_compass_citadel():
    v=Voxels(radius=65,low=-12,high=69)
    # Eight-point star platform and radial stone paths; occupied volumes
    # differ by function, contrasting octagonal stone and steep spires.
    for x in range(-44,45):
        for z in range(-44,45):
            a=math.atan2(z,x);limit=32+10*abs(math.cos(4*a))**7
            if math.hypot(x,z)<=limit:v.column(x,z,-2,0,DARK if (x+z)%4 else CUT)
    v.box(-6,0,38,6,0,51,CUT)
    for k in range(8):
        a=k*math.tau/8;cx=round(31*math.cos(a));cz=round(31*math.sin(a))
        r=7 if k%2 else 8;h=25+(k%3)*6
        v.octagon(cx,cz,0,0,r+1,CUT);v.octagon(cx,cz,1,h-8,r,SLATE,r-2)
        v.octagon(cx,cz,1,h-9,r-3,AIR)
        # actual inward-facing entrance corridor from the radial court.
        ix=round(5*math.cos(a));iz=round(5*math.sin(a))
        v.box(min(cx-ix,cx)-2,1,min(cz-iz,cz)-2,max(cx-ix,cx)+2,6,max(cz-iz,cz)+2,AIR)
        for j in range(8):
            b=j*math.tau/8;x=cx+round(r*math.cos(b));z=cz+round(r*math.sin(b))
            pillar(v,x,z,1,h-8,COLUMN,GOLD)
            if h>24:v.box(x-1,8,z-1,x+1,13,z+1,AMETHYST)
        for y in range(h-7,h+1):
            rr=max(1,round((r+1)*(1-(y-h+7)/7)**.7))
            v.octagon(cx,cz,y,y,rr,PURPLE if k%2 else BLUE,max(0,rr-2))
            if y%3==0:v.octagon(cx,cz,y,y,rr+1,IVORY,rr)
        v.column(cx,cz,1,h,COLUMN);finial(v,cx,cz,h+1,GOLD)
        for j in range(9,24):
            x=round(j*math.cos(a));z=round(j*math.sin(a));v.disk(x,z,0,0,2,CUT)
    # Grand central compass rotunda, actual inhabitable multi-level room.
    v.octagon(0,0,0,0,19,CUT)
    v.octagon(0,0,1,29,18,IVORY,16);v.octagon(0,0,1,28,15,AIR)
    v.box(-5,1,16,5,8,21,AIR)
    for k in range(12):
        a=k*math.tau/12;x=round(17*math.cos(a));z=round(17*math.sin(a))
        pillar(v,x,z,1,29,COLUMN,TEAL);v.box(x-1,8,z-1,x+1,18,z+1,ICE)
        v.box(x-2,7,z-2,x+2,7,z+2,GOLD)
    for y in range(30,44):
        r=max(1,round(19*(1-(y-30)/14)**.7))
        v.disk(0,0,y,y,r,BLUE,max(0,r-3))
        if y%3==0:v.disk(0,0,y,y,r+1,IVORY,r)
    v.column(0,0,1,45,COLUMN);finial(v,0,0,46,GOLD)
    # Actual luminous navigational compass sculpture: huge eight-point
    # horizontal open star, carved radial spokes anchored to tower ribs.
    for k in range(8):
        a=k*math.tau/8;x=round(27*math.cos(a));z=round(27*math.sin(a))
        v.line((0,43,0),(x,43,z),GOLD,1)
        v.line((x,43,z),(round(21*math.cos(a+.15)),43,round(21*math.sin(a+.15))),IVORY,1)
        v.line((x,43,z),(round(21*math.cos(a-.15)),43,round(21*math.sin(a-.15))),IVORY,1)
        v.set(x,44,z,LIGHT)
    v.disk(0,0,43,44,5,AMETHYST)
    # Two distinct ground-floor inhabited navigation/trading annexes.
    for side in (-1,1):
        cx=side*26
        v.box(cx-7,0,-13,cx+7,0,1,CUT)
        v.box(cx-7,1,-13,cx+7,11,1,DARK if side<0 else IVORY)
        v.box(cx-6,1,-12,cx+6,10,0,AIR)
        v.box(cx-3,1,0,cx+3,6,3,AIR)
        for x in (cx-5,cx+5):
            pillar(v,x,1,1,11,COLUMN,TEAL);v.box(x-1,5,1,x+1,8,1,AMETHYST)
        for y in range(12,21):
            r=max(1,8-(y-12));v.box(cx-r-1,y,-14,cx-r+1,y,2,SLATE);v.box(cx+r-1,y,-14,cx+r+1,y,2,COPPER)
        v.box(cx-2,21,-14,cx+2,21,2,GOLD)
        for z in (-10,-4):v.box(cx-5,1,z-1,cx-3,1,z+1,WOOD);v.set(cx-4,2,z,BOOK)
    # Accessible second floor astrological gallery.
    v.octagon(0,0,14,14,14,CUT)
    supported_stair(v,-11,11,-11,-6,0,14,3,IVORY)
    for x,z in ((-8,-7),(8,-7),(-8,7),(8,7)):
        v.box(x-2,15,z-1,x+2,15,z+1,WOOD);v.set(x,16,z,BOOK)
    # Contrasting carved grand portico and stained astral ray relief.
    for x in (-7,7):pillar(v,x,19,1,18,COLUMN,GOLD)
    arch(v,0,1,20,6,14,2,IVORY,GOLD);v.box(-4,1,17,4,8,23,AIR)
    v.box(-8,18,19,8,19,22,CUT)
    for x in range(-7,8,3):v.set(x,20,21,AMETHYST)
    # Concealed meridian chamber.
    v.box(-11,-9,-20,11,-1,-5,DARK);v.box(-10,-7,-19,10,-2,-6,AIR)
    supported_stair(v,7,3,7,-12,0,-8,3,CUT)
    for x in (-7,7):v.box(x-1,-7,-18,x+1,-4,-16,BOOK);v.box(x-1,-7,-11,x+1,-7,-9,WOOD)
    v.box(-5,1,15,5,7,51,AIR)
    v.goal('compass outer gate',0,1,49);v.goal('west map merchant',-26,1,-4);v.goal('east metalwright',26,1,-4);v.goal('star compass gallery',0,15,2);v.goal('hidden meridian archive',0,-7,-11)
    # Third inhabited stellar deck, with a genuine graded stair and distinct planetary furnishings.
    v.octagon(0,0,23,23,13,CUT);v.octagon(0,0,24,28,12,AIR)
    supported_stair(v,9,-7,9,5,14,23,3,IVORY)
    v.box(8,23,4,10,23,7,CUT);v.box(8,24,4,10,26,7,AIR)
    for x,z in ((-8,-7),(-8,7),(4,-8),(4,8)):
        v.box(x-1,24,z-1,x+1,24,z+1,WOOD);v.set(x,25,z,LIGHT)
        v.box(x+1,24,z-1,x+1,27,z+1,BOOK)
    # Furniture grouped by occupation, with an unobstructed central star chart.
    mosaic(v,0,0,23,5,CUT,TEAL)
    for x,z in ((-10,-3),(-10,3),(0,-10),(0,10)):
        v.box(x-1,24,z-1,x+1,26,z+1,BOOK);v.set(x,27,z,LIGHT)
    for x in (-5,5):
        v.box(x-1,24,-3,x+1,24,0,WOOD)
        v.box(x-1,24,1,x+1,24,1,WOOD)
        v.set(x,25,-2,AMETHYST)
    v.goal('upper celestial observation library',0,24,5)
    # Two distinct northern corner guild houses on the star's arms.
    for cx,cz,h,role in ((-21,-21,14,'western constellation chart workshop'),(21,-21,16,'eastern observatory instrument school')):
        v.box(cx-6,0,cz-5,cx+6,0,cz+5,CUT)
        v.box(cx-6,1,cz-5,cx+6,h,cz+5,SLATE if cx<0 else IVORY)
        v.box(cx-5,1,cz-4,cx+5,h-1,cz+4,AIR)
        v.box(cx-3,1,cz+4,cx+3,6,cz+7,AIR)
        for x in (cx-6,cx,cx+6):
            pillar(v,x,cz+5,1,h+1,COLUMN,GOLD)
            v.box(x-1,h+1,cz+4,x+1,h+2,cz+6,IVORY)
        for x in (cx-3,cx+3):
            v.box(x-1,5,cz+5,x+1,8,cz+5,ICE)
            v.box(x-2,4,cz+6,x+2,4,cz+7,COPPER)
            arch(v,x,5,cz+6,2,6,1,IVORY,TEAL)
        for x in range(cx-7,cx+8):
            yy=h+2+(7-abs(x-cx) if cx<0 else round(4*math.sqrt(max(0,1-((x-cx)/7)**2))))
            v.box(x,yy-2,cz-6,x,yy,cz+6,PURPLE if cx<0 else BLUE)
            v.box(x,yy-1,cz-6,x,yy,cz-6,CUT)
        v.box(cx-5,1,cz-3,cx-3,1,cz-1,WOOD);v.set(cx-4,2,cz-2,LANTERN)
        v.box(cx+3,1,cz-3,cx+4,4,cz-1,BOOK)
        v.box(cx-2,0,cz+5,cx+2,0,cz+10,CUT)
        v.box(cx-2,1,cz+5,cx+2,3,cz+10,AIR)
        v.goal(role,cx,1,cz+1)
    # Radial tower facade layers, contrasting narrow traceried bays and cornice caps.
    for k in range(8):
        a=k*math.tau/8;cx=round(31*math.cos(a));cz=round(31*math.sin(a))
        r=7 if k%2 else 8
        dx=round(math.cos(a)*(r+1));dz=round(math.sin(a)*(r+1))
        x=cx+dx;z=cz+dz
        for y in (5,11):
            v.box(x-2,y-1,z-2,x+2,y-1,z+2,COPPER)
            v.box(x-1,y,z-1,x+1,y+3,z+1,AMETHYST)
            for xx in (x-2,x+2):pillar(v,xx,z,y,y+4,COLUMN,IVORY)
            v.box(x-2,y+5,z-2,x+2,y+5,z+2,CUT)
    for x,y,z in CHESTS:v.set(x,y-1,z,CUT);v.set(x,y,z,'chest');v.box(x,y,z-1,x,y+2,z-1,AIR);v.goal('chest '+CHESTS[x,y,z][0],x,y,z-1)
    return v
