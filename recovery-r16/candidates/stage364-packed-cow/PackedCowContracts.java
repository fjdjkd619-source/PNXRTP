package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.nio.file.*;import java.nio.channels.*;import java.util.*;
public final class PackedCowContracts{
 static void must(boolean ok,String n){if(!ok)throw new AssertionError(n);}
 static void refused(NativeCompositeWitness.IO op)throws java.io.IOException{NativeCompositeWitness.refuse(op);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])),plain=Files.createDirectory(root.resolve("plain")),packed=Files.createDirectory(root.resolve("packed")),corrupt=Files.createDirectory(root.resolve("corrupt"));
  int n=2000;var bytes=new ArrayList<byte[]>();var hashes=new ArrayList<String>();
  for(int i=0;i<n;i++){byte[] raw=new byte[256+i%1024];new Random(i).nextBytes(raw);bytes.add(raw);}
  long start=System.nanoTime();for(byte[] raw:bytes)hashes.add(CowNativeIndex.publish(plain,raw));double plainMs=(System.nanoTime()-start)/1e6;
  start=System.nanoTime();
  try(var scope=PackedCowObjects.begin()){
   for(int i=0;i<n;i++){must(CowNativeIndex.publish(packed,bytes.get(i)).equals(hashes.get(i)),"content identity");}
   must(Arrays.equals(CowNativeIndex.read(packed,hashes.getFirst(),65536),bytes.getFirst()),"staged read");
   scope.flush();
   must(scope.packs==1&&scope.packedCount==n,"many exact objects packed into one forced file");
  }
  double packMs=(System.nanoTime()-start)/1e6;
  for(int i=0;i<n;i++)must(Arrays.equals(CowNativeIndex.read(packed,hashes.get(i),65536),CowNativeIndex.read(plain,hashes.get(i),65536)),"complete original object equality");
  Path file;try(var files=Files.list(packed.resolve("packed"))){file=files.findFirst().orElseThrow();}
  // Corrupt one selected packed object's data, then restore; its authoritative
  // digest must fail closed independently of its locator.
  byte[] all=Files.readAllBytes(file);var h=ByteBuffer.wrap(all);int count=h.getInt(8),refBytes=h.getInt(12),dataStart=20+refBytes+4,found=-1;
  byte[] wanted=HexFormat.of().parseHex(hashes.getFirst());
  for(int i=0;i<count;i++){int at=20+i*40;if(Arrays.equals(Arrays.copyOfRange(all,at,at+32),wanted)){found=dataStart+h.getInt(at+32);break;}}
  must(found>=0,"selected packed index");final int pos=found;byte original=all[pos];
  try(var ch=FileChannel.open(file,StandardOpenOption.WRITE)){ch.write(ByteBuffer.wrap(new byte[]{(byte)(original^1)}),pos);ch.force(true);}
  try{refused(()->CowNativeIndex.read(packed,hashes.getFirst(),65536));}
  finally{try(var ch=FileChannel.open(file,StandardOpenOption.WRITE)){ch.write(ByteBuffer.wrap(new byte[]{original}),pos);ch.force(true);}}
  must(Arrays.equals(CowNativeIndex.read(packed,hashes.getFirst(),65536),bytes.getFirst()),"restored object exact");
  Files.createDirectory(corrupt.resolve("packed"));Path bad=corrupt.resolve("packed").resolve(file.getFileName());all[20]^=1;Files.write(bad,all,StandardOpenOption.CREATE_NEW);
  refused(()->CowNativeIndex.read(corrupt,hashes.getFirst(),65536));
  System.out.printf(Locale.ROOT,"PACKED_COW_CONTRACT_PASS exactObjects=%d plainMs=%.3f packedMs=%.3f oneForcedPack=true dataCorruptionRejected=true indexCorruptionRejected=true%n",n,plainMs,packMs);
 }
}
