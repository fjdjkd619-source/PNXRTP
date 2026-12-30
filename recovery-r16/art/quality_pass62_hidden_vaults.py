"""P62: hidden vaults with readable ruined facades, distinct functional chambers."""
from architecture import *
from architecture_study03 import supported_stair

def kintsugi(v):
    # The original east colonnade is augmented with an accessible upper
    # public audit balcony, with a deeper polychrome roof and broad stair.
    v.box(12,7,3,27,7,12,CUT);v.box(12,8,3,27,11,12,AIR)
    supported_stair(v,14,12,14,4,0,7,1,CUT)
    v.box(14,7,4,16,7,5,CUT);v.box(14,8,4,16,10,5,AIR)
    v.box(20,8,8,24,8,10,WOOD);v.set(22,9,9,BOOK)
    v.goal('Upper civic audit balcony',20,8,5)
    v.box(13,0,13,15,0,14,CUT);v.box(13,1,13,15,3,14,AIR)
    supported_stair(v,14,12,14,4,0,7,3,CUT)
    v.box(15,7,3,18,7,5,CUT);v.box(15,8,3,18,10,5,AIR)
    for x in range(10,29):
        y=15+round(8*(1-abs(x-19)/9));v.box(x,y-1,12,x,y,15,TEAL);v.set(x,y+1,15,GOLD)
    for x in (11,27):v.line((x,8,13),(x,16,15),COLUMN,1)
    # Actual underground reserve registers: carved central side archive
    # recessed into the existing structural inner wall rather than wider excavation.
    v.box(-22,-16,-15,-13,-16,-7,CUT)
    v.box(-22,-15,-15,-13,-10,-7,AIR)
    v.box(-22,-15,-15,-22,-11,-7,BOOK)
    v.box(-20,-15,-13,-17,-15,-11,WOOD);v.set(-19,-14,-12,GOLD)
    v.box(-13,-15,-12,-11,-12,-10,AIR);v.goal('Reserve ledgers secondary counter',-16,-15,-10)

def blackamber(v):
    # Back of the cliff is no longer an unbroken dark hill: cut a
    # connected upper rear necropolis gallery with a deeply recessed portal.
    v.box(-8,14,-33,8,14,-24,CUT);v.box(-7,15,-32,7,21,-24,AIR)
    v.box(-8,15,-34,8,22,-34,SLATE)
    for x in (-7,0,7):pillar(v,x,-33,15,22,COLUMN,COPPER)
    for x in range(-8,9):
        y=22+round(6*(1-abs(x)/8));v.box(x,y-1,-35,x,y,-33,COPPER);v.set(x,y+1,-35,IVORY)
    v.box(-5,15,-31,-2,15,-29,WOOD);v.set(-3,16,-30,BOOK)
    v.box(3,15,-32,6,18,-31,BOOK);v.box(-3,14,-27,3,14,-24,CUT);v.box(-3,15,-27,3,18,-24,AIR)
    v.goal('Rear carved ancestor gallery',0,15,-29)
    # West and east front tomb ports gain differentiated carved arch
    # profiles, the western one angular and eastern a deep pointed ridge.
    for side in (-1,1):
        cx=side*26
        for x in range(cx-8,cx+9):
            yy=18+round((5 if side<0 else 8)*(1-abs(x-cx)/8));v.box(x,yy-1,13,x,yy,15,COPPER);v.set(x,yy+1,15,AMETHYST if x%4==0 else GOLD)
        for x in (cx-6,cx+6):v.line((x,5,14),(x,18,16),IVORY,1)
    v.box(21,11,-6,23,11,-4,WOOD);v.set(22,12,-5,AMETHYST)
    v.goal('East upper funerary design study bench',24,11,-5)

def wyrmjaw(v):
    # Under the vertebrae, a secondary fossil vaulted side gallery
    # makes the rear architecture coherent with the skull's ribs.
    for x in (-8,8):
        for z in (16,20,24):
            v.line((x,2,z),(x*2,8,z),IVORY,1)
            v.line((x*2,8,z),(x,12,z),CUT,1)
    v.box(-8,1,16,-13,1,24,CUT);v.box(-12,2,17,-8,5,23,AIR)
    v.box(-12,2,18,-10,2,20,WOOD);v.set(-11,3,19,BOOK)
    v.box(-9,2,19,-7,4,21,AIR);v.set(-7,4,21,BOOK);v.goal('Fossil rear side memorial reading vault',-10,2,22)
    # A true crypt study alcove in the second maze's far wall, reached
    # through a narrow offset doorway. The lower pools and spawners remain untouched.
    v.box(-18,-12,19,-13,-12,23,CUT);v.box(-18,-11,19,-13,-8,23,AIR)
    v.box(-18,-11,19,-18,-9,21,BOOK);v.box(-16,-11,22,-14,-11,22,WOOD);v.set(-15,-10,22,WHITE)
    v.box(-13,-11,19,-11,-9,21,AIR);v.goal('Western second-level bone registry',-15,-11,20)

def gaol(v):
    # Ruined guardhouse gate achieves a tall surviving broken gable and
    # diagonal stone ribs rather than symmetrical round keep silhouette.
    for cx,h in ((-9,17),(9,14)):
        for x in range(cx-4,cx+5):
            yy=h-abs(x-cx);v.box(x,yy-2,-28,x,yy,-25,SLATE)
            if x%3!=0:v.box(x,yy+1,-28,x,yy+1,-27,MOSS)
        for x in (cx-4,cx+4):v.line((x,5,-27),(x,12,-28),STONE,1)
    # West prison wing contains a genuinely playable elevated ruined
    # inspection catwalk. Preserve the open roof breach, barred cell doors.
    v.box(-22,5,-6,-18,5,10,CUT);v.box(-22,6,-6,-18,8,10,AIR)
    supported_stair(v,-20,11,-20,5,0,5,1,CUT)
    v.box(-20,5,5,-18,5,6,CUT);v.box(-20,6,5,-18,8,6,AIR)
    for z in (-5,0,5):v.set(-18,6,z,'iron_bars')
    v.box(-21,6,-5,-21,6,-4,WOOD);v.set(-21,7,-5,BOOK)
    v.box(-15,0,10,-20,0,12,CUT);v.box(-15,1,10,-20,3,12,AIR)
    supported_stair(v,-20,11,-20,5,0,5,1,CUT)
    v.goal('Ruined west prison upper inspection catwalk',-20,6,-2)
    # Eastern surviving watch hall gains an actual different officers'
    # record alcove and projecting battered roof dormer.
    v.box(17,9,6,19,9,8,WOOD);v.set(18,10,7,BOOK)
    v.goal('East watch hall abandoned incident ledger',17,9,4)
    for z in range(-4,5):
        yy=15+round(5*(1-abs(z)/4));v.box(24,yy-2,z,27,yy,z,SLATE);v.set(27,yy+1,z,MOSS)
    for z in (-4,4):v.line((24,11,z),(27,17,z),STONE,1)
