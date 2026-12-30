#!/usr/bin/env python3
"""151-profile successor with source-pinned pass27 elevation repairs."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import compose_quality_pass26_signature_architecture as previous
import compose_initial_author_overlay as initial
import quality_pass27_ice_serpent_main_elevations as details
PREVIOUS_COMPOSER_GIT_BLOB="aed9ab0b2eca9c3c1a0dd07f9c506d12b9325add"
DETAILS_GIT_BLOB = "a5e1a9f9f7eac64ae12fc09c16b408755c09ac98"
ENHANCERS={"winters_crown_ice_palace":("winters_crown_ice_palace",details.winter),"serpentcoil_canal_citadel":("serpentcoil_canal_citadel",details.serpent)}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def configure():
 previous.configure();require(initial.git_blob_sha1(Path(previous.__file__).read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"pass26 composer pin drift");require(initial.git_blob_sha1(Path(details.__file__).read_bytes())==DETAILS_GIT_BLOB,"pass27 overlay pin drift")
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
 chain.append({"pass":27,"prior_composer_path":Path(previous.__file__).relative_to(initial.REPO).as_posix(),"prior_composer_git_blob_sha1":PREVIOUS_COMPOSER_GIT_BLOB,"overlay_path":Path(details.__file__).relative_to(initial.REPO).as_posix(),"overlay_git_blob_sha1":DETAILS_GIT_BLOB,"overlay_profiles":sorted(ENHANCERS),"source_profile_manifest_sha256":previous.previous.previous.previous.previous.previous.PROFILE_SHA256,"author_loot_registry_sha256":previous.previous.previous.previous.previous.previous.previous.REGISTRY_SHA256,"meaning":"further focused main-elevation detailing over separately pinned prior geometry; immutable source modules unchanged"})
 manifest["author_geometry_overlay_chain"]=chain;path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return result
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check-registry",action="store_true")
 for name in ("base","output","proof"):p.add_argument(name,type=Path,nargs="?")
 p.add_argument("--archive",type=Path);a=p.parse_args();configure()
 if a.check_registry:print("R16_QUALITY_PASS27_PINNED",len(ENHANCERS),"profiles preserved");return
 require(all((a.base,a.output,a.proof)),"base/output/proof required");compose(a.base,a.output,a.proof,a.archive)
if __name__=="__main__":main()
