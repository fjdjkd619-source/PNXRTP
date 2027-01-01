import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Reuse the successful Stage679 canonical merger, never overlay a recompiled unrelated member. */
public final class GuardComposition implements Opcodes {
 static final String LEVEL="org/powernukkitx/level/Level.class",LEAVES="org/powernukkitx/block/BlockLeaves.class";
 static final String TICK="tickAndAdjustTickRate(I)V",UPDATE="onUpdate(I)I";
 static final String TRY="trySendChunk(Lorg/powernukkitx/level/format/Chunk;Lorg/powernukkitx/Player;)Z",PROCESS="processChunkRequest()V";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException("Stage680 "+m);}
 static void equal(byte[] a,byte[] b,String m){need(Arrays.equals(a,b),m);}
 static byte[] read(ZipFile jar,String n)throws Exception{return ExactClassComposition.read(jar,n);}
 static String sha(byte[] b)throws Exception{return ExactClassComposition.sha(b);}
 static void pin(byte[] b,String h,String m)throws Exception{need(sha(b).equals(h),m+" "+sha(b));}
 static void only(byte[] old,byte[] neo,Set<String> methods,String m){
  need(ExactClassComposition.changed(old,neo).equals(methods),m+" changed method set");
  equal(ExactClassComposition.canonical(old,methods,0),ExactClassComposition.canonical(neo,methods,0),m+" non-target full class");
 }
 static void exactBody(byte[] donor,byte[] merged,String k){
  equal(ExactClassComposition.images(donor).get(k),ExactClassComposition.images(merged).get(k),"donor method image "+k);
 }
 static void callAnchor(byte[] in,String method,String expectedOwner,String called,String desc,int opcode){
  int[] count={0};
  new ClassReader(in).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    if(!(n+d).equals(method))return null;
    return new MethodVisitor(ASM9){
     @Override public void visitMethodInsn(int op,String o,String m,String d,boolean itf){
      if(o.equals(expectedOwner)&&m.equals(called)&&d.equals(desc)){need(op==opcode&&!itf,"guard opcode");count[0]++;}
     }
    };
   }
  },0);
  need(count[0]==1,"guard callsite "+method+" "+called+" count="+count[0]);
 }
 public static void main(String[] args)throws Exception{
  need(args.length==5,"frozen core, Stage679 core, tick donor dir, leaf donor dir, output dir");
  pin(Files.readAllBytes(Path.of(args[0])),"0d0049bd76811b4491a86db4740227f48ca1309b8ed37294bfa732698fd6651f","frozen JAR");
  try(var original=new ZipFile(args[0]);var assembled=new ZipFile(args[1])){
   byte[] frozenLevel=read(original,LEVEL),level=read(assembled,LEVEL);
   pin(frozenLevel,"42647ecdd19e882520c619e3a428f1c35561fde37b74c296d271ec777a5e295d","frozen Level");
   pin(level,"96a92eda3a71c7428dab3384ccb2626bdb99df7001e2133ffb474f75b68e10dc","successful Stage679 Level");
   only(frozenLevel,level,Set.of(TRY,PROCESS),"Stage674 delivery");
   byte[] tick=Files.readAllBytes(Path.of(args[2],LEVEL));
   only(frozenLevel,tick,Set.of(TICK),"independent leaf tick donor");
   callAnchor(tick,TICK,"org/powernukkitx/block/LeafDecayBoundary","drain","(Lorg/powernukkitx/level/Level;)V",INVOKESTATIC);
   byte[] outLevel=ExactClassComposition.merge(level,tick,TICK);
   only(level,outLevel,Set.of(TICK),"merged Level from Stage679");
   only(frozenLevel,outLevel,Set.of(TRY,PROCESS,TICK),"merged Level from frozen");
   exactBody(tick,outLevel,TICK);
   byte[] frozenLeaves=read(original,LEAVES),leaves=read(assembled,LEAVES);
   // Exact leaf native class pinned by its bytes in the already SHA-pinned frozen jar.
   equal(frozenLeaves,leaves,"Stage679 leaf exact frozen preimage");
   byte[] leafDonor=Files.readAllBytes(Path.of(args[3],LEAVES));
   callAnchor(leafDonor,UPDATE,"org/powernukkitx/block/LeafDecayBoundary","deferExact","(Lorg/powernukkitx/level/Level;Lorg/powernukkitx/block/BlockLeaves;)Z",INVOKESTATIC);
   byte[] outLeaf=ExactClassComposition.merge(leaves,leafDonor,UPDATE);
   only(leaves,outLeaf,Set.of(UPDATE),"merged native BlockLeaves");
   exactBody(leafDonor,outLeaf,UPDATE);
   Path out=Path.of(args[4]);
   for(var e:Map.of(LEVEL,outLevel,LEAVES,outLeaf).entrySet()){
    Path p=out.resolve(e.getKey());Files.createDirectories(p.getParent());Files.write(p,e.getValue());
   }
   System.out.println("P121_STAGE680_LEVEL_EXACT frozen="+sha(frozenLevel)+" stage679="+sha(level)+" tickDonor="+sha(tick)+" merged="+sha(outLevel)+" changed=1");
   System.out.println("P121_STAGE680_LEAVES_EXACT frozen="+sha(frozenLeaves)+" donor="+sha(leafDonor)+" merged="+sha(outLeaf)+" changed=1");
  }
 }
}
