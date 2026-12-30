"""151-profile successor with provenance-pinned pass60 interior improvements."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import compose_quality_pass59_spectacle_courts as previous
import compose_initial_author_overlay as initial
import quality_pass60_guardian_sanctuaries as details
PREVIOUS_COMPOSER_GIT_BLOB="753c9ef61168a7f7cb8788570f0bacd78700ae94"
DETAILS_GIT_BLOB="b94f2e2cb9d3153c2086a189ff6ad8565e5d5039"
ENHANCERS={
 "dragon_oath":("dragon_oath",details.dragon),
 "sleeping_stone_warden":("sleeping_stone_warden",details.warden),
 "starfall_shard_sanctuary":("starfall_shard_sanctuary",details.starfall),
 "ochre_falcon_stair_sanctuary":("ochre_falcon_stair_sanctuary",details.falcon),
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def pinned_source():return previous.pinned_source()
def configure():
 previous.configure()
 require(initial.git_blob_sha1(Path(previous.__file__).read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"pass59 composer pin drift")
 require(initial.git_blob_sha1(Path(details.__file__).read_bytes())==DETAILS_GIT_BLOB,"pass60 overlay pin drift")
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
 chain.append({"pass":60,"prior_composer_path":Path(previous.__file__).relative_to(initial.REPO).as_posix(),
  "prior_composer_git_blob_sha1":PREVIOUS_COMPOSER_GIT_BLOB,
  "overlay_path":Path(details.__file__).relative_to(initial.REPO).as_posix(),
  "overlay_git_blob_sha1":DETAILS_GIT_BLOB,"overlay_profiles":sorted(ENHANCERS),
  "source_profile_manifest_sha256":root.PROFILE_SHA256,"author_loot_registry_sha256":root.REGISTRY_SHA256,
  "meaning":"Four guardian monuments: asymmetrical wing vaults, sculpted face, fractured crystal lookout and rock-cut reliefs; functional chamber routes and exact actor/fluid preservation"})
 manifest["author_geometry_overlay_chain"]=chain
 path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("base","output","proof"):p.add_argument(name,type=Path,nargs="?")
 p.add_argument("--archive",type=Path);p.add_argument("--check-registry",action="store_true");a=p.parse_args()
 if a.check_registry:configure();print("R16_QUALITY_PASS57_PINNED",len(ENHANCERS),"profiles preserved");return
 require(all((a.base,a.output,a.proof)),"base/output/proof required");compose(a.base,a.output,a.proof,a.archive)
if __name__=="__main__":main()
