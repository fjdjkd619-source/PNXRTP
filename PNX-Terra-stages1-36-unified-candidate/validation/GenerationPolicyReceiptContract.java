package org.powernukkitx.terra.crosschunk.identity;
import java.io.IOException;
import java.nio.file.*;
import java.util.Arrays;

public final class GenerationPolicyReceiptContract {
 interface Attempt{void run()throws IOException;}
 private static void denied(Attempt a)throws IOException{try{a.run();}catch(IOException expected){return;}throw new AssertionError("policy refusal not enforced");}
 private static GenerationPolicyReceipt.Identity id(String world,String pack){return new GenerationPolicyReceipt.Identity(world.repeat(64),pack.repeat(64),"2".repeat(64),"3".repeat(64),"4".repeat(64));}
 private static Path wal(Path dir,String h){return dir.resolve(h.repeat(64)+".pnxterra.wal");}
 public static void main(String[] args)throws Exception{
  if(args.length!=1)throw new IllegalArgumentException("disposable new directory");
  Path root=Files.createDirectory(Path.of(args[0]));var a=id("a","5");var b=id("a","6");Path w=wal(root,"a");
  denied(()->GenerationPolicyReceipt.bind(w,a,false));
  denied(()->GenerationPolicyReceipt.bind(w,id("f","5"),true));
  try(var stream=Files.list(root)){if(stream.count()!=0)throw new AssertionError("old/unproven world was mutated");}
  if(GenerationPolicyReceipt.bind(w,a,true)!=GenerationPolicyReceipt.Result.CREATED)throw new AssertionError("new receipt did not create");
  Path receipt=w.resolveSibling(w.getFileName()+".generation-policy");byte[] bytes=Files.readAllBytes(receipt);
  Files.writeString(w,"authoritative existing WAL");
  if(GenerationPolicyReceipt.bind(w,a,false)!=GenerationPolicyReceipt.Result.REOPENED)throw new AssertionError("bound reopen");
  denied(()->GenerationPolicyReceipt.bind(w,b,true));if(!Arrays.equals(bytes,Files.readAllBytes(receipt)))throw new AssertionError("receipt overwritten");
  Path old=wal(root,"b");Files.writeString(old,"old WAL");denied(()->GenerationPolicyReceipt.bind(old,id("b","5"),true));
  if(Files.exists(old.resolveSibling(old.getFileName()+".generation-policy")))throw new AssertionError("unbound old WAL got receipt");
  Path torn=wal(root,"c"),tornReceipt=torn.resolveSibling(torn.getFileName()+".generation-policy");Files.writeString(tornReceipt,"torn");denied(()->GenerationPolicyReceipt.bind(torn,id("c","5"),true));
  Path link=wal(root,"d");Files.createSymbolicLink(link.resolveSibling(link.getFileName()+".generation-policy"),receipt);denied(()->GenerationPolicyReceipt.bind(link,id("d","5"),true));
  Path raced=wal(root,"e");var gate=new java.util.concurrent.CountDownLatch(1);
  try(var workers=java.util.concurrent.Executors.newFixedThreadPool(2)){
   var ra=workers.submit(()->{gate.await();try{GenerationPolicyReceipt.bind(raced,id("e","5"),true);return 1;}catch(IOException denied){return 0;}});
   var rb=workers.submit(()->{gate.await();try{GenerationPolicyReceipt.bind(raced,id("e","6"),true);return 1;}catch(IOException denied){return 0;}});
   gate.countDown();
   if(ra.get()+rb.get()!=1)throw new AssertionError("competing identities did not resolve atomically");
  }catch(InterruptedException|java.util.concurrent.ExecutionException failure){throw new AssertionError(failure);}
  try(var stream=Files.list(root)){if(stream.anyMatch(p->p.getFileName().toString().endsWith(".pending")))throw new AssertionError("temp receipt leak");}
  System.out.println("GENERATION_POLICY_RECEIPT_PASS new durable sidecar, exact reopen, changed pack/foreign filename/old WAL/unproven world/torn/symlink rejected, competing identities exactly one winner; no production wiring");
 }
}
