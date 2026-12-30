"""P106: harvest processional promenade, industrial joinery hoist and marsh bell walk."""
from architecture import *
from architecture_study03 import supported_stair
from quality_pass82_obsidian_lapis_skylines import protected_routes,restore
CELADON='cyan_terracotta';RED='red_terracotta';PINE='spruce_planks';BARK='spruce_log';TRIM='stripped_birch_log';GLAZE='yellow_stained_glass'
def keep(v,mod):
    p=protected_routes(v)
    for pos in mod.CHESTS:p[pos]=v.at(*pos)
    return p

def celadon(v):
    import flagship_celadon_rice_shrine_village as m
    p=keep(v,m)
    # The upper granary acquires a projecting lookout pavilion, with an
    # ascending processional path toward the shrine terraces, roofs
    # curving independently and a rice-accounting counter.
    v.box(12,9,13,25,9,16,WOOD);v.box(12,10,13,25,13,16,AIR)
    for x in (12,18,24):
        pillar(v,x,16,10,15,LOG,IVORY)
        v.line((x,9,16),(x,5,14),LOG,1)
    for x in range(10,27):
        y=15+round(4*(1-((x-18)/8)**2));v.box(x,y-1,14,x,y,17,CELADON);v.set(x,y+1,17,RED)
    v.box(22,10,14,24,10,15,WOOD);v.set(23,11,15,BOOK)
    v.box(18,9,10,19,9,15,WOOD);v.box(18,10,10,19,12,15,AIR)
    v.goal('Harvest ledger covered terrace',18,10,15)
    # A horizontal public shrine gallery rather than another copied house.
    # Rest on the dry central upper path and existing gate timbers, no
    # paddy cell or water basin modification.
    for x in range(-7,8):
        y=12+round(2*(1-abs(x)/7));v.box(x,y,18,x,y+1,20,CELADON)
        if x%3==0:v.set(x,y+2,18,RED)
    for x in (-7,-4,4,7):pillar(v,x,20,9,12,RED,IVORY)
    for x in (-7,7):
        v.box(x-1,9,19,x+1,9,21,CUT);v.set(x,10,20,LANTERN)
    # Distinct lower teahouse roof ridge lantern and triplicate timber
    # carvings, inward-depth windows and deeper framed dining veranda.
    for x in range(-27,-9):
        y=18+round(3*(1-((x+18)/9)**2));v.box(x,y,-16,x,y,-13,CELADON)
        if x%4==0:v.box(x,17,-16,x,y,-13,RED)
    for x in (-26,-19,-12):
        v.box(x-2,7,-5,x+2,7,-3,LOG);v.box(x-1,8,-5,x+1,9,-3,WHITE)
    restore(v,p)

def pine(v):
    import flagship_pine_barrens_sawyer_guild as m
    p=keep(v,m)
    # Deliberately asymmetrical west sawmill hoisting frame and two-level
    # sheltered beam-seasoning veranda; existing sparse posts unchanged.
    for x in (-20,-15,-10):
        pillar(v,x,13,3,18,BARK,TRIM);v.line((x,15,13),(x,12,9),TRIM,1)
    v.box(-21,9,9,-9,9,14,PINE);v.box(-20,10,10,-10,13,13,AIR)
    for x in range(-21,-8):
        y=18+round(4*(1-((x+15)/7)**2));v.box(x,y-1,8,x,y,15,BARK);v.set(x,y+1,15,TRIM)
    v.box(-19,10,12,-16,10,13,LOG);v.set(-17,11,13,BOOK)
    # Real connection from existing hall to elevated covered hoist deck.
    supported_stair(v,-12,4,-12,11,2,9,1,PINE)
    v.box(-12,9,11,-12,9,13,PINE);v.box(-12,10,11,-12,12,13,AIR)
    v.box(-15,9,12,-12,9,13,PINE);v.box(-15,10,12,-12,12,13,AIR)
    v.goal('Raised west beam-seasoning hoist gallery',-15,10,12)
    # Sloped flybeam, static hook and opposing machinery shape on upper
    # ridge; do not pretend to add moving machines or block actors.
    for x in range(-20,-8):
        y=25+round(4*(1-((x+14)/6)**2));v.box(x,y-1,-1,x,y,1,TRIM)
        if x%4==0:v.column(x,0,20,y-1,BARK)
    v.column(-20,0,19,25,BARK);v.column(-20,0,17,20,COPPER)
    # Opposite end exposes deep inset colored joiner windows and a
    # low wood inventory gable instead of copied hoist wing.
    for z in (-6,0,6):
        v.box(21,8,z-1,23,11,z+1,BARK);v.box(23,9,z-1,23,10,z+1,GLAZE)
        v.box(22,7,z-2,24,7,z+2,TRIM);v.box(22,12,z-2,24,12,z+2,TRIM)
    restore(v,p)

def mistfen(v):
    import flagship_mistfen_stilt_hamlet as m
    p=keep(v,m)
    # An upper reed-market balcony opens into a sky bridge to a small
    # timber bell shelter, with baskets/ledgers and shelter for rain.
    # All supports attach above the existing water lining/boardwalk.
    for x in (-8,-4,4,8):
        pillar(v,x,3,5,16,LOG,IVORY)
        v.line((x,8,3),(x,5,0),LOG,1)
    v.box(-9,10,1,9,10,5,WOOD);v.box(-8,11,1,8,14,5,AIR)
    for x in range(-9,10):
        y=17+round(3*(1-((x)/9)**2));v.box(x,y-1,0,x,y,6,COPPER if x%3 else CUT)
    for x in (-8,8):
        v.box(x-1,11,4,x+1,11,5,WOOD);v.set(x,12,5,BOOK)
    v.box(-4,4,-9,-1,4,-7,WOOD);v.box(-4,5,-9,-3,7,-7,AIR)
    supported_stair(v,-3,-8,-3,-2,4,10,1,WOOD)
    v.box(-3,10,-2,-1,10,3,WOOD);v.box(-3,11,-2,-1,13,3,AIR)
    v.box(1,10,-1,3,10,3,WOOD);v.box(1,11,-1,3,13,3,AIR)
    v.box(-4,10,4,0,10,5,WOOD);v.box(-4,11,4,0,13,5,AIR)
    v.goal('Elevated reed market rain lookout',-1,11,4)
    # Boatwright workshop has a recognizable angled crane head and
    # a sheltered sail rack, attached at the raised dock only.
    for z in (5,10):pillar(v,-32,z,5,16,LOG,CUT)
    v.line((-32,16,5),(-26,19,5),LOG,1);v.line((-32,16,10),(-26,19,10),LOG,1)
    v.box(-27,19,5,-25,19,10,WOOD);v.column(-26,7,15,19,STONE)
    v.box(-32,14,5,-29,14,10,COPPER)
    restore(v,p)
    for x in (-5,5):v.column(x,6,13,17,LOG)
