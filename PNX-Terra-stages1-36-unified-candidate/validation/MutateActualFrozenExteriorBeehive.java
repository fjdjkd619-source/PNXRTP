package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
/** Sensitivity control only: mutate one field on a NEW stopped fixture DB copy;
 * no source WAL, receipt metadata, or real world changed. */
public final class MutateActualFrozenExteriorBeehive {
 public static void main(String[] args)throws Exception{
  if(args.length!=3)throw new IllegalArgumentException("stopped actual held DB, new copy, exact PENDING TSV");
  var source=Path.of(args[0]);var out=Path.of(args[1]);var r=Files.readAllLines(Path.of(args[2])).stream().skip(1).map(l->l.split("\\t",-1)).filter(t->t.length==12&&!t[11].equals("-")).toList();
  if(r.size()!=1)throw new IOException("expected sole frozen exterior actor");var row=r.getFirst();int x=Integer.parseInt(row[0]),z=Integer.parseInt(row[1]);
  VerifyNativeEnvelopePhaseStorage.copy(source,out);
  try(DB db=new Iq80DBFactory().open(out.toFile(),VerifyNativeEnvelopePhaseStorage.options())){
   var key=LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z);var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);byte[] before=db.get(key),receipt=db.get(meta);
   if(before==null||receipt==null||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(before)).equals(row[11]))throw new IOException("unexpected frozen original actor");
   var tag=PnxBlockEntityNbtCodec.decode(before);if(!tag.getString("id").equals("Beehive"))throw new IOException("wrong actor id");
   byte prior=tag.getByte("ShouldSpawnBees");if(prior!=0&&prior!=1)throw new IOException("unexpected source native flag");tag.putByte("ShouldSpawnBees",(byte)(1-prior));
   byte[] after=PnxBlockEntityNbtCodec.encode(tag);if(Arrays.equals(before,after))throw new IOException("negative control did not change actor");
   db.put(key,after,new WriteOptions().sync(true));if(!Arrays.equals(receipt,db.get(meta))||!Arrays.equals(after,db.get(key)))throw new IOException("unrelated metadata/actor mutation mismatch");
   System.out.printf("ACTUAL_FROZEN_BEEHIVE_NEGATIVE chunk=%d,%d native ShouldSpawnBees %d->%d receipt byte-identical%n",x,z,prior,1-prior);
  }
 }
}
