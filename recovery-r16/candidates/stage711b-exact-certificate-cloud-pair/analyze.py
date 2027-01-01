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
for arm in ('off','on'):
    d=json.loads((root/arm/'driver.json').read_text())
    assert d['adapter']==r['newAdapter'] and d['noiseAddon']==r['candidateAddonSha']
# Keep the entire original analysis and all fixed/actual/cold proof gates.
result=subprocess.run([sys.executable,'recovery-r16/candidates/stage711-proven-expression-scratch-pair/analyze.py',str(root)])
proof=root/'stage711-paired-proof.json'
if proof.is_file():
    report=json.loads(proof.read_text())
    report['scope']='cloud-only exact Stage703b core and isolated Stage711b certificate adapter; unchanged Stage711 scratch candidate addon; fixed native parity and actual nested scratch witness only; no Nexuz/movement/release claim'
    report['certificateIdentity']=r
    (root/'stage711b-paired-proof.json').write_text(json.dumps(report,indent=2)+'\n')
sys.exit(result.returncode)
