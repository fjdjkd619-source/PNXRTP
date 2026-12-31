package org.powernukkitx.terra.crosschunk.bounds;
/** Inclusive horizontal write bound, relative to the certified root origin.
 * Outer FeatureGenerationStage calls Rotation.NONE; the existing profile
 * includes transitive nested writes/rotations. Unknown/dynamic roots retain
 * their independently certified symmetric fallback bound. */
record GridSourceBounds(int minX,int minZ,int maxX,int maxZ) {
 GridSourceBounds{if(minX>maxX||minZ>maxZ)throw new IllegalArgumentException("inverted horizontal proof");}
 static GridSourceBounds square(int r){if(r<0||r>128)throw new IllegalArgumentException("reach");return new GridSourceBounds(-r,-r,r,r);}
 static GridSourceBounds from(Bounds3i b,int r){
  var result=new GridSourceBounds(b.minX(),b.minZ(),b.maxX(),b.maxZ());
  if(!square(r).contains(result))throw new IllegalArgumentException("profile outside conservative reach");
  return result;
 }
 boolean contains(GridSourceBounds b){return minX<=b.minX&&minZ<=b.minZ&&maxX>=b.maxX&&maxZ>=b.maxZ;}
 GridSourceBounds union(GridSourceBounds b){return new GridSourceBounds(Math.min(minX,b.minX),Math.min(minZ,b.minZ),Math.max(maxX,b.maxX),Math.max(maxZ,b.maxZ));}
 long minOriginX(long targetX){return Math.subtractExact(targetX,maxX);}
 long minOriginZ(long targetZ){return Math.subtractExact(targetZ,maxZ);}
 long maxOriginX(long targetX){return Math.subtractExact(Math.addExact(targetX,15),minX);}
 long maxOriginZ(long targetZ){return Math.subtractExact(Math.addExact(targetZ,15),minZ);}
}
