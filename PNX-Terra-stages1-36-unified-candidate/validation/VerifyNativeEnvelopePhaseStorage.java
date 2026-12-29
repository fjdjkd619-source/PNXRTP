package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Independent stopped native DB comparison on fresh copies. Every known
 * held-member physical key, both queues, actor digest, and all extra metadata
 * except the explicitly expected phase field must remain byte-identical. */
public final class VerifyNativeEnvelopePhaseStorage {
 static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
 static void copy(Path source,Path dest)throws IOException{
  source=source.toRealPath();must(!dest.toAbsolutePath().normalize().startsWith(source)&&!Files.exists(dest),"new copy outside stopped source required");
  Files.createDirectory(dest);try(var stream=Files.list(source)){for(var p:stream.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unsupported DB path");Files.copy(p,dest.resolve(p.getFileName()));}}
 }
 static NbtMap nbt(byte[] raw)throws IOException{
  must(raw!=null&&raw.length>0&&raw.length<=1024*1024,"raw metadata missing or oversized");
  try(var input=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(input)){Object result=reader.readTag();must(result instanceof NbtMap&&input.available()==0,"invalid raw metadata");return (NbtMap)result;}
 }
 static NbtMap withoutPhase(NbtMap m){var builder=m.toBuilder();builder.remove(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY);return builder.build();}
 static Options options(){return new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW);}
 public static void main(String[] args)throws Exception{
  if(args.length!=4)throw new IllegalArgumentException("stopped PENDING db, stopped RUNNING db, new copy directory, independent receipt TSV");
  var out=Path.of(args[2]);Files.createDirectory(out);var aPath=out.resolve("pending");var bPath=out.resolve("running");copy(Path.of(args[0]),aPath);copy(Path.of(args[1]),bPath);
  var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(Path.of(args[3])).getFirst());
  var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
  var pending=GenerationEnvelopePhaseReceipt.pending(hold);var running=pending.begin();
  must(hold.owners().size()==12&&hold.effectOwners().size()==4,"wrong fixture envelope");
  int checked=0,present=0;
  try(DB a=new Iq80DBFactory().open(aPath.toFile(),options());DB b=new Iq80DBFactory().open(bPath.toFile(),options());var as=a.getSnapshot();var bs=b.getSnapshot()){
   var ar=new ReadOptions().verifyChecksums(true).snapshot(as);var br=new ReadOptions().verifyChecksums(true).snapshot(bs);
   for(var p:hold.owners()){
    int x=p.x(),z=p.z();var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
    var old=nbt(a.get(meta,ar));var now=nbt(b.get(meta,br));
    must(old.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&now.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
      &&old.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&now.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
      &&old.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(pending.encode())&&now.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(running.encode()),"wrong raw common phase/hold "+p);
    must(withoutPhase(old).equals(withoutPhase(now)),"unrelated raw metadata changed "+p);
    var keys=new ArrayList<byte[]>();
    for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
    for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));
    keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
    for(var key:keys){
      byte[] before=a.get(key,ar),after=b.get(key,br);must(Arrays.equals(before,after),"nonmetadata native key changed "+p+" "+HexFormat.of().formatHex(key));checked++;if(before!=null)present++;
    }
   }
  }
  System.out.printf("RAW_NATIVE_ENVELOPE_PHASE_TRANSITION_PASS pending12 running12 unchangedKnownKeys=%d present=%d onlyPhaseMetadataChanged%n",checked,present);
 }
}
