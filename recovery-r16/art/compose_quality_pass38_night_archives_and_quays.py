"""151-profile successor with source-pinned pass38 archive and quay rooms."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import compose_quality_pass37_reef_garden_and_guilds as previous
import compose_initial_author_overlay as initial
import quality_pass38_night_archives_and_quays as details
PREVIOUS_COMPOSER_GIT_BLOB="e4acb8d5e4a1ab221d2534f7846065a844b8633a"
DETAILS_GIT_BLOB="fa0bcdec157100ab03b7ca204450655de4f78fbb"
ENHANCERS={
 "mistfen_stilt_hamlet":("mistfen_hamlet",details.mistfen),
 "eclipse_necropolis":("eclipse_necropolis",details.eclipse),
 "diksam_windglass_beacon":("diksam_windglass_beacon",details.diksam),
 "mariners_gable_canal_exchange":("mariners_gable_canal_exchange",details.mariners),
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def configure():
 previous.configure();require(initial.git_blob_sha1(Path(previous.__file__).read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"pass37 composer pin drift")
 require(initial.git_blob_sha1(Path(details.__file__).read_bytes())==DETAILS_GIT_BLOB,"pass38 overlay pin drift")
 original=initial.load_module
 def load_module(source:Path,key:str):
  module=original(source,key)
  if key in ENHANCERS:
   name,enhance=ENHANCERS[key];base=getattr(module,name)
   def successor(*args,**kwargs):
    voxels=base(*args,**kwargs);enhance(voxels);return voxels
   setattr(module,name,successor)
  return module
 initial.load_module=load_module;return initial
def compose(base:Path,output:Path,proof:Path,archive:Path|None=None):
 c=configure();result=c.compose(base,output,proof,archive);path=proof.resolve()/"manifest.json";manifest=json.loads(path.read_text(encoding="utf-8"));chain=manifest.get("author_geometry_overlay_chain",[])
 if isinstance(chain,dict):chain=[chain]
 chain.append({"pass":38,"prior_composer_path":Path(previous.__file__).relative_to(initial.REPO).as_posix(),"prior_composer_git_blob_sha1":PREVIOUS_COMPOSER_GIT_BLOB,
  "overlay_path":Path(details.__file__).relative_to(initial.REPO).as_posix(),"overlay_git_blob_sha1":DETAILS_GIT_BLOB,"overlay_profiles":sorted(ENHANCERS),
  "source_profile_manifest_sha256":previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.PROFILE_SHA256,
  "author_loot_registry_sha256":previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.previous.REGISTRY_SHA256,
  "meaning":"distinct marsh market and stilt boatwright details, funerary north-nave memorial alcoves and calendar relief, charting workstations and meridian markers, and paired canal-side freight cranes/manifests; original loot and placement declarations unchanged"})
 manifest["author_geometry_overlay_chain"]=chain;path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("base","output","proof"):p.add_argument(name,type=Path,nargs="?")
 p.add_argument("--archive",type=Path);p.add_argument("--check-registry",action="store_true");a=p.parse_args()
 if a.check_registry:
  configure();print("R16_QUALITY_PASS38_PINNED",len(ENHANCERS),"profiles preserved");return
 require(all((a.base,a.output,a.proof)),"base/output/proof required");compose(a.base,a.output,a.proof,a.archive)
if __name__=="__main__":main()
