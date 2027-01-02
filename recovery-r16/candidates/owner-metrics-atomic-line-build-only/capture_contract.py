#!/usr/bin/env python3
"""Actual Java regular-file shared descriptor contract only; no server or archived log edits."""
import hashlib,json,pathlib,re,subprocess,sys
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
java=sys.argv[1];classes,helpers,out=map(lambda x:P(x).resolve(),sys.argv[2:])
assert out.is_dir()
cp=str(classes)+':'+str(helpers)
def run(args,path):
 with path.open('xb') as f:
  subprocess.run([java,'-Xverify:all','-cp',cp,*args],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=120)
run(['MetricLineContract','unit'],out/'unit.log')
assert (out/'unit.log').read_text()=='P121_METRIC_LINE_UNIT exactCases=66 splitNegatives=2 wholePositive=2 delegateWrites=1\n'
run(['MetricLineContract','expected'],out/'expected.log')
run(['MetricLineContract','merged'],out/'merged-regular-descriptor.log')
expected=(out/'expected.log').read_bytes().splitlines(keepends=True)
actual=(out/'merged-regular-descriptor.log').read_bytes().splitlines(keepends=True)
assert len(expected)==1100 and all(l.endswith(b'\n') for l in expected)
prefixes={l.split(b' ',1)[0]+b' ' for l in expected};assert len(prefixes)==11
# Only classify by exact marker; retain actual combined bytes unedited. Require all
# candidate rows including their original beginning/final newline byte exact.
observed=[l for l in actual if any(p in l for p in prefixes)]
assert observed==expected,'concurrent shared descriptor still corrupted metric row or order'
warnings=[int(m[1]) for l in actual if (m:=re.fullmatch(rb'WARNING: P121_CAPTURE_JUL_WARNING_([0-9]{4})\n',l))]
assert warnings==list(range(1100)),'concurrent JUL warning loss/malformed row'
# The old strict parser's actual regex forms, not relaxed/reconstructed values.
for row in observed:
 if b'P121_TICK_SAMPLE ' in row:
  assert re.search(rb'P121_TICK_SAMPLE intervalMs=([\d.]+) tps=([\d.]+) compute=(\d+) active=(\d+) queued=(\d+) atMs=(\d+) heapUsed=(\d+) heapMax=(\d+)',row)
 if b'P121_ACTUAL_LEVEL_CADENCE ' in row:assert re.search(rb'levelTps=([\d.]+) atMs=(\d+)',row)
for label in ('publisher','heartbeat'):
 jar=out/(label+'-metrics-capture-only.jar');core=out/'link-core.jar'
 c=str(classes)+':'+str(jar)+':'+str(core)
 if label=='publisher':c+=':'+str(out/'publisher-link')
 with (out/(label+'-link.log')).open('xb') as f:
  subprocess.run([java,'-Xverify:all','-cp',c,'MetricLineContract','link',str(jar)],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=60)
 assert (out/(label+'-link.log')).read_text().endswith('P121_METRIC_LINE_LINK noServerStarted=true\n')
proof={'scope':'Java regular shared descriptor concurrent JUL test only','unitCases':66,'splitNegatives':2,'actualMetricRows':len(observed),'actualJulWarnings':len(warnings),'observedMetricBytesIdenticalToLegacy':True,'strictRegexUnchanged':True,'actualCandidateLinkNoServer':True,'expectedSHA':H((out/'expected.log').read_bytes()),'mergedSHA':H((out/'merged-regular-descriptor.log').read_bytes()),'nativeRun':False,'nativeActivationAuthorized':False}
(out/'capture-proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
print('P121_METRIC_LINE_REGULAR_CAPTURE',json.dumps(proof,sort_keys=True))
