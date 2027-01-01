import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;

/** Closed proof: canonical full class fields/annotations/bytecode/frames, optionally omit debug only. */
public final class ExactClassComposition implements Opcodes {
 static void require(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static byte[] read(ZipFile jar,String n)throws Exception{
  var e=jar.getEntry(n);require(e!=null,"missing "+n);try(var in=jar.getInputStream(e)){return in.readAllBytes();}
 }
 static ClassWriter shell(){return new ClassWriter(0);}
 static byte[] canonical(byte[] in,Set<String> omit,int flags) {
  var r=new ClassReader(in);var w=shell();
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    return omit.contains(n+d)?null:super.visitMethod(a,n,d,s,e);
   }
   @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown class attribute "+a.type);}
  },flags);
  return w.toByteArray();
 }
 static Map<String,List<String>> methodParameters(byte[] in) {
  Map<String,List<String>> out=new TreeMap<>();
  new ClassReader(in).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e) {
    var values=new ArrayList<String>();out.put(n+d,values);
    return new MethodVisitor(ASM9){
     @Override public void visitParameter(String name,int access){values.add(Objects.toString(name,"<null>")+"|"+access);}
     @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown method attribute "+a.type);}
    };
   }
   @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){
    return new FieldVisitor(ASM9){@Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown field attribute "+a.type);}};
   }
  },0);
  return out;
 }
 static Map<String,byte[]> images(byte[] in) {
  Map<String,ClassWriter> writers=new TreeMap<>();
  new ClassReader(in).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var w=shell();w.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);
    require(writers.put(n+d,w)==null,"duplicate method "+n+d);return w.visitMethod(a,n,d,s,e);
   }
  },0);
  Map<String,byte[]> out=new TreeMap<>();
  for(var e:writers.entrySet()){e.getValue().visitEnd();out.put(e.getKey(),e.getValue().toByteArray());}
  return out;
 }
 static Set<String> changed(byte[] a,byte[] b) {
  var aa=images(a);var bb=images(b);
  require(aa.keySet().equals(bb.keySet()),"method set changed");
  Set<String> result=new TreeSet<>();
  for(String k:aa.keySet())if(!Arrays.equals(aa.get(k),bb.get(k)))result.add(k);
  return result;
 }
 static void proveNested(String[] args)throws Exception {
  require(args.length==3,"nested baseline jar recompiled dir");
  Path root=Path.of(args[2]);
  String prefix="org/powernukkitx/terra/delegate/PNXServerWorld$";
  int count=0;
  try(var z=new ZipFile(args[1]);var files=Files.walk(root)){
   for(Path p:files.filter(Files::isRegularFile).sorted().toList()) {
    String name=root.relativize(p).toString().replace('\\','/');
    if(!name.startsWith(prefix)||!name.endsWith(".class"))continue;
    byte[] a=read(z,name),b=Files.readAllBytes(p);
    require(methodParameters(a).equals(methodParameters(b)),"nested MethodParameters reflection difference "+name);
    require(Arrays.equals(canonical(a,Set.of(),ClassReader.SKIP_DEBUG),canonical(b,Set.of(),ClassReader.SKIP_DEBUG)),
      "nested non-debug or canonical semantic difference: "+name);
    System.out.println("P121_STAGE679_NESTED_EXACT "+name+" baseline="+sha(a)+" recompiled="+sha(b)+" semantic="+sha(canonical(a,Set.of(),ClassReader.SKIP_DEBUG)));
    count++;
   }
  }
  require(count>0,"nested proof absent");
 }
 static byte[] merge(byte[] target,byte[] donor,String method){
  var r=new ClassReader(target);var w=new ClassWriter(r,0);var d=new ClassReader(donor);
  int[] count={0};
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String desc,String s,String[] ex){
    if(!(n+desc).equals(method))return super.visitMethod(a,n,desc,s,ex);
    count[0]++;
    var visitor=super.visitMethod(a,n,desc,s,ex);int[] got={0};
    d.accept(new ClassVisitor(ASM9){
     @Override public MethodVisitor visitMethod(int da,String dn,String dd,String ds,String[] de){
      if(!(dn+dd).equals(method))return null;
      require(a==da&&Objects.equals(s,ds)&&Arrays.equals(ex,de),"donor method signature/access changed");
      got[0]++;return visitor;
     }
    },0);
    require(got[0]==1,"missing/duplicate donor method");
    return null;
   }
  },0);
  require(count[0]==1,"missing/duplicate target method");
  return w.toByteArray();
 }
 static void proveMerge(String[] args)throws Exception{
  require(args.length==5,"merge baseline jar Stage677 Player Stage674 Player output");
  String cls="org/powernukkitx/Player.class";byte[] original;
  try(var z=new ZipFile(args[1])){original=read(z,cls);}
  byte[] first=Files.readAllBytes(Path.of(args[2])),second=Files.readAllBytes(Path.of(args[3]));
  Set<String> a=changed(original,first),b=changed(original,second);
  Set<String> expectedA=Set.of("isInitialRespawnAreaReady()Z","resolveInitialRespawnPosition()Lorg/powernukkitx/level/Position;","sendInitialRespawnReady()V","isInitialSpawnReady()Z","doFirstSpawn()V","processLogin()V","initEntity()V");
  require(a.equals(expectedA),"Stage677 method set: "+a);
  require(b.equals(Set.of("sendPacketAccepted(Lorg/cloudburstmc/protocol/bedrock/packet/BedrockPacket;)Z")),"Stage674 method set: "+b);
  String method=b.iterator().next();
  require(Collections.disjoint(a,b),"overlap");
  require(Arrays.equals(canonical(original,a,0),canonical(first,a,0)),"Stage677 non-target full-class difference");
  require(Arrays.equals(canonical(original,b,0),canonical(second,b,0)),"Stage674 non-target full-class difference");
  byte[] out=merge(first,second,method);
  require(changed(first,out).equals(b),"composite non-target method difference");
  require(Arrays.equals(canonical(first,b,0),canonical(out,b,0)),"composite non-target full-class difference");
  require(Arrays.equals(images(second).get(method),images(out).get(method)),"composite donor method image not exact");
  Set<String> both=new TreeSet<>(a);both.addAll(b);
  require(changed(original,out).equals(both),"composite original target set mismatch");
  Path p=Path.of(args[4]);Files.createDirectories(p.getParent());Files.write(p,out);
  System.out.println("P121_STAGE679_PLAYER_COMPOSITION_EXACT original="+sha(original)+" stage677="+sha(first)+" stage674="+sha(second)+" combined="+sha(out)+" methods="+both);
 }
 public static void main(String[] args)throws Exception {
  if(args[0].equals("nested"))proveNested(args);else if(args[0].equals("merge"))proveMerge(args);else if(args[0].equals("verify")){
   require(args.length>1,"classes required");
   for(int i=1;i<args.length;i++){
    Class<?> cls=Class.forName(args[i],false,ExactClassComposition.class.getClassLoader());
    cls.getDeclaredMethods();cls.getDeclaredFields();cls.getDeclaredConstructors();
    System.out.println("P121_STAGE679_LINK_VERIFIED "+cls.getName());
   }
  }else throw new IllegalArgumentException("mode");
 }
}
