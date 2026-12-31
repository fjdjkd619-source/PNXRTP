package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
final class SelectedPackedScratchContracts{
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest();
  var s=SelectedPackedScratch.borrow(4096);if(s==null)throw new AssertionError("scratch not admitted");byte[] identity=s.raw;Arrays.fill(identity,(byte)13);s.close();
  var t=SelectedPackedScratch.borrow(4096);if(t==null||t.raw!=identity||!t.reused)throw new AssertionError("exact size reuse");for(byte b:t.raw)if(b!=0)throw new AssertionError("old data");
  var list=new ArrayList<SelectedPackedScratch.Slot>();for(int i=0;i<15;i++){var a=SelectedPackedScratch.borrow(1024+i);if(a==null)throw new AssertionError("slot");list.add(a);}
  if(SelectedPackedScratch.borrow(4096)!=null||SelectedPackedScratch.allocated()!=16)throw new AssertionError("maximum allocated");
  SelectedPackedScratch.clearIdle();for(var a:list)a.close();t.close();
  if(SelectedPackedScratch.allocated()!=0||JournalHeapBudget.reservedBytesForTest()!=before)throw new AssertionError("retired retained lease");
  System.out.println("P121_SELECTED_PACKED_SCRATCH_CONTRACT reuse=true peak16=true zeroed=true leaseClose=true");
 }
}
