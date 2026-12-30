"""151-profile successor with source-pinned pass30 functional interior details."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import compose_quality_pass29_landmark_interiors as previous
import compose_initial_author_overlay as initial
import quality_pass30_civic_and_sacred_interiors as details
PREVIOUS_COMPOSER_GIT_BLOB="0cf1a0f37d66dc4a2c5800447128db0a5710e4e5"
DETAILS_GIT_BLOB="bc8c49dab8536dabd4dd6ff529fb9c98b1ffcf9a"
ENHANCERS={
 "pearlward_sunken_observatory":("pearlward_sunken_observatory",details.pearlward),
 "morrowveil_labyrinth_castle":("morrowveil_labyrinth_castle",details.morrowveil),
 "cypress_nine_tier_pagoda":("cypress_nine_tier_pagoda",details.cypress),
 "thornveil_courier_aerie":("courier_aerie",details.thornveil),
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def configure():
 previous.configure();require(initial.git_blob_sha1(Path(previous.__file__).read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"pass29 composer pin drift")
 require(initial.git_blob_sha1(Path(details.__file__).read_bytes())==DETAILS_GIT_BLOB,"pass30 overlay pin drift")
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
 chain.append({"pass":30,"prior_composer_path":Path(previous.__file__).relative_to(initial.REPO).as_posix(),"prior_composer_git_blob_sha1":PREVIOUS_COMPOSER_GIT_BLOB,
  "overlay_path":Path(details.__file__).relative_to(initial.REPO).as_posix(),"overlay_git_blob_sha1":DETAILS_GIT_BLOB,"overlay_profiles":sorted(ENHANCERS),
  "source_profile_manifest_sha256":previous.previous.previous.previous.previous.previous.previous.previous.previous.PROFILE_SHA256,
  "author_loot_registry_sha256":previous.previous.previous.previous.previous.previous.previous.previous.previous.REGISTRY_SHA256,
  "meaning":"distinct lived-in observatory, castle great hall, pagoda galleries and courier office; immutable source blobs and loot registry unchanged"})
 manifest["author_geometry_overlay_chain"]=chain;path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("base","output","proof"):p.add_argument(name,type=Path,nargs="?")
 p.add_argument("--archive",type=Path);p.add_argument("--check-registry",action="store_true");a=p.parse_args();configure()
 if a.check_registry:print("R16_QUALITY_PASS30_PINNED",len(ENHANCERS),"profiles preserved");return
 require(all((a.base,a.output,a.proof)),"base/output/proof required");compose(a.base,a.output,a.proof,a.archive)
if __name__=="__main__":main()
