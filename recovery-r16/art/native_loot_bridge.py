#!/usr/bin/env python3
"""Translate independently authored R16 companion tables into typed SNBT.
Default validates/exports diagnostic rows only; does not mutate any pack or
historical fixed-Items fixture. The engine is authoritative for native item checks.
"""
from pathlib import Path
import argparse, base64, json, re

ID=re.compile(r"[a-z0-9_.:-]{1,96}\Z")
SHORT=re.compile(r"-?(?:0|[1-9][0-9]{0,4})s\Z")

def expect(condition, message):
    if not condition: raise ValueError(message)

def unique_object(rows):
    result={}
    for key,value in rows:
        expect(key not in result,f"duplicate JSON key {key}")
        result[key]=value
    return result

def quote(value):
    expect(isinstance(value,str) and not any(ord(c)<32 for c in value),"invalid SNBT string")
    return "'"+value.replace("\\","\\\\").replace("'","\\'")+"'"

def short(value):
    expect(isinstance(value,str) and bool(SHORT.fullmatch(value)) and -32768<=int(value[:-1])<=32767,"expected exact SNBT short")
    return value

def numeric(value):
    expect(type(value) is int,"expected exact SNBT integer")
    return str(value)

def item_snbt(item):
    expect(isinstance(item,dict) and set(item)<={"Name","Damage","tag"} and "Name" in item,"bad native item keys")
    parts=["Name:"+quote(item["Name"])]
    if "Damage" in item:parts.append("Damage:"+short(item["Damage"]))
    if "tag" in item:
        tag=item["tag"]
        expect(isinstance(tag,dict) and bool(tag) and set(tag)<={"display","ench"},"bad native tag keys")
        tags=[]
        if "display" in tag:
            display=tag["display"]
            expect(isinstance(display,dict) and bool(display) and set(display)<={"Name","Lore"},"bad display keys")
            fields=[]
            if "Name" in display:fields.append("Name:"+quote(display["Name"]))
            if "Lore" in display:
                expect(isinstance(display["Lore"],list) and len(display["Lore"])<=32,"bad lore")
                fields.append("Lore:["+','.join(quote(x) for x in display["Lore"])+"]")
            tags.append("display:{"+','.join(fields)+"}")
        if "ench" in tag:
            ench=tag["ench"];expect(isinstance(ench,list) and 0<len(ench)<=16,"bad enchant list")
            seen=set();rows=[]
            for e in ench:
                expect(isinstance(e,dict) and set(e)=={"id","lvl"},"bad enchant keys")
                eid,lvl=short(e["id"]),short(e["lvl"]);expect(eid not in seen and int(lvl[:-1])>=1,"duplicate/invalid enchant")
                seen.add(eid);rows.append("{id:"+eid+",lvl:"+lvl+"}")
            tags.append("ench:["+','.join(rows)+"]")
        parts.append("tag:{"+','.join(tags)+"}")
    return "{"+','.join(parts)+"}"

def marker_snbt(marker):
    expect(isinstance(marker,dict) and set(marker)=={"Table","Entries"} and ID.fullmatch(marker["Table"]),"bad native table")
    rows=marker["Entries"];expect(isinstance(rows,list) and 0<len(rows)<=27,"bad entry count")
    ids=set();slots=set();render=[]
    for row in rows:
        expect(isinstance(row,dict) and set(row)=={"Id","Slot","Chance","Min","Max","Item"} and ID.fullmatch(row["Id"]),"bad native entry")
        slot,chance,low,high=(row[k] for k in ("Slot","Chance","Min","Max"))
        expect(all(type(v)is int for v in (slot,chance,low,high)) and 0<=slot<27 and 0<=chance<=10000 and 1<=low<=high<=64,"bad native roll bounds")
        expect(row["Id"] not in ids and slot not in slots,"duplicate ID/slot")
        ids.add(row["Id"]);slots.add(slot)
        render.append("{Id:"+quote(row["Id"])+",Slot:"+numeric(slot)+",Chance:"+numeric(chance)+",Min:"+numeric(low)+",Max:"+numeric(high)+",Item:"+item_snbt(row["Item"])+"}")
    return "{Table:"+quote(marker["Table"])+",Entries:["+','.join(render)+"]}"

def read_authoring(path):
    doc=json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=unique_object)
    expect(doc.get("schema")=="pnxterra.author-side-loot-table" and doc.get("schemaVersion")==1,"wrong companion schema")
    structure=doc["structure"]["id"];expect(ID.fullmatch(structure),"bad root ID")
    out=[];coords=set();tables=set()
    for t in doc["tables"]:
        pos=tuple(t["chest"]["pos"]);expect(len(pos)==3 and all(type(p)is int for p in pos) and pos not in coords,"bad or duplicate chest position")
        coords.add(pos)
        marker=t["nativeMarker"];table=marker["Table"]
        expect(table==t["id"]+":v"+str(t["version"]) and table not in tables,"table identity/version mismatch")
        tables.add(table)
        public=t["entries"];native=marker["Entries"]
        expect(len(public)==len(native),"author/native entry count mismatch")
        for a,b in zip(public,native):
            expect(a["id"]==b["Id"] and a["item"]==b["Item"]["Name"] and a["slot"]==b["Slot"] and a["chance"]==b["Chance"] and a["count"]==[b["Min"],b["Max"]],"author/native entry mismatch")
        name=t["chest"]["name"]
        out.append((structure,pos,name,marker_snbt(marker)))
    expect(bool(out),"no authored chest")
    return out

def export(source, output):
    expect(not output.exists(),"output must be new")
    files=sorted(source.glob("*.authoring.json"));expect(bool(files),"missing companions")
    lines=[]
    for f in files:
        for structure,pos,name,marker in read_authoring(f):
            snbt="{CustomName:"+quote(name)+",PNXTerraLoot:"+marker+"}"
            lines.append("\t".join((f.name,structure,*map(str,pos),base64.b64encode(snbt.encode()).decode())))
    output.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"AUTHOR_NATIVE_SNBT_EXPORT files={len(files)} chestTables={len(lines)} output={output}")

# Anchored generated fixed-Items chest lines only. Refuse mismatched local
# coordinates, names, duplicates/partial rotations, or unexpected chest data.
CHEST_LINE=re.compile(r'(?m)^(?P<rotation>if\(rotationDegrees\(\)==(?P<angle>0|90|180|270)\)\{)?block\((?P<x>-?\d+),(?P<y>-?\d+),(?P<z>-?\d+),"(?P<literal>minecraft:chest(?:\[[^"\n]+\])?\{[^"\n]+\})",true\);(?P<closing>\})?$')
OLD_PREFIX=re.compile(r"(?P<base>minecraft:chest(?:\[[^\]]+\])?)\{CustomName:(?P<name>'(?:[^'\\]|\\.)*'),Items:\[.*\]\}\Z")

def terra_string(value):
    # TerraScript tokenizer consumes one escape layer. Preserve the SNBT
    # quote escapes inside the string, not an altered authored item name.
    return value.replace("\\","\\\\").replace('"','\\"')

def unquote(s):
    expect(s.startswith("'") and s.endswith("'"),"not quoted old name")
    return re.sub(r"\\(['\\])",r"\1",s[1:-1])

def transform_exact(companion,source,destination):
    expect(not destination.exists(),"destination must be absent")
    entries=read_authoring(companion)
    root=entries[0][0];expect(source.name==destination.name==root+".tesf","source/destination root mismatch")
    expected={pos:(name,marker) for _,pos,name,marker in entries}
    text=source.read_bytes().decode("utf-8")
    angles={pos:[] for pos in expected}
    def replace(m):
        pos=tuple(int(m[k]) for k in ("x","y","z"))
        expect(pos in expected,f"unlisted authored chest {pos}")
        before=OLD_PREFIX.fullmatch(m["literal"])
        expect(before is not None,f"not exact legacy Items chest {pos}")
        name,marker=expected[pos]
        expect(unquote(before["name"])==name,f"chest CustomName differs at {pos}: {before['name']} != {name}")
        angle=None if m["angle"] is None else int(m["angle"])
        expect((angle is None)==(m["closing"] is None),f"bad rotation syntax at {pos}")
        angles[pos].append(angle)
        literal=before["base"]+"{CustomName:"+quote(name)+",PNXTerraLoot:"+marker+"}"
        start=m.start("literal")-m.start();end=m.end("literal")-m.start()
        return m[0][:start]+terra_string(literal)+m[0][end:]
    changed=CHEST_LINE.sub(replace,text)
    for pos,seen in angles.items():
        expect(seen==[None] or len(seen)==4 and set(seen)=={0,90,180,270},f"missing/duplicate/partial chest rotations {pos}: {seen}")
    expected_lines=sum(len(v) for v in angles.values())
    expect(changed.count("PNXTerraLoot:")==expected_lines and "CustomName:" in changed and not re.search(r'minecraft:chest[^"\n]*?Items:\[',changed),"unconverted legacy chest or stray marker")
    destination.write_bytes(changed.encode("utf-8"))
    print(f"AUTHOR_NATIVE_EXACT_PATCH root={root} chests={len(expected)} markerLines={expected_lines}")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--exact-structure",type=Path,help="exact legacy TESF source; source argument is one companion JSON, output is a NEW TESF")
    a=p.parse_args()
    if a.exact_structure is None:export(a.source,a.output)
    else:transform_exact(a.source,a.exact_structure,a.output)
