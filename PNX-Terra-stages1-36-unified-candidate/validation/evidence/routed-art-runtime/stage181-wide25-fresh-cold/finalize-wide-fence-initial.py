"""Fresh separate Quality32 candidate5B initial-test ZIP only after actual
25/25 prephysics and same-directory cold raw/settled equality. No probe
plugins, worlds, or diagnostic flags ever delivered. Strict raw RED remains RED.
"""
from pathlib import Path
import zipfile,hashlib,json,re,sys
S=Path(__file__).resolve().parent
fresh=S/'actual25-scoped-fence-retry';cold=S/'actual25-scoped-cold-retry'
old=S.parent/'PNXRTP-Fantasy-R16-151-QUALITY32-NATIVE-PHYSICS-INITIAL-TEST.zip'
new=S.parent/'PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip'
core=S/'powernukkitx-scoped-fence.jar'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
assert not new.exists() and sha(old)=='ab5278793fd51c4ca593aec990eff9cc6616f6e4d8736908cd705c90b8199c6f'
a=json.loads((fresh/'result.json').read_text());b=json.loads((cold/'result.json').read_text())
assert a['verdict'] in ('STRICT_PASS','PREPHYSICS_25_PASS_RAW_RED') and a['prephysics25'] and a['childExit']==0 and a['center']==[0,0]
assert b['verdict'] in ('STRICT_PASS','FORENSIC_SETTLED_STABLE_RAW_RED') and b['childExit']==0 and b['resumedTargets']==25 and b['matchingAll4915200CellsAnd100Meta'] and b['noNewAnchors']
assert b['walSHA256Before']==b['walSHA256After']==a['walSHA256'] and b['receiptSHA256Before']==b['receiptSHA256After']
assert bool(a['strictRaw25'])==bool(b['strictRawBeforeAfter'])
assert sha(core)==a['coreSHA256']=='e5179a78fdc446286cff1fe2b614d1c096045cecbdf729ddd592aca44a78ab97'
root=fresh/'payload';assert sha(root/'powernukkitx.jar')==sha(root/'engine/powernukkitx.jar')==sha(core)
assert sha(root/'plugins/PNX-Terra-1.0.0.jar')=='59fceb62566b2885f92f7a5cf423a45ccf14843652596a2aa3943841d185a360'
log=(fresh/'server.log').read_text(errors='replace')
rows=[dict(x=int(x),z=int(z),cells=int(n),sha256=h) for x,z,n,h in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([0-9a-f]{64})',log)]
assert len(rows)==25 and {(r['x'],r['z']) for r in rows}=={(x,z) for x in range(-2,3) for z in range(-2,3)}
assert next(r for r in rows if r['x']==r['z']==1)['cells']==2349
cells=sum(r['cells'] for r in rows)
sig=json.loads((S/'wide-settled-signature.json').read_text());assert sig['sameUnion'] and sig['allEqualCountsAndDownward'] and sig['strictRaw']=='RED_60' and a['physicalMismatchRows']==60
with zipfile.ZipFile(old) as z:
 assert z.testzip() is None and len(z.namelist())==1974 and len(set(z.namelist()))==1974
 hashes={n:h for h,n in (l.split('  ',1) for l in z.read('SHA256SUMS').decode().splitlines())}
 assert set(hashes)|{'SHA256SUMS'}==set(z.namelist()) and all(digest(z.read(n))==h for n,h in hashes.items())
 original=z.read('powernukkitx.jar')
 from io import BytesIO
 with zipfile.ZipFile(BytesIO(original)) as base,zipfile.ZipFile(core) as candidate:
  assert base.namelist()==candidate.namelist()
  assert [n for n in base.namelist() if base.read(n)!=candidate.read(n)]==['org/powernukkitx/level/Level.class']
 m=json.loads(z.read('MANIFEST.json'));m['core']=sha(core)
 m['technicalHead']='Stage181b exact one-class scoped ordinary early physics fence; previously released candidate4 replaced only Level.class. Source branch work/r16-full-20261228. Stage182 mandatory default readback adapter not in this tested artifact.'
 m['strictStoppedPhysicalGate']='PASS_25' if a['strictRaw25'] else f"RED_{a['physicalMismatchRows']}_RAW_AFTER_PHYSICS_NOT_FULLY_TRACED"
 ev=m['testEvidence']
 for k in ('initial151Runtime','actualPackagedFresh','actualPackagedCold','traceOnlyFresh','traceOnlyCoreProof','traceSemanticComparison','prephysicsPhysicalReceipts'):
  ev['priorCandidate4_'+k]=ev.pop(k)
 ev['actualWideFenceFresh']=a;ev['actualWideFenceCold']=b;ev['widePrephysicsPhysicalReceipts']=rows;ev['wideSettledStrictSignature']=sig
 ev['knownBlocker']='Exact earlier 8/25 pre-ACK refusal reproduced; this exact scoped candidate passed all25 readbacks and settled same-dir cold. Postphysics raw strict status explicit; no complete live world, natural placement, host/client or production acceptance. Original default verification remains diagnostic-only in this archive; subsequent Stage182 separate candidate under test.'
 ev['initial151Runtime']=f"Actual ordinary new private Quality32 derived runtime, explicit console 25 targets, candidate5B same core+adapter, operator warmup fixture not shipped. All25 raw prephysics {cells} winner checks. Actual cold all25 4915200 cells/100 meta equal; strict afterphysics={a['strictRaw25']}; time420={a['strict420Command']}."
 readme=z.read('README-START-HERE-RU.md').decode()
 i=readme.index('Фактический новый мир:');j=readme.index('## Запуск',i)
 readme=readme[:i]+f"**Обновление Stage181b:** ранняя нативная физика до публикации чанка исправлена в отдельном ядре. В полностью новом тестовом мире с диагностической командой 25/25 чанков прошли проверку физических блоков до ACK ({cells} ячеек) за {a['commandElapsedSeconds']} с от команды; прежний проблемный чанк (1,1) прошёл все 2349 ячеек. Самостоятельная остановка и холодный запуск: {b['seconds']} с, все 25 чанков, все 4 915 200 физических ячеек и 100 метаданных совпали; WAL и квитанция неизменны. Строгая сверка остановленного мира с первоначальными WAL-блоками: {'PASS' if a['strictRaw25'] else 'RED '+str(a['physicalMismatchRows'])+' (все 60 совпали с прежними 20 + 40 изменениями гравия: 30 смещений вниз в 17 колоннах; трассировка всех перемещений именно этого широкого теста ещё не выполнялась)'}; не выдаётся за релиз. Тестовая прогревающая команда и её плагин в этот архив НЕ входят. В архиве точные проверенные core и adapter; отдельная последующая обязательная проверка физического хеша без диагностического флага ещё испытывается. Сеть клиента и Nexuz не проверены.\n\n"+readme[j:]
 evidence=json.dumps({'scope':'exact candidate5B 25 actual fresh + cold. Strict afterphysics gate independent; no real client or host. Warmup plug-in test only, not delivered.','fresh':a,'cold':b,'prephysics':rows,'strictSignature':sig},indent=2,ensure_ascii=False).encode()+b'\n'
 updates={'powernukkitx.jar':core.read_bytes(),'MANIFEST.json':json.dumps(m,indent=2,ensure_ascii=False).encode()+b'\n','README-START-HERE-RU.md':readme.encode(),'docs/evidence/stage181-wide-fence-candidate.json':evidence}
 for n,v in updates.items():hashes[n]=digest(v)
 checks=''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())).encode()
 with zipfile.ZipFile(new,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for i in z.infolist():
   if i.filename=='SHA256SUMS':w.writestr(i,checks)
   else:w.writestr(i,updates.get(i.filename,z.read(i.filename)))
  w.writestr('docs/evidence/stage181-wide-fence-candidate.json',evidence)
with zipfile.ZipFile(old) as z,zipfile.ZipFile(new) as w:
 assert w.testzip() is None
 assert set(w.namelist())==set(hashes)|{'SHA256SUMS'} and len(w.namelist())==1975
 assert all(digest(w.read(n))==h for n,h in hashes.items())
 assert {n for n in z.namelist() if z.read(n)!=w.read(n)}=={'powernukkitx.jar','MANIFEST.json','README-START-HERE-RU.md','SHA256SUMS'}
 assert not any('R16SpawnWarmup' in n or 'ResumeProbe' in n or '/db/' in n or '.wal' in n for n in w.namelist())
print('WIDE_FENCE_INITIAL_TEST_READY',new,new.stat().st_size,sha(new),'before_physics_cells',cells,'strict_raw',a['strictRaw25'],'strict_420',a['strict420Command'],flush=True)
