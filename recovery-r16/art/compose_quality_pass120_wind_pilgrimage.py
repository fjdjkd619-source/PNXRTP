"""151-profile successor with provenance-pinned pass71 interior improvements."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import compose_quality_pass119_ruins_trials as previous
import compose_initial_author_overlay as initial
import quality_pass120_wind_pilgrimage as details
PREVIOUS_COMPOSER_GIT_BLOB="fd397a34c8a8738a6820e95a0474aa78fd395340"
DETAILS_GIT_BLOB="65f66f10fdfd2fabfb7c239d82ba69c768661675"
ENHANCERS={
 "diksam_windglass_beacon":("diksam_windglass_beacon",details.diksam),
 "thornveil_courier_aerie":("courier_aerie",details.thornveil),
 "zephyrglass_sky_cloister":("zephyrglass_cloister",details.zephyrglass),
 "sunscar_pilgrimage":("sunscar_pilgrimage",details.sunscar),
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def pinned_source():return previous.pinned_source()
def configure():
 previous.configure()
 require(initial.git_blob_sha1(Path(previous.__file__).read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"pass119 composer pin drift")
 require(initial.git_blob_sha1(Path(details.__file__).read_bytes())==DETAILS_GIT_BLOB,"pass120 overlay pin drift")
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
 c=configure();result=c.compose(base,output,proof,archive)
 path=proof.resolve()/"manifest.json";manifest=json.loads(path.read_text(encoding="utf-8"));chain=manifest.get("author_geometry_overlay_chain",[])
 if isinstance(chain,dict):chain=[chain]
 root=pinned_source()
 chain.append({"pass":120,"prior_composer_path":Path(previous.__file__).relative_to(initial.REPO).as_posix(),
  "prior_composer_git_blob_sha1":PREVIOUS_COMPOSER_GIT_BLOB,
  "overlay_path":Path(details.__file__).relative_to(initial.REPO).as_posix(),
  "overlay_git_blob_sha1":DETAILS_GIT_BLOB,"overlay_profiles":sorted(ENHANCERS),
  "source_profile_manifest_sha256":root.PROFILE_SHA256,"author_loot_registry_sha256":root.REGISTRY_SHA256,
  "meaning":"Diksam navigation sky balcony, Thornveil dispatch lookout, Zephyrglass star terrace and Sunscar audience loggia, exact source and loot identity"})
 manifest["author_geometry_overlay_chain"]=chain
 path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("base","output","proof"):p.add_argument(name,type=Path,nargs="?")
 p.add_argument("--archive",type=Path);p.add_argument("--check-registry",action="store_true");a=p.parse_args()
 if a.check_registry:configure();print("R16_QUALITY_PASS120_PINNED",len(ENHANCERS),"profiles preserved");return
 require(all((a.base,a.output,a.proof)),"base/output/proof required");compose(a.base,a.output,a.proof,a.archive)
if __name__=="__main__":main()
