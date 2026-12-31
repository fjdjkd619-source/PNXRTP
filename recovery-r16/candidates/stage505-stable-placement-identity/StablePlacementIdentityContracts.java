package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;import java.nio.charset.StandardCharsets;import java.security.*;
final class StablePlacementIdentityContracts{
 static String legacy(PlacementKey k)throws Exception{
  String canonical=String.join("\u001f",k.worldKey(),Long.toString(k.worldSeed()),Integer.toString(k.anchor().x()),Integer.toString(k.anchor().z()),k.featureId(),k.structureId(),Integer.toString(k.originX()),Integer.toString(k.originY()),Integer.toString(k.originZ()),Integer.toString(k.rotationQuarterTurns()),Long.toString(k.placementOrdinal()));
  return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(canonical.getBytes(StandardCharsets.UTF_8)));
 }
 public static void main(String[] args)throws Exception{
  String[] text={"world|999|dimension=0","фэнтези","𝔸","x"+(char)0+"y","m"+(char)0xd800,"l"+(char)0xdc00,"a".repeat(4097)};
  var rng=new SplittableRandom(505);long checks=0;
  for(int i=0;i<20000;i++){
   long seed=i%7==0?Long.MIN_VALUE:i%11==0?Long.MAX_VALUE:rng.nextLong();
   long ordinal=i%9==0?0:i%17==0?Long.MAX_VALUE:rng.nextLong(Long.MAX_VALUE);
   int x=i%15==0?Integer.MIN_VALUE:rng.nextInt(),z=i%17==0?Integer.MAX_VALUE:rng.nextInt();
   var k=new PlacementKey(text[i%text.length],seed,new ChunkPos(x,z),text[(i+1)%text.length],text[(i+2)%text.length],rng.nextInt(),rng.nextInt(),rng.nextInt(),i%4,ordinal);
   String expected=legacy(k);
   if(!expected.equals(StablePlacementIdentity.compute(k))||!expected.equals(k.stableId()))throw new AssertionError("placement identity parity "+i);
   checks+=2;
  }
  System.out.printf("P121_PLACEMENT_IDENTITY_CONTRACTS checks=%d%n",checks);
 }
}
