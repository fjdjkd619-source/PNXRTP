package org.powernukkitx.terra.crosschunk.finalize;
public final class OwnerPersistenceContract779 {
 static void req(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  req(OwnerPersistence779.begin(true)==null);
  var a=OwnerPersistence779.begin(false);
  if(!OwnerPersistence779.ENABLED){
    req(a==null);OwnerPersistence779.coordinatorEntry();OwnerPersistence779.finish(a,false);
    System.out.println("P121_STAGE779_CONTRACT OFF exact no selected sample");return;
  }
  req(a!=null);
  OwnerPersistence779.coordinatorEntry();OwnerPersistence779.save();OwnerPersistence779.entity();
  OwnerPersistence779.blockEntity();OwnerPersistence779.physics();OwnerPersistence779.ack();
  OwnerPersistence779.ackReturned();OwnerPersistence779.returnAck();OwnerPersistence779.finish(a,true);
  req(a.ret==2&&a.phase==8&&!a.bad);
  a=OwnerPersistence779.begin(false);OwnerPersistence779.coordinatorEntry();OwnerPersistence779.returnEarly();
  OwnerPersistence779.finish(a,true);req(a.ret==1&&a.phase==8&&!a.bad);
  a=OwnerPersistence779.begin(false);OwnerPersistence779.coordinatorEntry();OwnerPersistence779.save();
  OwnerPersistence779.finish(a,false);req(a.ret==0&&a.phase==2&&!a.bad);
  a=OwnerPersistence779.begin(false);OwnerPersistence779.ack();OwnerPersistence779.finish(a,false);req(a.bad);
  final boolean[] other={true};
  Thread t=new Thread(()->other[0]=OwnerPersistence779.begin(false)!=null,"non-owner-contract");
  t.start();t.join();req(!other[0]);
  System.out.println("P121_STAGE779_CONTRACT ON synthetic normal/early/failure/invalid/nonowner exact");
 }
}
