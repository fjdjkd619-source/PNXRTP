"""Second independent undercroft design derived from the exact authored Boreal Crown.
Adds a lower frost reliquary, spiral-redirection corridor, accessible altar,
royal memorial and arena. Keeps upper exterior unchanged. Not accepted art.
"""
from architecture import *
from architecture_study03 import supported_stair
from flagship_boreal_crown import boreal_crown,CHESTS as OLD_CHESTS,SPAWNER,TRIAL as OLD_TRIAL,VAULT as OLD_VAULT,DEEP,FROST,SILVER,facet,ROOT
CHESTS=dict(OLD_CHESTS)
CHESTS[(18,-26,-16)]=CHESTS.pop((26,-12,-25))
TRIAL=(12,-26,8)
VAULT=(22,-26,4)
def boreal_deluxe():
    upper=boreal_crown()
    v=Voxels(radius=upper.radius,low=-31,high=upper.high)
    v.names=list(upper.names);v.ids=dict(upper.ids);v.a[upper.low-v.low:]=upper.a
    v.goals=list(upper.goals)
    # Clear relocated actor positions rather than leaving accidental copies.
    for p in ((26,-12,-25),OLD_TRIAL,OLD_VAULT):v.set(*p,AIR)
    # Deep octagonal reliquary beneath the original labyrinth. A two-layer
    # subfloor and continuous load-bearing outer wall supports all authored
    # chambers without filling intentional cavities.
    v.octagon(0,-5,-29,-27,33,DARK)
    v.octagon(0,-5,-26,-16,33,SLATE,30);v.octagon(0,-5,-26,-16,30,AIR)
    # Stone ribs, dramatic dark/ice alternating flooring and a royal seal.
    mosaic(v,0,-5,-27,27,DARK,DEEP)
    for (x,z) in ((-24,-5),(24,-5),(0,-29),(0,19),(-17,-22),(17,-22),(-17,12),(17,12)):
        pillar(v,x,z,-26,-16,COLUMN,DEEP)
        v.box(x-2,-26,z-2,x+2,-25,z+2,CUT)
        v.set(x,-17,z,LIGHT)
    # West chamber: ornate archive/royal memorial with four vaulted niches.
    for z in (-17,-10,-3,4):
        v.box(-27,-26,z-2,-22,-20,z+2,DARK)
        v.box(-26,-26,z-1,-23,-22,z+1,BOOK)
        v.box(-22,-26,z-1,-22,-22,z+1,ICE)
        v.set(-22,-21,z,LIGHT)
    v.box(-18,-27,-12,-14,-27,6,IVORY)
    for z in (-17,10):
        arch(v,-16,-26,z,4,8,1,IVORY,DEEP)
    # Main central altar becomes an 11-block-wide frozen crown relief.
    v.disk(0,-4,-27,-27,9,IVORY)
    v.disk(0,-4,-26,-26,5,DEEP,4)
    for sx in (-1,1):
        for sz in (-1,1):
            v.line((sx*4,-26,-4+sz*4),(sx*2,-20,-4+sz*2),COLUMN,1)
    facet(v,0,-19,-4,4,4,DEEP)
    v.set(0,-16,-4,LIGHT)
    # East arena: radial seats, side barriers and separate key-vault alcove.
    v.disk(17,4,-27,-27,11,IVORY)
    v.disk(17,4,-26,-26,11,DEEP,10)
    v.disk(17,4,-25,-25,11,CUT,10)
    v.box(9,-26,2,12,-23,6,AIR) # actual walkable entrance
    v.box(15,-27,3,19,-27,5,SILVER)
    for x,z in ((9,0),(9,8),(25,0),(25,8),(17,-7),(17,15)):
        pillar(v,x,z,-26,-17,COLUMN,DEEP)
    # Frost king's tomb: distinct recessed burial chamber behind a two-bend
    # partial screen; a v-shaped stone sarcophagus and carved walls.
    v.box(9,-26,-21,25,-17,-11,DARK)
    v.box(11,-26,-19,23,-18,-13,AIR)
    v.box(10,-26,-16,13,-21,-14,AIR);v.box(13,-26,-13,15,-21,-11,AIR)
    v.box(14,-27,-19,21,-27,-13,IVORY)
    v.box(15,-26,-19,21,-25,-18,CUT)
    v.box(17,-24,-19,19,-24,-18,DEEP);v.set(18,-23,-19,LIGHT)
    for x in (11,23):
        for z in (-19,-13):pillar(v,x,z,-26,-19,COLUMN,DEEP)
    # Descend a long dogleg at the north of the lower vault; stair carves
    # through the original upper foundation only on the explicit route.
    supported_stair(v,-2,7,-2,-18,-13,-27,3,IVORY)
    v.box(-4,-27,-20,1,-27,-18,IVORY);v.box(-4,-26,-20,1,-22,-18,AIR)
    # Connect the landing to both wings and altar; no hidden blocked entrance.
    v.box(-17,-26,-19,-4,-23,-17,AIR);v.box(1,-26,-19,8,-23,-17,AIR)
    v.box(8,-26,2,12,-23,6,AIR)
    # Main upper corridor retains a 3-wide aisle on the east next to stair.
    v.box(1,-13,-20,5,-13,7,IVORY)
    v.box(1,-12,-20,5,-7,7,AIR)
    for pos in CHESTS:v.set(*pos,'chest')
    v.set(*SPAWNER,'mob_spawner');v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
    # Replace moved goals with true lower-level access beside each actor.
    goals={'crossroads':(3,-12,0),'winter_secret':(18,-26,-15),'trial':(12,-26,9),'vault':(22,-26,5)}
    v.goals=[(name,*goals.get(name,(x,y,z))) for name,x,y,z in v.goals]
    for name,p in [('lower_landing',(-2,-26,-19)),('west_memorial',(-16,-26,-7)),
                   ('royal_altar',(0,-26,-10)),('lower_arena',(17,-26,2)),('north_tomb_antechamber',(8,-26,-16))]:
        v.goal(name,*p)
    return v
