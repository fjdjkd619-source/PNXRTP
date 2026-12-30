"""P73: inhabited tidal exchange and open-water seal courts."""
from architecture import *
from architecture_study03 import supported_stair

def abyssal(v):
    # New elevated tidal-guild district above the existing bounded
    # reservoir: two striking buildings linked by a real public causeway.
    # All alterations are above water or within existing dry structures.
    v.box(-25,14,-24,-1,14,-20,CUT)
    v.box(-25,15,-23,-1,17,-21,AIR)
    for x in range(-23,-2,5):
        for z in (-24,-20):
            v.box(x-1,13,z-1,x+1,14,z+1,IVORY)
            pillar(v,x,z,15,20,COLUMN,COPPER)
        for z in (-24,-20):
            v.line((x,13,z),(max(-28,x-3),9,z),SLATE,1)
    v.box(-25,21,-25,-2,21,-19,TEAL)
    # West guild hall, genuinely raised on the rim, inhabited two-storey
    # interior, carved projecting apses and a distinctive vaulted crown.
    v.box(-31,8,-28,-19,14,-17,CUT)
    v.box(-31,15,-28,-19,26,-17,IVORY)
    v.box(-29,15,-26,-21,25,-19,AIR)
    v.box(-20,15,-24,-19,19,-20,AIR)
    for z in (-26,-19):
        for x in (-30,-24,-20):pillar(v,x,z,15,27,COLUMN,COPPER)
    for z in (-25,-20):
        v.box(-31,18,z-1,-31,22,z+1,CYAN)
        v.box(-32,17,z-2,-30,17,z+2,PRISM)
        v.box(-32,23,z-2,-30,23,z+2,IVORY)
        v.line((-32,14,z),(-32,24,z),COLUMN,1)
    for x in range(-31,-18):
        yy=27+round(6*(1-((x+25)/6)**2))
        v.box(x,yy-2,-29,x,yy,-16,TEAL)
        if x%3==0:v.box(x,yy,-29,x,yy+1,-16,COPPER)
    v.box(-30,21,-26,-21,21,-19,CUT)
    v.box(-29,22,-26,-21,25,-19,AIR)
    supported_stair(v,-28,-19,-28,-26,14,21,1,CUT)
    v.box(-29,21,-26,-27,21,-25,CUT);v.box(-29,22,-26,-27,24,-25,AIR)
    v.box(-26,15,-26,-23,15,-25,WOOD);v.set(-24,16,-25,AMETHYST)
    v.box(-29,15,-23,-29,18,-21,BOOK)
    v.box(-25,22,-25,-22,22,-24,WOOD);v.set(-23,23,-25,BOOK)
    supported_stair(v,-28,-19,-28,-26,14,21,1,CUT)
    v.box(-27,21,-26,-25,21,-26,CUT);v.box(-27,22,-26,-25,24,-26,AIR)
    v.goal('West raised lantern merchants guild',-24,15,-22)
    v.goal('West tide map archive upper gallery',-24,22,-22)
    # East breakwater tower becomes a tall ornate chart beacon without
    # touching the previously authored dry observation landing.
    for x,z in ((22,-27),(27,-22)):
        v.box(x-2,8,z-2,x+2,10,z+2,IVORY)
        v.octagon(x,z,11,22,3,COLUMN,1)
        v.octagon(x,z,22,22,4,PRISM)
        for y in range(23,29):
            r=max(1,4-(y-23)//2)
            v.octagon(x,z,y,y,r,TEAL,max(0,r-1))
        v.set(x,29,z,GOLD)
        v.column(x,z,10,29,COLUMN)
        v.octagon(x,z,25,25,4,PRISM)
        v.octagon(x,z,27,27,3,PRISM)
    v.line((22,20,-27),(27,20,-22),IVORY,1)
    v.box(21,8,-28,28,8,-22,CUT)
    for x,z in ((22,-27),(27,-22)):
        v.line((x,7,z),(x,10,z),COLUMN,1)

    # Deep facade on the rear and north-facing wall: staggered pilasters,
    # recessed glass bays, carved gable and cantilevered mouldings.
    for z in (-28,-17):
        dz=-1 if z==-28 else 1
        for x in (-30,-24,-20):
            v.box(x-1,15,z+dz,x+1,26,z+dz,COLUMN)
            v.box(x-2,14,z+dz*2,x+2,15,z+dz,PRISM)
            v.box(x-2,26,z+dz*2,x+2,27,z+dz,COPPER)
        for x in (-27,-22):
            for y in (17,23):
                v.box(x-1,y,z,x+1,y+2,z,CYAN)
                v.box(x-2,y-1,z+dz,x+2,y-1,z+dz,IVORY)
                v.box(x-2,y+3,z+dz,x+2,y+3,z+dz,COPPER)
        for x in range(-31,-18):
            yy=28+round(5*(1-((x+25)/6)**2))
            v.box(x,yy-2,z+dz,x,yy,z+dz,PRISM)
    for z in (-26,-22,-19):
        for y in (17,23):
            v.box(-31,y,z,-31,y+2,z,CYAN)
            v.box(-32,y-1,z-1,-31,y-1,z+1,COPPER)
    # Returned buttresses articulate the previously blank raised base.
    for x in (-30,-25,-20):
        v.line((x,8,-27),(x,14,-30),SLATE,1)
        v.box(x-1,13,-30,x+1,14,-28,IVORY)

def leviathan(v):
    # Open-water seal chapels are architecturally distinct, not sealed
    # air pockets. Two-level radial arches with sculpted shell-like
    # canopies shelter separate submerged inscriptions and seal displays.
    # No explicit AIR/WATER writes and no light added in guardian cells.
    from flagship_leviathan_cage import swim_audit, SPAWNERS
    _,old_lanes=swim_audit(v)
    protected={p:v.at(*p) for x,y,z in SPAWNERS for p in ((x+dx,y+dy,z+dz) for dx in range(-1,2) for dy in range(-1,2) for dz in range(-1,2))}
    # At the south reliquary, flanking sculptural fins enclose twin
    # processional galleries around the original central swim path.
    for side in (-1,1):
        cx=side*16
        v.box(cx-3,12,43,cx+3,12,55,PRISM)
        for z in (44,49,54):
            for x in (cx-2,cx+2):pillar(v,x,z,13,22,COLUMN,TEAL)
            for x in range(cx-3,cx+4):
                yy=22+round(5*(1-abs(x-cx)/3))
                v.box(x,yy-1,z,x,yy,z,IVORY)
        for x in range(cx-4,cx+5):
            yy=25+round(4*(1-abs(x-cx)/4))
            v.box(x,yy-1,43,x,yy,55,PRISM)
            if x%3==0:v.box(x,yy+1,43,x,yy+1,55,TEAL)
        v.box(cx-2,13,51,cx+2,14,54,CUT)
        v.box(cx-1,15,52,cx+1,16,53,AMETHYST if side<0 else GOLD)
        v.goal('Western submerged pearl inscription court' if side<0 else 'Eastern tide seal display court',cx,17,47)
    # The compass doorway is monumental instead of a thin arch:
    # linked tiered front and rear arcades visibly form a carved portico,
    # open to water on all sides.
    for z in (-73,-69,-65):
        for side in (-1,1):
            x=side*10
            v.box(x-2,10,z-1,x+2,14,z+1,PRISM)
            pillar(v,x,z,15,26,COLUMN,TEAL)
            v.box(x-2,27,z-2,x+2,27,z+2,IVORY)
        for x in range(-10,11):
            yy=26+round(7*(1-abs(x)/10))
            v.box(x,yy-2,z,x,yy,z,PRISM)
            v.set(x,yy+1,z,IVORY)
    for x in (-10,10):v.line((x,27,-73),(x,27,-65),IVORY,1)
    # A true raised reading balcony, open-water route, axial spine
    # remains accessible; its supports connect to central foundation.
    for side in (-1,1):
        x=side*15
        v.box(x-2,19,-9,x+2,19,9,CUT)
        for z in (-8,0,8):
            v.line((x,9,z),(x,19,z),COLUMN,1)
            v.column(x,z,20,24,TEAL)
            v.box(x-1,25,z-1,x+1,25,z+1,IVORY)
        v.box(x-1,20,7,x+1,21,8,PRISM)
        v.set(x,22,8,AMETHYST)
    # Restore exactly all old wet-route cells; never occupy a previously
    # proven head/feet position even when adding a larger gallery.
    for x,y,z in old_lanes:
        v.a[y-v.low,z+v.radius,x+v.radius]=0
    for (x,y,z),mat in protected.items():
        v.a[y-v.low,z+v.radius,x+v.radius]=mat
