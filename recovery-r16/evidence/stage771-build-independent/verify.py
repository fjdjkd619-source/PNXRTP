import io,zipfile,hashlib,json,re,urllib.request
import sys
raw=open(sys.argv[1],'rb').read()
z=zipfile.ZipFile(io.BytesIO(raw))
assert len(raw)==75630 and hashlib.sha256(raw).hexdigest()=="3f1dfb0d8a9533fc435ddbde1e83a839d4019a9a5f748c830dc195637a0b4a8e" and z.testzip() is None and len(z.namelist())==35
h=lambda b:hashlib.sha256(b).hexdigest()
pins=json.loads(z.read("build771/proof/class-pins.json"))
paths={f"build771/{d}/{n}":v for d,cs in pins.items() for n,v in cs.items()}
assert {n for n in z.namelist() if n.endswith(".class")}==set(paths)
assert all(h(z.read(n))==v and z.read(n)[:4]==b"\xca\xfe\xba\xbe" and int.from_bytes(z.read(n)[6:8],"big")==69 for n,v in paths.items())
o=json.loads(z.read("build771/proof/overlay.json"));assert o["baseEntries"]==44356 and o["unchanged"]==44351 and len(o["changed"])==5 and len(o["added"])==2 and o["allOtherEntriesExact"] is True and not o["nativeRun"]
assert all(pins["trace-classes"][n]==v for n,v in {**o["changed"],**o["added"]}.items())
s=json.loads(z.read("build771/proof/source-proof.json")); assert s["exactReverse"] and s["loginOperations"]==12 and s["clientOperations"]==11 and not s["nativeRun"]
expected_sources={"loginInput":"e0aae16bd0f4f95e0397e75c3fd106bda4a3a001b943214ade5f92f026801b5e","loginOutput":"187e8b2ca2c6eb4bc5ed55f0b7d5bbca9138b8791f9f3013bdb9850e2b6b8ef8","clientInput":"e6498a6cf5c7e1bb9ad59df926e6a4edda9df0cd2c7f5b126f225259184d61d4","clientOutput":"3b832eb5acd2f9202533754655b5e24d5516606649ffff31bf77544b4ba51052"}
assert all(s[k]==v for k,v in expected_sources.items()),(s,expected_sources)
g=z.read("build771/proof/guard-contract.log").decode().splitlines(); expectedServer=[False]*5+[True,False];expectedClient=[False]*5+[True]
assert [m.group(1)=="true" for l in g if (m:=re.fullmatch(r"P121_STAGE771_CONTRACT guard=(true|false) sessions=2 rows=64 localExact=true",l))]==expectedServer
assert [m.group(1)=="true" for l in g if (m:=re.fullmatch(r"P121_STAGE771_CLIENT_CONTRACT guard=(true|false)",l))]==expectedClient
synthetic=[l for l in g if re.fullmatch(r"P121_STAGE771_CLIENT fixture=R16FixtureA nano=-?\d+ stage=CONTRACT detail=ONLY mapping=unknown",l)]
assert len(synthetic)==64 and len(g)==77
assert "P121_ROUTE_CONTRACT detour=true deliveredGuard=true exactFloor=true jumpClear=true edgeLanding=true flatDiagonal=true cooperativeFollow=true attemptedTrail=true shorelineContinuation=true" in z.read("build771/proof/route-contract.log").decode()
print(json.dumps({"zipMembers":len(z.namelist()),"classCount":len(paths),"exactSourceSHA":expected_sources,"overlay":o,"guardServer":expectedServer,"guardClient":expectedClient,"syntheticClientRows":len(synthetic),"allPinsExact":True,"nativeRun":False},sort_keys=True))
