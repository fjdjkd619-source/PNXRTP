import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;

/** Exact fixture or standalone native login lifecycle overlay; no auth mutation. */
public final class InjectStage677 implements Opcodes {
 static final String P="org/powernukkitx/Player", S="org/powernukkitx/Server", L="org/powernukkitx/level/Level",
  Q="org/powernukkitx/level/Position",H="org/powernukkitx/SafeInitialSpawn";
 static final String PD="L"+P+";",LD="L"+L+";",QD="L"+Q+";";
 static final String ZERO="()"+QD,NEW="(Ljava/util/UUID;)Lorg/powernukkitx/Server$PlayerDataRecord;";
 static final Map<String,String> WRAP=Map.of("isInitialRespawnAreaReady()Z","areaReady", "resolveInitialRespawnPosition"+ZERO,"resolve",
    "sendInitialRespawnReady()V","sendReady","isInitialSpawnReady()Z","isReady");
 static final Set<String> PLAYER_CHANGE=Set.of("isInitialRespawnAreaReady()Z","resolveInitialRespawnPosition"+ZERO,
    "sendInitialRespawnReady()V","isInitialSpawnReady()Z","doFirstSpawn()V","processLogin()V","initEntity()V");
 static final Set<String> SERVER_CHANGE=Set.of("newPlayerData"+NEW);
 static void require(boolean x,String m){if(!x)throw new IllegalStateException("Stage677 "+m);}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static byte[] read(ZipFile z,String n)throws Exception{
  var e=z.getEntry(n+".class");require(e!=null,"missing "+n);try(var in=z.getInputStream(e)){return in.readAllBytes();}
 }
 static Map<String,byte[]> images(byte[] cls) {
  Map<String,ClassWriter> writers=new TreeMap<>();
  new ClassReader(cls).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"Stage677Method",null,"java/lang/Object",null);
    require(writers.put(n+d,w)==null,"duplicate method "+n+d);return w.visitMethod(a,n,d,sig,ex);
   }
  },0);
  Map<String,byte[]> out=new TreeMap<>();
  for(var e:writers.entrySet()){e.getValue().visitEnd();out.put(e.getKey(),e.getValue().toByteArray());}
  return out;
 }
 static void provePreimage(byte[] original,byte[] nativeInput,Set<String> targeted){
  var a=images(original);var b=images(nativeInput);
  for(String k:targeted) require(a.containsKey(k)&&b.containsKey(k)&&Arrays.equals(a.get(k),b.get(k)),
    "changed target method preimage "+k);
 }
 static void provePostimage(byte[] nativeInput,byte[] output,Set<String> targeted) {
  var a=images(nativeInput);var b=images(output);require(a.keySet().equals(b.keySet()),"method set changed");
  Set<String> changed=new TreeSet<>();
  for(String k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))changed.add(k);
  require(changed.equals(targeted),"non-target method changed or expected unchanged "+changed);
 }
 static void inspectPlayer(byte[] p) {
  Map<String,Integer> calls=new TreeMap<>();
  new ClassReader(p).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    return new MethodVisitor(ASM9) {
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      if(o.equals(P)&&Set.of("doFirstSpawn","resolveInitialRespawnPosition","sendInitialRespawnReady","isInitialRespawnAreaReady").contains(m))
       calls.merge(n+":"+m,1,Integer::sum);
     }
    };
   }
  },0);
  // Source and frozen native callsites: no other resolver/first-spawn consumer
  // is silently switched to the nullable staged resolver.
  require(calls.equals(Map.of("doFirstSpawn:resolveInitialRespawnPosition",1,
    "sendInitialRespawnReady:resolveInitialRespawnPosition",1,
    "sendInitialRespawnSequence:sendInitialRespawnReady",1,
    "checkNetwork:isInitialRespawnAreaReady",1,"checkNetwork:sendInitialRespawnReady",1,
    "checkNetwork:doFirstSpawn",1)), "native lifecycle call anchors "+calls);
 }
 static byte[] transform(byte[] old,boolean player){
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
  Set<String> found=new HashSet<>();Map<String,Integer> counts=new TreeMap<>();
  Set<String> targets=player?PLAYER_CHANGE:SERVER_CHANGE;
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var v=super.visitMethod(a,n,d,sig,ex);String k=n+d;
    if(!targets.contains(k))return v;
    require(found.add(k),"duplicate target "+k);
    if(player&&WRAP.containsKey(k)){
     // Exact same native method signature/access; a simple same-package helper
     // implements the original packet/threshold semantics with true support proof.
     v.visitCode();v.visitVarInsn(ALOAD,0);
     String ret=d.substring(d.indexOf(')')+1);
     v.visitMethodInsn(INVOKESTATIC,H,WRAP.get(k),"("+PD+")"+ret,false);
     v.visitInsn(ret.equals("V")?RETURN:ret.equals("Z")?IRETURN:ARETURN);
     v.visitMaxs(1,1);v.visitEnd();
     return null;
    }
    return new MethodVisitor(ASM9,v){
     @Override public void visitCode(){
      super.visitCode();
      if(player&&n.equals("doFirstSpawn")){
       Label safe=new Label();super.visitVarInsn(ALOAD,0);
       super.visitMethodInsn(INVOKESTATIC,H,"commitGuard","("+PD+")Z",false);
       super.visitJumpInsn(IFNE,safe);super.visitInsn(RETURN);
       super.visitLabel(safe);super.visitFrame(F_SAME,0,null,0,null);
       counts.merge("commit",1,Integer::sum);
      }
     }
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      if(op==INVOKEVIRTUAL&&o.equals(L)&&m.equals("getSafeSpawn")&&desc.equals(ZERO)){
       super.visitMethodInsn(INVOKESTATIC,H,"loginAnchor","("+LD+")"+QD,false);
       counts.merge(n+":anchor",1,Integer::sum);return;
      }
      super.visitMethodInsn(op,o,m,desc,itf);
     }
     @Override public void visitInsn(int op){
      if(player&&n.equals("doFirstSpawn")&&op==RETURN){
       super.visitVarInsn(ALOAD,0);
       super.visitMethodInsn(INVOKESTATIC,H,"firstReturned","("+PD+")V",false);
       counts.merge("firstReturned",1,Integer::sum);
      }
      super.visitInsn(op);
     }
    };
   }
  },0);
  require(found.equals(targets),"missing targets "+found);
  require(counts.equals(player?Map.of("commit",1,"firstReturned",1,"processLogin:anchor",1,"initEntity:anchor",1):
    Map.of("newPlayerData:anchor",1)),"exact source-native call anchors "+counts);
  byte[] out=w.toByteArray();provePostimage(old,out,targets);return out;
 }
 public static void main(String[] args)throws Exception{
  require(args.length==4,"frozen core, actual core, output dir, standalone|fixture");
  require(Set.of("standalone","fixture").contains(args[3]),"mode");
  boolean fixture=args[3].equals("fixture");
  try(var f=new ZipFile(args[0]);var t=new ZipFile(args[1])){
   byte[] pf=read(f,P),sf=read(f,S),p=read(t,P),s=read(t,S);
   require(sha(pf).equals("a7538f964dfca2a51b5817aadca0e9c1b7504460dcb6fb252873882868944564"),"frozen Player");
   require(sha(sf).equals("2890746a6c07c92aa06e1872a13f475e3d270787711befdaf904a113d320be1b"),"frozen Server");
   require(sha(p).equals(fixture?"c3bfce72167514715555c24660d0fd1f5200f551092d2a53009844c71818871b":sha(pf)),"actual Player preimage "+sha(p));
   // Current production Stage671b direct registry patch and independently proven
   // Stage666 fixture registry+identity overlay. The unmodified original Server
   // is accepted for the standalone proof only; deployment uses exact Stage671b.
   require(fixture?sha(s).equals("1dbedabd0b9d03404cbfbf140c0b7c4a18ef78b12bf2d10569bbe5c772b91603"):
      Set.of(sha(sf),"f5652067d46d89cbc1d04c8b9407d8b05a642c2ebae9646b60b9dbd2e955b7e2").contains(sha(s)),
      "actual Server preimage "+sha(s));
   require(Arrays.equals(read(f,L),read(t,L)),"native Level changed before overlay");
   provePreimage(pf,p,PLAYER_CHANGE);provePreimage(sf,s,SERVER_CHANGE);inspectPlayer(p);
   var pp=transform(p,true);var ss=transform(s,false);
   Path out=Path.of(args[2]);
   for(var e:Map.of(P,pp,S,ss).entrySet()){
    Path x=out.resolve(e.getKey()+".class");Files.createDirectories(x.getParent());Files.write(x,e.getValue());
   }
   System.out.println("P121_STAGE677_EXACT mode="+args[3]+" originalPlayer="+sha(p)+" originalServer="+sha(s)+
    " fixedPlayer="+sha(pp)+" fixedServer="+sha(ss)+" changedPlayerMethods="+PLAYER_CHANGE.size()+" changedServerMethods=1");
  }
 }
}
