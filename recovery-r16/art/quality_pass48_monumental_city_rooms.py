"""P48: inhabited multi-level city neighborhoods and monumental profile detail."""
from architecture import *
from architecture_study03 import supported_stair

def everbloom(v):
    # Eastern high guild has a crescent-shaped upper glass gallery hung
    # beneath its existing steep roof.  A real stair connects the workshop
    # and display gallery; the lower guild's road and entry stay intact.
    v.box(72,68,23,80,68,30,CUT);v.box(72,69,23,80,71,30,AIR)
    supported_stair(v,79,24,79,29,63,68,1,IVORY)
    v.box(78,68,29,80,68,30,CUT);v.box(78,69,29,80,71,30,AIR)
    for x in (72,75,78):
        v.box(x,69,30,x+1,70,30,CYAN);v.box(x,71,30,x+1,71,31,COPPER)
    v.box(73,69,24,75,69,25,WOOD);v.set(74,70,24,LIGHT)
    v.box(72,69,27,73,71,29,BOOK)
    v.goal('eastern high guild upper glass gallery',75,69,28)
    # Asymmetric oriel beneath the existing north exchange gable, visibly
    # carried by braces from the lower wall and stepped into the tall roof.
    for z in (-35,-27):
        v.box(65,55,z-1,67,56,z+1,IVORY)
        v.line((65,54,z),(67,59,z),COPPER,1)
    v.box(65,58,-35,68,58,-27,CUT)
    for z in (-34,-30,-28):
        pillar(v,68,z,59,63,COLUMN,TEAL);v.box(68,60,z-1,68,62,z+1,CYAN)
    v.box(65,64,-36,68,64,-26,TEAL);v.box(66,65,-35,67,65,-27,COPPER)
    # Western timber house receives a tiny loft with reachable enclosed
    # sleeping space under the existing high asymmetric roof.
    v.box(-62,35,-33,-55,35,-26,WOOD);v.box(-62,36,-33,-55,38,-26,AIR)
    supported_stair(v,-59,-33,-59,-29,31,35,1,CUT)
    v.box(-59,35,-29,-58,35,-28,CUT);v.box(-59,36,-29,-58,38,-28,AIR)
    v.box(-58,36,-33,-56,36,-31,WOOD);v.box(-56,37,-33,-56,37,-31,IVORY)
    v.goal('western timber house upper sleeping gallery',-58,36,-29)

def astral(v):
    from flagship_astral_sky_citadel import LIFT
    y=LIFT+60
    # Lower west scriptorium gains an independent upper map repository,
    # connected by a real stair near one wall.  The eastern market remains
    # airy and differs in its silhouette and functional plan.
    v.box(-84,y+5,-17,-66,y+5,-9,CUT);v.box(-84,y+6,-17,-66,y+8,-9,AIR)
    supported_stair(v,-82,-17,-82,-12,y,y+5,1,IVORY)
    v.box(-83,y+5,-12,-81,y+5,-11,CUT);v.box(-83,y+6,-12,-81,y+8,-11,AIR)
    v.box(-80,y+6,-16,-77,y+6,-15,WOOD);v.set(-79,y+7,-16,BOOK)
    for x in (-73,-69):v.box(x,y+6,-16,x,y+8,-15,BOOK)
    v.goal('West lower sky upper map repository',-78,y+6,-12)
    # East market supports a sculptural asymmetric celestial awning. Sat
    # on the old column-crown roof, gold ribs curl around the entrance.
    for x in (67,83):
        v.column(x,-7,y+1,y+10,COLUMN)
        for rise in range(5):v.box(x+(rise if x<75 else -rise),y+10+rise,-7,x+(rise if x<75 else -rise),y+10+rise,-6,GOLD)
    v.box(71,y+14,-7,79,y+14,-6,TEAL)
    for x in (70,75,80):v.box(x-1,y+10,-8,x+1,y+11,-7,CUT)
    # High south instrument court has separated sighting controls and
    # a real observation bench; do not touch existing trial/vault actors.
    v.box(-5,LIFT+95,47,-3,LIFT+95,48,WOOD);v.set(-4,LIFT+96,48,BOOK)
    v.box(3,LIFT+95,47,5,LIFT+95,48,CUT);v.set(4,LIFT+96,48,AMETHYST)
    v.goal('High south astrolabe sighting controls',3,LIFT+95,45)

def phoenix(v):
    # West barracks wing obtains a second usable level and defensive
    # observation alcove rather than being an empty tower shell.
    v.box(-47,7,17,-40,7,25,CUT);v.box(-47,8,17,-40,13,25,AIR)
    supported_stair(v,-46,17,-46,24,0,7,1,CUT)
    v.box(-46,7,24,-44,7,25,CUT);v.box(-46,8,24,-44,10,25,AIR)
    v.box(-42,8,18,-40,8,20,WOOD);v.box(-40,9,18,-40,12,20,BOOK)
    v.box(-43,8,23,-41,8,25,WOOD);v.set(-42,9,24,LIGHT)
    v.goal('West ember barracks upper watch room',-43,8,21)
    # Eastern sacred chapel's distinct apse and sculptural flame relief
    # anchored to the chapel's actual outer wall. No artificial particles.
    for z in (21,25):
        pillar(v,50,z,1,13,COLUMN,GOLD)
        v.box(49,4,z-1,51,5,z+1,COPPER)
    for z in range(20,27):
        y=14+round(4*(1-abs(z-23)/3));v.box(49,y-2,z,50,y,z,'red_terracotta')
        v.set(50,y+1,z,GOLD)
    for x,z in ((42,21),(46,21)):
        v.box(x-1,1,z-1,x+1,1,z,WOOD);v.set(x,2,z,LIGHT)
    v.goal('East chapel flame memorial alcove',44,1,21)
    # Council side stations distinguish west ember armory from east sunrise
    # manuscript gallery, preserving central upper-floor travel.
    v.box(-36,10,-4,-33,10,-2,SLATE);v.set(-35,11,-3,COPPER)
    v.box(33,10,-4,36,10,-2,WOOD);v.set(35,11,-3,BOOK)

def ivory(v):
    # Northeastern harbor watch lodge becomes two levels, accessible from
    # its actual interior. The lower survey station and upper map gallery
    # use dry land only; no canal/water cell is modified.
    v.box(15,6,-36,21,6,-32,CUT);v.box(15,7,-36,21,10,-32,AIR)
    supported_stair(v,14,-32,20,-32,0,6,1,CUT)
    v.box(20,6,-33,21,6,-32,CUT);v.box(20,7,-33,21,9,-32,AIR)
    v.box(16,7,-36,18,7,-35,WOOD);v.set(17,8,-35,LIGHT)
    v.box(16,7,-34,17,9,-34,BOOK)
    v.goal('Northeast canal watch lodge upper map room',19,7,-35)
    # Southwest merchant loggia acquires a covered crescent-shaped roof
    # carried by independently carved pier rows around its open court.
    for x,z in ((-24,31),(-21,31),(-18,31),(-15,33)):
        v.column(x,z,8,12,COLUMN)
        v.box(x-1,12,z-1,x+1,12,z+1,CUT)
    for x in range(-25,-13):
        z=32+round(2*(1-abs(x+19)/6));v.box(x,13,z-2,x,13,z+1,TEAL)
        v.box(x,14,z-1,x,14,z,IVORY)
    v.box(-23,8,32,-21,8,33,WOOD);v.set(-22,9,33,LIGHT)
    v.goal('Southwest upper crescent trading stall',-20,8,32)
