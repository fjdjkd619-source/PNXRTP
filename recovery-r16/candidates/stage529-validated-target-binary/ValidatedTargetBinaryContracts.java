package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
import java.nio.ByteBuffer;
import java.io.IOException;
public final class ValidatedTargetBinaryContracts {
 static void yes(boolean b){if(!b)throw new AssertionError("validated target plan");}
 static String key(String family,String k){return family+"#"+k;}
 static void expectFailure(JournalTargetIndex idx,String id,ChunkPos target)throws Exception{
  try{idx.plan(id,Set.of(target));throw new AssertionError("corrupt page accepted");}catch(IOException expected){}
 }
 public static void main(String[] argv)throws Exception{
  var rows=new HashMap<String,byte[]>();var idx=new JournalTargetIndex((f,k)->rows.get(key(f,k)));
  var a=new ChunkPos(-4,12);var b=new ChunkPos(7,-19);var targets=Set.of(a,b);
  Random r=new Random(529);var ids=new ArrayList<String>();int checks=0;
  for(int i=0;i<2700;i++){
   byte[] bytes=new byte[32];r.nextBytes(bytes);bytes[0]=(byte)((bytes[0]&15)|0xa0);
   String id= i>0&&i%9==0?ids.get(r.nextInt(ids.size())):HexFormat.of().formatHex(bytes);ids.add(id);
   var expected=new HashMap<String,byte[]>();var originals=new HashMap<String,byte[]>();
   for(ChunkPos pos:targets){
    String page=key("target-pages",pos.x()+":"+pos.z()+"/a");
    byte[] old=rows.get(page);if(old!=null)originals.put(page,old.clone());
    expected.put(page,PlacementJournal.insertTargetId(old,id));
   }
   var planned=idx.plan(id,targets);
   for(var e:originals.entrySet())yes(Arrays.equals(e.getValue(),rows.get(e.getKey())));
   int changed=0;
   for(var m:planned){
    String k=key(m.family(),m.key());byte[] v=m.value();
    if(m.family().equals("target-pages")){yes(expected.get(k)!=null&&Arrays.equals(expected.get(k),v));changed++;checks++;}
    rows.put(k,v);
   }
   yes(changed==expected.values().stream().filter(Objects::nonNull).count());
  }
  String page=key("target-pages","-4:12/a");byte[] good=rows.get(page);yes(good.length>68);
  var broken=good.clone();byte[] first=Arrays.copyOfRange(broken,4,36);System.arraycopy(broken,36,broken,4,32);System.arraycopy(first,0,broken,36,32);rows.put(page,broken);
  expectFailure(idx,ids.get(0),a);
  broken=good.clone();broken[4]=(byte)((broken[4]&15)|0x90);rows.put(page,broken);expectFailure(idx,ids.get(0),a);
  broken=good.clone();ByteBuffer.wrap(broken).putInt(7);rows.put(page,broken);expectFailure(idx,ids.get(0),a);
  rows.put(page,good);yes(idx.plan(ids.get(0),Set.of(a)).isEmpty());
  byte[] v={1,2,3};yes(JournalTargetIndex.groupPendingRow(v)==v);
  System.out.printf("P121_TARGET_BINARY_CONTRACTS PASS exact=%d duplicates, no old-row mutation, wrong page/order/header refusal%n",checks);
 }
}
