package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;
public final class FullMetadataRootWitness {
 static String digest(Path root,CowNativeIndex.Open open)throws Exception{
  MessageDigest md=MessageDigest.getInstance("SHA-256");
  try(var out=new DataOutputStream(new DigestOutputStream(OutputStream.nullOutputStream(),md))){
   for(var item:CowNativeIndex.all(root,open).entrySet()){
    var key=item.getKey();var ref=item.getValue();byte[] raw=CowNativeIndex.read(root,ref.sha(),ref.bytes());
    if(raw.length!=ref.bytes())throw new IOException("native root row length");
    CowNativeIndex.rows(raw,key);out.writeUTF(key.family());out.writeInt(key.shard());out.writeLong(raw.length);out.write(raw);
   }
  }
  return HexFormat.of().formatHex(md.digest());
 }
 public static void main(String[] args)throws Exception{
  var policy=NativeScaleWitness.policy();Path logical=Path.of("journal",policy.worldKeySha256()+".pnxterra.wal").toAbsolutePath();
  Path authority=Path.of(logical+".epochs");String receipt=SealedRegionalWal.sha(Path.of(logical+".generation-policy"));
  try(var session=new IncrementalEpoch.Session(authority,NativeScaleWitness.W,receipt,true)){
   var p=session.current();var roots=CompositeEpoch.open(authority,p);
   if(p.sealedFrames()!=6756L||p.projection().nativeState().sequence()!=6756L)throw new IOException("final native root sequence");
   String m=digest(authority.resolve("metadata"),roots.metadata()),l=digest(authority.resolve("locator"),roots.locator());
   System.out.printf("P121_FULL_TAIL_ROOTS seq=%d metadataShards=%d locatorShards=%d metadata=%s locator=%s%n",p.sealedFrames(),p.projection().metadataShards(),p.projection().locatorShards(),m,l);
  }
 }
}
