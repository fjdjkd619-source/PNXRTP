#!/usr/bin/env python3
"""Finalize an exact fresh immutable test kit only after actual packaged fresh
and same-directory cold strict proofs. Never package mutated world data.
Runtime bytes from tested provisional archive are unchanged."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('provisional','fresh','cold','output'):p.add_argument(name,type=Path)
 a=p.parse_args();assert not a.output.exists()
 f=json.loads((a.fresh/'result.json').read_text());c=json.loads((a.cold/'result.json').read_text())
 assert f['verdict']=='PASS' and f['state']=='FRESH_COMPLETE' and f['offlineStrictPhysicalPass'] and f['physicalMismatchRows']==0 and f['childExit']==0 and f['phaseToFiveTargetsSeconds']<=420
 assert c['verdict']=='PASS' and c['state']=='COMPLETE' and c['strictBeforeAfter'] and c['matchingTerrainFingerprints'] and c['childExit']==0 and c['walSHA256']==f['walSHA256']
 assert f['resourcePackServerOrder']==c['resourcePackServerOrder']==['00-PastelCuteWorld.mcpack','10-PNXRTP-Luminara-Atelier.mcpack','20-PNXRTP-Hearthglass.mcpack']
 count=f['authorAliasesListed'];assert count>=150 and f['authorPages']==(count+7)//8
 with zipfile.ZipFile(a.provisional) as base:
  assert base.testzip() is None and len(base.namelist())==len(set(base.namelist()))
  manifest=json.loads(base.read('MANIFEST.json'));assert manifest['immutableNewWorldProfile'] and not manifest['productionAcceptance'] and not manifest['includesExistingWorlds'] and not manifest['testOnlyEngineFlagsEnabled']
  checks={}
  for line in base.read('SHA256SUMS').decode().splitlines():
   h,n=line.split('  ',1);assert n not in checks and not n.startswith('/') and '..' not in Path(n).parts and sha(base.read(n))==h;checks[n]=h
  assert set(base.namelist())==set(checks)|{'SHA256SUMS'}
  assert all(not n.startswith('worlds/') or n=='worlds/world/config.json' for n in checks)
  assert manifest['core']==checks['powernukkitx.jar'] and manifest['adapter']==checks['plugins/PNX-Terra-1.0.0.jar']
  fresh_log=(a.fresh/'server.log').read_text(errors='replace');cold_log=(a.cold/'server.log').read_text(errors='replace')
  pat=r'IMMUTABLE_BASE_V1_RUNTIME_OPEN world=world\|20261228\|dimension=0 pack=([a-f0-9]{64}) engine=([a-f0-9]{64})'
  fl=re.findall(pat,fresh_log);co=re.findall(pat,cold_log)
  assert len(fl)==len(co)==1 and fl==co and fl[0][0]==manifest['packTree']
  engine_hash=sha(('immutable-base-v1\0'+manifest['core']+'\0'+manifest['adapter']).encode('ascii'));assert fl[0][1]==engine_hash
  def summary(path):
   text=path.read_text();return '\n'.join(l for l in text.splitlines() if l.startswith(('Physical WAL/LevelDB','LevelDB ChunkPos','target ChunkPos','PASS ','FINGERPRINT ','before ','after ')))+'\n'
  for name in ('before','after'):
   assert len(re.findall(r'^Physical WAL/LevelDB .* differences=0$',(a.cold/f'{name}-strict.txt').read_text(),re.M))==5
  manifest['status']='initial-test-only'
  manifest['testEvidence']['initial151Runtime']='Actual packaged ordinary immutable-base-v1 fresh and same-directory resume strict PASS; client, real host and full natural/art acceptance still open.'
  manifest['testEvidence']['actualPackagedFresh']=f;manifest['testEvidence']['actualPackagedCold']=c
  manifest['testEvidence']['knownBlocker']='Initial testing only. Real Bedrock login and client resource transfer/Nexuz load not verified. 58 guarded dry candidates and 93 lab-only authored models, not 151 naturally accepted. Do not overwrite any existing world.'
  readme=f"""# PNXRTP / Fantasy R16 — комплект для начальных тестов (151 авторский проект)

**Это отдельный новый тестовый мир, не финальный релиз и не разрешение на обновление существующего мира.**

Проверен фактический запуск именно этого комплекта: {count} зарегистрированных авторских проектов, 60 (30 + 30) нативных биомов и три .mcpack на стороне сервера. Пять целевых чанков сохранены за {f['phaseToFiveTargetsSeconds']:.2f} с от начала запроса; 20 с нормальной работы после сохранения, штатное завершение, сверка физических блоков WAL/LevelDB без расхождений. Фактический повторный запуск: {c['seconds']:.2f} с, 5/5, те же хеши мира и WAL без повторной генерации. Тест проводился в облачной изолированной среде; реальный Nexuz, подключение Bedrock, клиентская визуальная и природная приёмка пока открыты.

## Запуск
1. Разверните архив **в отдельной пустой папке**, не поверх /pnx.gen, /pnx.time или любого старого мира. Не изменяйте рабочий сервер без резервной копии и отдельного согласования.
2. Требуется Java 25. Для нового мира: PNX_JAVA=/home/container/java25/bin/java bash start-immutable-new-world.sh fresh. Подставьте фактический путь Java. Этот специальный старт проверяет SHA256 и создаёт версионную квитанцию для нового мира. Обычный start.sh не предназначен для этой политики.
3. Посмотрите журнал; после первого успешного запуска штатно остановите сервер. Для подключения с телефона задайте IP и выделенный порт только отдельного тестового инстанса в pnx.yml/server.properties и добавьте свой Bedrock-аккаунт в allowlist. Исходная настройка loopback, авторизация включена.
4. Все следующие запуски: PNX_JAVA=/home/container/java25/bin/java bash start-immutable-new-world.sh resume. Не запускайте fresh повторно, не стирайте WAL/LevelDB и квитанцию. Не добавляйте тестовые JVM-флаги, не отключайте защитные проверки.
5. /r16structures list fantasy_r16_author_ 1 показывает регистрации; 58 природных кандидатов и 93 лабораторных алиаса не являются полной природной генерацией. Отдельный ZIP нативных шаблонов .mcstructure позволяет визуально проверять постройки в заранее сгенерированном отдельном творческом регионе. Лут основного генератора вероятностный, у preview-образцов фиксирован только демонстрационный экземпляр.
6. Все три .mcpack находятся в resource_packs/. PastelCuteWorld сохранён исходным, два независимых оверлея дополнены. Не распространяйте частный Pastel без проверки лицензии. Реальная клиентская загрузка и мобильная визуальная производительность ещё проверяются.

См. IMMUTABLE_NEW_WORLD_RU.md, MANIFEST.json, docs/evidence/ и SHA256SUMS. Целевой пробный профиль Java 25, 3 CPU, 512/2560 MiB heap, не полная оценка RAM6GB/disk25GB.
"""
  replacements={'MANIFEST.json':(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode(),'README-START-HERE-RU.md':readme.encode()}
  additions={'docs/evidence/actual-packaged-fresh.json':(json.dumps(f,indent=2)+'\n').encode(),'docs/evidence/actual-packaged-cold.json':(json.dumps(c,indent=2)+'\n').encode(),'docs/evidence/actual-fresh-physical-summary.txt':summary(a.fresh/'offline-persistence.txt').encode(),'docs/evidence/actual-cold-before-physical-summary.txt':summary(a.cold/'before-strict.txt').encode(),'docs/evidence/actual-cold-after-physical-summary.txt':summary(a.cold/'after-strict.txt').encode(),'docs/evidence/actual-cold-fingerprints-summary.txt':summary(a.cold/'fingerprints.txt').encode()}
  assert not set(additions)&set(checks)
  rows={**checks,**{n:sha(b) for n,b in replacements.items()},**{n:sha(b) for n,b in additions.items()}}
  sums=''.join(f'{h}  {n}\n' for n,h in sorted(rows.items())).encode()
  with zipfile.ZipFile(a.output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
   for info in base.infolist():
    n=info.filename;b=sums if n=='SHA256SUMS' else replacements.get(n,base.read(n));z.writestr(info,b)
   for n,b in additions.items():z.writestr(n,b)
 with zipfile.ZipFile(a.output) as z:
  assert z.testzip() is None and set(z.namelist())==set(rows)|{'SHA256SUMS'}
  for n,h in rows.items():assert sha(z.read(n))==h,n
  assert all(rows[n]==h for n,h in checks.items() if n not in replacements)
 print(json.dumps({'archive':str(a.output),'sha256':sha(a.output.read_bytes()),'sizeBytes':a.output.stat().st_size,'members':len(rows)+1,'status':'initial-test-only','runtimeFileBytesUnchanged':True},indent=2))
if __name__=='__main__':main()
