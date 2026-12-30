"""Private initial-test archive with explicitly explained native postphysics
changes. The strict stopped WAL-winner gate remains RED, never renamed PASS.
Require the untraced actual packaged fresh prephysics receipts, same-directory
settled cold equality, independently executed trace-only repeat that explains
every difference, equal full semantic source histories/receipts, and exact
settled physical cells. Do not ship the trace core or any world data.
"""
import argparse,hashlib,json,re,sys,zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for k in ('provisional','fresh','cold','traced_fresh','trace_core_proof','semantic','cross_cells','output'):p.add_argument(k,type=Path)
a=p.parse_args();assert not a.output.exists()
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
f=read(a.fresh/'result.json');c=read(a.cold/'result.json');t=read(a.traced_fresh/'result.json');tp=read(a.trace_core_proof);sem=read(a.semantic)
assert all(x['verdict']=='FAIL' and x['state']=='FRESH_COMPLETE' and not x['offlineStrictPhysicalPass'] and x['physicalMismatchRows']==20 and x['childExit']==0 and x['phaseToFiveTargetsSeconds']<=420 for x in (f,t))
assert c['verdict']=='FORENSIC_POSTPHYSICS_STABLE' and c['state']=='COMPLETE' and c['childExit']==0 and not c['strictBeforeAfter'] and c['strictSame20MismatchBeforeAfter'] and c['matchingTerrainFingerprints'] and c['matchingAll983040CellsAnd20Metadata'] and c['walSHA256']==f['walSHA256']
packs=['00-PastelCuteWorld.mcpack','10-PNXRTP-Luminara-Atelier.mcpack','20-PNXRTP-Hearthglass.mcpack'];assert f['resourcePackServerOrder']==c['resourcePackServerOrder']==t['resourcePackServerOrder']==packs
assert f['authorAliasesListed']==t['authorAliasesListed']==151 and f['authorPages']==t['authorPages']==19
pre=re.compile(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([0-9a-f]{64})')
def receipts(d):
 m=pre.findall((d/'server.log').read_text(errors='replace'));assert len(m)==5 and {(int(x),int(z)) for x,z,_,_ in m}=={(0,0),(-1,0),(1,0),(0,-1),(0,1)}
 return sorted(m)
rf,rt=receipts(a.fresh),receipts(a.traced_fresh);assert rf==rt
sig=lambda d:sorted(re.findall(r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[\w_]+) actual=(minecraft:[\w_]+)',(d/'offline-persistence.txt').read_text(),re.M))
assert len(sig(a.fresh))==20 and sig(a.fresh)==sig(a.traced_fresh)
# Independently verify the same-run trace difference explanation directly,
# rather than trusting a textual summary.
import importlib.util
trace_script=Path(__file__).resolve().parent.parent/'validation/explain-native-gravel-trace.py'
spec=importlib.util.spec_from_file_location('explain_native_gravel_trace',trace_script)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
explain=mod.explain
pairs,net=explain((a.traced_fresh/'server.log').read_text(errors='replace'),(a.traced_fresh/'offline-persistence.txt').read_text(),'world')
assert net==20 and len(pairs)==12
assert sem['full_repeat_match'] and sem['five_target_receipts_match'] and sem['five_target_winners_match'] and sem['common_completed_anchors']==sem['matching_anchor_content']==1365 and sem['differing_anchor_content']==0 and sem['complete_lighting_projection_targets']==21 and not sem['physical_winner_differences_by_target'] and sem['unfinished']==[0,0]
full=a.cross_cells.read_text();assert 'TOTAL chunks=5 checked=983040 changed=0' in full and full.count('equal=true')==20 and 'equal=false' not in full
with zipfile.ZipFile(a.provisional) as base:
 assert base.testzip() is None and len(base.namelist())==len(set(base.namelist()))
 m=json.loads(base.read('MANIFEST.json'));assert m['immutableNewWorldProfile'] and not m['productionAcceptance'] and not m['includesExistingWorlds'] and not m['testOnlyEngineFlagsEnabled']
 checks={}
 for line in base.read('SHA256SUMS').decode().splitlines():
  h,n=line.split('  ',1);assert n not in checks and not n.startswith('/') and '..' not in Path(n).parts and sha(base.read(n))==h;checks[n]=h
 assert set(base.namelist())==set(checks)|{'SHA256SUMS'} and all(not n.startswith('worlds/') or n=='worlds/world/config.json' for n in checks)
 assert checks['powernukkitx.jar']==m['core']==tp['untracedCore'] and checks['plugins/PNX-Terra-1.0.0.jar']==m['adapter']
 assert tp['traceCore']!=m['core'] and set(tp['changedClasses'])=={'org/powernukkitx/block/BlockFallable.class','org/powernukkitx/entity/item/EntityFallingBlock.class'}
 pat=r'IMMUTABLE_BASE_V1_RUNTIME_OPEN world=world\|20261228\|dimension=0 pack=([a-f0-9]{64}) engine=([a-f0-9]{64})'
 logs=[(x/'server.log').read_text(errors='replace') for x in (a.fresh,a.cold,a.traced_fresh)]
 identity=lambda core:sha(('immutable-base-v1\0'+core+'\0'+m['adapter']).encode('ascii'))
 assert re.findall(pat,logs[0])==re.findall(pat,logs[1])==[(m['packTree'],identity(m['core']))]
 assert re.findall(pat,logs[2])==[(m['packTree'],identity(tp['traceCore']))]
 m['status']='initial-test-only'
 m['strictStoppedPhysicalGate']='RED_20_EXPECTED_NATIVE_GRAVITY_TRANSITIONS_SEPARATELY_PROVED'
 ev=m['testEvidence'];ev['initial151Runtime']='Actual packaged ordinary immutable fresh completed 5/5, prephysics physical winners verified. Strict stopped WAL-vs-settled gate remains RED20; independently executed trace-only repeat accounts for all20 by 12 native gravity moves, same semantic projections and settled cells, actual untraced same-dir cold stable. Initial testing only, not strict raw PASS or release.'
 ev['actualPackagedFresh']=f;ev['actualPackagedCold']=c;ev['traceOnlyFresh']=t;ev['traceOnlyCoreProof']=tp;ev['traceSemanticComparison']=sem
 ev['prephysicsPhysicalReceipts']=[{'x':int(x),'z':int(z),'cells':int(n),'sha256':h} for x,z,n,h in rf]
 ev['knownBlocker']='No real Bedrock login/client transfer/Nexuz load or final natural/art acceptance. 58 guarded dry candidates and93 lab-only authored models. Separate new test world only.'
 n=sum(int(x[2]) for x in rf)
 readme=f"""# PNXRTP / Fantasy R16 — отдельная сборка для начальных тестов (151 модель)

**Не финальный релиз, не обновление существующего мира.** 151 авторская модель, 60 (30 + 30) нативных биомов и три .mcpack на сервере. 58 кандидатов природного размещения и 93 лабораторных алиаса; полная природная, художественная и клиентская приёмка не завершена.

Фактический новый мир: 5/5 чанков записаны за {f['phaseToFiveTargetsSeconds']:.2f} с, все {n} проверенных физических блоков до нативной физики совпали. Строгая сверка остановленного мира с первоначальными WAL-блоками остаётся RED: 20 отличий гравия/воды/воздуха. Изолированное повторение с двумя трассировочными классами доказало ровно 12 нативных падений гравия, объясняющих все 20 отличий; семантика всех 1365 исходных историй, 21 проекция и 5 квитанций совпадают, физическое состояние после оседания совпадает по всем 983040 ячейкам. У обычной (не трассировочной) сборки повторный запуск {c['seconds']:.2f} с восстановил 5/5 с неизменными WAL, 983040 ячейками и 20 ключами метаданных. Это отдельная приёмка естественной физики, **не** утверждение, что строгая сырьевая сверка прошла. Трассировочные классы не распространяются. Реальные два Bedrock-клиента и Nexuz ещё не проверены.

## Запуск
1. Только отдельная пустая папка, не /pnx.gen, /pnx.time и не пользовательский мир.
2. Java 25: PNX_JAVA=/home/container/java25/bin/java bash start-immutable-new-world.sh fresh (подставьте фактический путь Java).
3. После штатной остановки повторный запуск того же мира: PNX_JAVA=/home/container/java25/bin/java bash start-immutable-new-world.sh resume. Не стирайте WAL, LevelDB и квитанцию.
4. IP и выделенный UDP-порт изменяйте только для отдельного тестового экземпляра, оставьте Xbox-auth и allowlist включёнными.
5. /r16structures list fantasy_r16_author_ 1 — регистрация. Отдельный ZIP нативных .mcstructure нужен для визуальной проверки моделей в подготовленном творческом регионе; демонстрационный лут фиксирован, реальный генератор использует вероятностные таблицы.
6. Все три .mcpack в resource_packs/. Исходный PastelCuteWorld сохранён частным, два независимых оверлея. Фактическая передача клиенту пока не подтверждена.

Подробные фактические доказательства: docs/evidence/ и MANIFEST.json. Пробный JVM-профиль 3 CPU, 512/2560 MiB heap; реальный бюджет 6GB RAM/25GB диска требует отдельного измерения.
"""
 replacements={'MANIFEST.json':(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode(),'README-START-HERE-RU.md':readme.encode()}
 summary=lambda p:('\n'.join(l for l in p.read_text(errors='replace').splitlines() if l.startswith(('Physical WAL/LevelDB','PHYSICAL_MISMATCH','LevelDB ChunkPos','target ChunkPos','PASS ','FINGERPRINT ','before ','after ')))+'\n').encode()
 additions={'docs/evidence/actual-packaged-fresh-raw-RED.json':(json.dumps(f,indent=2)+'\n').encode(),'docs/evidence/actual-packaged-cold-settled.json':(json.dumps(c,indent=2)+'\n').encode(),'docs/evidence/actual-traced-fresh-raw-RED.json':(json.dumps(t,indent=2)+'\n').encode(),'docs/evidence/actual-fresh-physical-RED.txt':summary(a.fresh/'offline-persistence.txt'),'docs/evidence/actual-cold-before-physical-RED.txt':summary(a.cold/'before-strict.txt'),'docs/evidence/actual-cold-after-physical-RED.txt':summary(a.cold/'after-strict.txt'),'docs/evidence/trace-moves.json':(json.dumps({'actualSameRunMoves':pairs,'netDifferences':net,'strictRawStatus':'RED'},indent=2)+'\n').encode(),'docs/evidence/trace-full-semantic.json':a.semantic.read_bytes(),'docs/evidence/trace-settled-cell-equality.txt':a.cross_cells.read_bytes()}
 assert not set(additions)&set(checks)
 rows={**checks,**{n:sha(b) for n,b in replacements.items()},**{n:sha(b) for n,b in additions.items()}};sums=''.join(f'{h}  {n}\n' for n,h in sorted(rows.items())).encode()
 with zipfile.ZipFile(a.output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for i in base.infolist():z.writestr(i,sums if i.filename=='SHA256SUMS' else replacements.get(i.filename,base.read(i)))
  for name,data in additions.items():z.writestr(name,data)
with zipfile.ZipFile(a.output) as z:
 assert z.testzip() is None and set(z.namelist())==set(rows)|{'SHA256SUMS'} and all(sha(z.read(k))==v for k,v in rows.items())
 assert all(rows[n]==h for n,h in checks.items() if n not in replacements)
 print(json.dumps({'archive':str(a.output),'sha256':sha(a.output.read_bytes()),'sizeBytes':a.output.stat().st_size,'members':len(rows)+1,'status':'initial-test-only','strictRawStoppedGate':'RED_20_TRACE_EXPLAINED','runtimeFileBytesUnchanged':True},indent=2))
