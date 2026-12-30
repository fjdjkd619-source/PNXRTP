"""P52: coastal craft, court, theatre and sanctuary architecture; preserve every water cell."""
from architecture import *
from architecture_study03 import supported_stair

def opaline(v):
    # Eastern archive obtains an independent reading loft under the existing
    # rounded shell roof, connected by steps and differentiated from the
    # western pearl salon's low open exhibition floor.
    v.box(17,5,4,25,5,12,CUT);v.box(17,6,4,25,8,12,AIR)
    supported_stair(v,24,12,24,7,0,5,1,CUT)
    v.box(23,5,7,24,5,7,CUT);v.box(23,6,7,24,8,7,AIR)
    v.box(18,6,5,20,6,7,WOOD);v.set(19,7,6,BOOK)
    v.box(24,6,10,25,8,11,BOOK)
    v.goal('east pearl archive upper reading loft',21,6,7)
    # The west salon uses pearl display cabinets, a raised setting table
    # and sculptural side-wall relief, no copied archive furniture.
    v.box(-25,1,6,-23,1,10,CUT)
    for z,mat in ((6,AMETHYST),(8,GOLD),(10,LIGHT)):v.set(-24,2,z,mat)
    v.box(-19,1,10,-17,1,12,WOOD);v.set(-18,2,10,GOLD)
    v.goal('west pearl artisan display counter',-22,1,9)
    # High ceremonial shell balcony has projecting fluted finials
    # tied to the existing shell rails, with seated reception chambers.
    for x in (-7,7):
        v.box(x-1,10,-10,x+1,10,-8,WOOD);v.set(x,11,-9,LIGHT)
        pillar(v,x,-13,10,14,COLUMN,IVORY)
        v.box(x-1,14,-14,x+1,14,-12,COPPER)

def pearlbreak(v):
    # Eastern circular harbour guild acquires an actual raised chart room
    # inside its already tall shell. The original ground guild and quay
    # route remain distinct, and no berth water cell is touched.
    v.octagon(29,31,9,9,6,CUT)
    v.octagon(29,31,10,16,6,AIR)
    supported_stair(v,25,36,25,27,0,9,1,IVORY)
    v.box(25,9,27,27,9,27,CUT);v.box(25,10,27,27,12,27,AIR)
    v.box(28,10,34,32,10,35,WOOD);v.set(30,11,35,BOOK)
    v.box(33,10,29,34,13,31,BOOK)
    for x in (24,34):
        v.box(x,10,33,x,10,34,CUT);v.box(x,11,33,x,14,34,ICE)
    v.goal('Harbour circular upper chart room',29,10,31)
    # Wharf joinery porch and vessel cabin acquire different functional
    # furniture: a timber-form cradle and captain's navigation desk.
    v.box(-34,1,5,-31,1,7,WOOD);v.box(-34,2,5,-33,3,7,LOG)
    v.box(-28,1,9,-26,1,11,WOOD);v.set(-27,2,10,COPPER)
    v.goal('wharf ship rib fitting station',-30,1,6)
    # On-board chart and stern instrument fixture stays in dry hull.
    v.box(3,7,12,4,7,14,WOOD);v.set(3,8,13,AMETHYST)

def theatre(v):
    # West prop guild's upper costume loft is independently usable and
    # entered by internal steps. Sparse foundation footprint is retained.
    v.box(-26,7,2,-14,7,12,CUT);v.box(-26,8,2,-14,10,12,AIR)
    supported_stair(v,-24,11,-24,6,2,7,1,CUT)
    v.box(-24,7,6,-23,7,6,CUT);v.box(-24,8,6,-23,10,6,AIR)
    v.box(-21,8,3,-17,8,5,WOOD)
    for x,mat in ((-20,PURPLE),(-18,TEAL)):v.box(x,9,3,x,10,3,mat)
    v.box(-25,8,3,-24,10,5,BOOK)
    v.goal('west upper theatrical costume gallery',-20,8,8)
    # East patron hall gets separate screening bays and score desks. An
    # open curved theatre roof remains visible from the stage and seats.
    v.box(23,3,3,25,3,5,WOOD);v.set(24,4,4,GOLD)
    v.box(23,3,10,25,3,12,WOOD);v.set(24,4,11,BOOK)
    v.goal('east patron music score workstation',22,3,11)
    # Rear rehearsal loft holds a static gilded score screen and raised
    # separate conductor's platform, never claims automatic performances.
    v.box(2,15,-11,4,15,-10,CUT);v.set(3,16,-11,BOOK)
    for x in (-3,3):v.column(x,-13,15,19,COLUMN)
    v.box(-3,19,-13,3,19,-13,COPPER)

def sable(v):
    # Third lantern archive floor is a separate dry celestial/navigation
    # station within the existing tower pressure wall; a genuine stair
    # connects it from the second floor. No tank/crypt waters are edited.
    v.octagon(32,-8,19,19,6,CUT)
    v.octagon(32,-8,20,25,6,AIR)
    supported_stair(v,34,-13,34,-6,12,19,1,IVORY)
    v.box(33,19,-6,35,19,-6,CUT);v.box(33,20,-6,35,22,-6,AIR)
    v.box(29,20,-12,32,20,-10,WOOD);v.set(30,21,-11,AMETHYST)
    v.box(28,20,-7,29,23,-6,BOOK)
    v.box(35,20,-11,36,20,-8,CUT);v.set(36,21,-9,LIGHT)
    v.goal('lantern navigation upper celestial chart room',32,20,-8)
    # Pearl apse receives static prayer alcoves, scalloped display steps
    # and carved pearl ornament against the existing inner pressure wall.
    for x,z in ((-36,-14),(-36,-3)):
        v.box(x-1,1,z-1,x+1,1,z+1,CUT);v.column(x,z,2,4,IVORY);v.set(x,5,z,AMETHYST)
    v.box(-33,1,-2,-31,1,0,WOOD);v.set(-32,2,-1,LIGHT)
    v.goal('pearl apse sheltered prayer bench',-31,1,1)
