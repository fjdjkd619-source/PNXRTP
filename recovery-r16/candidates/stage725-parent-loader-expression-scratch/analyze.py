from pathlib import Path
import hashlib,json,subprocess,sys
root=Path(sys.argv[1]);out=Path('stage711-output')
r=json.loads((out/'stage711b-identity-proof.json').read_text())
assert r['certificateInverseExact'] and r['oldAddonTree']=='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e' and r['newAddonTree']=='93e27da44da5bca047e7ab1b4323f8670b2ed62bfe9f0fa632f4c108b1bef982'
assert len(r['oldFiles'])==len(r['newFiles'])==37 and set(r['oldFiles'])==set(r['newFiles'])
assert [n for n in r['oldFiles'] if r['oldFiles'][n]!=r['newFiles'][n]]==['Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar']
assert hashlib.sha256((out/'PNX-Terra-Stage711b-CLOUD-TEST-ONLY.jar').read_bytes()).hexdigest()==r['newAdapter']
assert r['candidateAddonSha']=='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'
assert (out/'stage711b-contract.log').read_text().strip()=='P121_STAGE711B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false'
overlay=json.loads((out/'stage725-overlay-proof.json').read_text())
assert overlay['sourceAdapter']==r['newAdapter']=='2c4e62fb0a5560b2c52032ec3fc07c6ebb9b7714fdeac11396445f821fe09ce0'
assert overlay['unchangedNoiseAddon']==r['candidateAddonSha']
assert overlay['certificate']==r['newCert']=='d5154135122e9f378215ebcf8d12d3c33165eee9ba4f1b03a66c269a4bf098af'
assert overlay['modifiedClasses']==['com/dfsek/paralithic/util/DynamicClassLoader.class'] and len(overlay['newHelpers'])==5
assert hashlib.sha256((out/'PNX-Terra-Stage725-CLOUD-TEST-ONLY.jar').read_bytes()).hexdigest()==overlay['newAdapter']
assert (out/'stage725-certificate-contract.log').read_text().strip()=='P121_STAGE711B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false'
origin=json.loads((out/'stage725-native-prior-origin.json').read_text())
assert origin['run']==53209371099 and set(origin['origins'])=={'off','on'}
for arm in ('off','on'):
    d=json.loads((root/arm/'driver.json').read_text())
    assert d['adapter']==overlay['newAdapter'] and d['noiseAddon']==r['candidateAddonSha'] and d['seed']==origin['seed']
    expect='P121_STAGE725_PARENT_SCOPE mode='+str(arm=='on').lower()+' noiseChild=true helperParent=true exactClass=true eligible=5 used='+('5' if arm=='on' else '0')
    assert (root/f'parent-scope-{arm}.log').read_text().splitlines().count(expect)==1
# Keep the entire original analysis and all fixed/actual/cold proof gates.
result=subprocess.run([sys.executable,'recovery-r16/candidates/stage711-proven-expression-scratch-pair/analyze.py',str(root)])
proof=root/'stage711-paired-proof.json'
if proof.is_file():
    report=json.loads(proof.read_text())
    report['scope']='cloud-only exact Stage703b core, Stage725 parent-only loader method and identical relocated verifier; isolated Stage711b certificate and addon unchanged, original fixed native gates'
    report['certificateIdentity']=r
    report['stage725ParentOverlay']=overlay
    report['previousNativeOrigin']=origin
    (root/'stage725-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
sys.exit(result.returncode)
