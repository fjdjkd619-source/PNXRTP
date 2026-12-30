#!/usr/bin/env python3
"""Separate Eclipse loot-only design: named native equipment, lore, real enchants.
Only exact existing architecture/guard candidates can be used. No new custom
client item identifiers, mods, or unverified NBT field names."""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree

BASES={
    False:("43f3fca21591ae8ca8240c2979f7ff25f200cdc6036240e860378b1434c0e0bc","398584c95290dc4aa08d16f3f8ef983b9c2bc8efa291d042216d695cfeafca16"),
    True:("a3e7627c7ccb70b4361246176492ae97402acdc27c11dafad18131edb288c145","cf67f174dcbdaf1d02b31dcc51b656476336dbd5da0c63bc8adda874fa2b82f3"),
}
ROOT="fantasy_sky_burial"
# chest, slot, before ID/count, after ID/count, actual Bedrock display and enchantments
RELICS=(
    ("Buried Pilgrim’s Offering",4,"gold_ingot",3,"iron_sword",1,"Pilgrim’s Vigil","A blade sworn to guard the forgotten.",((10,3),(17,2))),
    ("Astronomer’s Testament",4,"spyglass",1,"spyglass",1,"Lens of the Last Eclipse","The observatory’s final instrument.",()),
    ("Eclipse Crown",13,"diamond",2,"diamond_sword",1,"Eclipse’s Oath","Carried by the last keeper of the crown.",((9,2),(17,2))),
)
def compose(source,old_proof,output,proof,guarded):
    base,sha=BASES[guarded]
    assert tree(source)==(base,1591)
    assert not output.exists() and not proof.exists()
    p=source/'structures/fantasy'/f'{ROOT}.tesf'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
    shutil.copytree(source,output);shutil.copytree(old_proof,proof)
    dst=output/p.relative_to(source);text=p.read_text()
    actors=(proof/'actors.tsv').read_text().splitlines();metadata=[]
    for chest,slot,oldid,oldcount,item,count,name,lore,enchantments in RELICS:
        old=f"{{Slot:{slot}b,Name:'minecraft:{oldid}',Count:{oldcount}b,Damage:0s,WasPickedUp:0b}}"
        ench=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in enchantments)+']') if enchantments else ''
        tag=f"tag:{{display:{{Name:'{name}',Lore:['{lore}']}}{ench}}}"
        new=f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b,{tag}}}"
        lines=text.splitlines()
        matches=[i for i,line in enumerate(lines) if f"CustomName:'{chest}'" in line]
        assert len(matches)==1 and lines[matches[0]].count(old)==1
        lines[matches[0]]=lines[matches[0]].replace(old,new,1)
        text='\n'.join(lines)+'\n'
        rows=[i for i,s in enumerate(actors) if s.split('\t')[4]==chest]
        assert len(rows)==1
        target=f"{slot}:minecraft:{oldid}:{oldcount}";repl=f"{slot}:minecraft:{item}:{count}"
        assert actors[rows[0]].count(target)==1
        actors[rows[0]]=actors[rows[0]].replace(target,repl)
        metadata.append('\t'.join((chest,str(slot),name,lore,','.join(f'{e}:{l}' for e,l in enchantments) or '-')))
    dst.write_text(text)
    (proof/'actors.tsv').write_text('\n'.join(actors)+'\n')
    (proof/'relics.tsv').write_text('\n'.join(metadata)+'\n')
    delta=[x.relative_to(source).as_posix() for x in source.rglob('*') if x.is_file() and x.read_bytes()!=(output/x.relative_to(source)).read_bytes()]
    assert delta==['structures/fantasy/'+ROOT+'.tesf']
    candidate,count=tree(output)
    result={'scope':'separate native enchanted/named Eclipse loot candidate, no active pack or client claim','guarded':guarded,'base':base,'candidate':candidate,'files':count,'delta':delta,'script_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'relic_count':len(RELICS),'native_enchanted_weapons':2}
    (proof/'relic-manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','old_proof','output','proof'):p.add_argument(n,type=Path)
    p.add_argument('--guarded',action='store_true');a=p.parse_args()
    compose(a.source,a.old_proof,a.output,a.proof,a.guarded)
