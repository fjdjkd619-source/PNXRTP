import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Canonical donor composition. Every non-target method and field remains frozen.
 * The overlapping constructor is projected by removing only the exact RLE initializer.
 * The overlapping immutable base method is projected by reverting only generation provider GETFIELD.
 */
public final class ProveTerra699 implements Opcodes {
 static final String P=ProveTerra688.P,R="org/powernukkitx/terra/RleDetachedCache", RD="L"+R+";";
 static final String BD="Lcom/dfsek/terra/api/world/biome/generation/BiomeProvider;";
 static final String CT="<init>(Lorg/powernukkitx/level/DimensionData;Ljava/util/Map;)V",BASE="immutableBaseTerrainForPlacement(II)Lorg/powernukkitx/terra/TerraGenerator$BaseTerrain;";
 static final Set<String> OUTER=Set.of(CT,BASE), FIELDS=Set.of("detachedRleCache","generationBiomeProvider");
 static void need(boolean b,String m){ProveTerra688.need(b,m);}
 static byte[] read(ZipFile z,String n)throws Exception{return ProveTerra688.read(z,n);}
 static String sha(byte[] b)throws Exception{return ProveTerra688.sha(b);}
 static byte[] method(byte[] bytes,String n){return Objects.requireNonNull(ProveTerra688.images(bytes).get(n),n);}
 static void exact(byte[] a,byte[] b,String label){need(Arrays.equals(a,b),label);}
 static byte[] canonicalOuter(byte[] bytes,boolean composite){
  var w=new ClassWriter(0);var seen=new TreeSet<String>();
  new ClassReader(bytes).accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){return OUTER.contains(n+d)?null:super.visitMethod(a,n,d,s,e);}
   @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){
    if(FIELDS.contains(n)){
     need(composite&&seen.add(n)&&a==(ACC_PRIVATE|ACC_FINAL)&&s==null&&v==null&&d.equals(n.equals("detachedRleCache")?RD:BD),"unexpected cache field "+n);
     return new FieldVisitor(ASM9){
      @Override public AnnotationVisitor visitAnnotation(String d,boolean v){throw new IllegalStateException("unexpected field annotation");}
      @Override public AnnotationVisitor visitTypeAnnotation(int t,TypePath p,String d,boolean v){throw new IllegalStateException("unexpected field type annotation");}
      @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unexpected field attribute");}
     };
    }
    return super.visitField(a,n,d,s,v);
   }
   @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown class attribute "+a.type);}
  },ClassReader.SKIP_DEBUG);
  need(seen.equals(composite?FIELDS:Set.of()),"cache field set mismatch "+seen);
  return w.toByteArray();
 }
 // Captures only the straight-line compiled initializer:
 // ALOAD0 NEW RleDetachedCache DUP LDC flag Boolean.getBoolean LDC shadow
 // Boolean.getBoolean INVOKESPECIAL <init>(ZZ)V PUTFIELD detachedRleCache.
 static final class StripRle extends MethodVisitor {
  boolean pending; int step,removed;
  StripRle(MethodVisitor m){super(ASM9,m);}
  void flush(){need(step==0,"unexpected opcode/metadata in exact RLE initializer step "+step);if(pending){super.visitVarInsn(ALOAD,0);pending=false;}}
  void expect(boolean b){need(b,"unexpected RLE initializer instruction at step "+step);step++;}
  @Override public void visitVarInsn(int op,int v){flush();if(op==ALOAD&&v==0)pending=true;else super.visitVarInsn(op,v);}
  @Override public void visitTypeInsn(int op,String type){if(step==0&&pending&&op==NEW&&type.equals(R)){pending=false;step=1;return;}flush();super.visitTypeInsn(op,type);}
  @Override public void visitInsn(int op){if(step!=0){expect(step==1&&op==DUP);return;}flush();super.visitInsn(op);}
  @Override public void visitLdcInsn(Object v){if(step!=0){expect((step==2&&"pnxterra.detachedRleCache".equals(v))||(step==4&&"pnxterra.detachedRleCache.shadow".equals(v)));return;}flush();super.visitLdcInsn(v);}
  @Override public void visitMethodInsn(int op,String owner,String n,String d,boolean itf){
   if(step!=0){expect(!itf&&(((step==3||step==5)&&op==INVOKESTATIC&&owner.equals("java/lang/Boolean")&&n.equals("getBoolean")&&d.equals("(Ljava/lang/String;)Z"))||(step==6&&op==INVOKESPECIAL&&owner.equals(R)&&n.equals("<init>")&&d.equals("(ZZ)V"))));return;}
   flush();super.visitMethodInsn(op,owner,n,d,itf);
  }
  @Override public void visitFieldInsn(int op,String owner,String name,String desc){
   if(step!=0){expect(step==7&&op==PUTFIELD&&owner.equals(P)&&name.equals("detachedRleCache")&&desc.equals(RD));step=0;removed++;return;}
   flush();super.visitFieldInsn(op,owner,name,desc);
  }
  @Override public void visitLabel(Label l){flush();super.visitLabel(l);}
  @Override public void visitFrame(int type,int n,Object[] v,int n2,Object[] s){flush();super.visitFrame(type,n,v,n2,s);}
  @Override public void visitIntInsn(int o,int v){flush();super.visitIntInsn(o,v);}
  @Override public void visitIincInsn(int n,int v){flush();super.visitIincInsn(n,v);}
  @Override public void visitJumpInsn(int o,Label l){flush();super.visitJumpInsn(o,l);}
  @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... v){flush();super.visitInvokeDynamicInsn(n,d,h,v);}
  @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... labels){flush();super.visitTableSwitchInsn(min,max,d,labels);}
  @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){flush();super.visitLookupSwitchInsn(d,k,l);}
  @Override public void visitMultiANewArrayInsn(String d,int dims){flush();super.visitMultiANewArrayInsn(d,dims);}
  @Override public AnnotationVisitor visitInsnAnnotation(int t,TypePath p,String d,boolean v){flush();return super.visitInsnAnnotation(t,p,d,v);}
  @Override public void visitMaxs(int stack,int locals){flush();need(removed==1,"exact RLE ctor initializer count "+removed);super.visitMaxs(stack,locals);}
 }
 static byte[] constructorProjection(byte[] bytes,boolean remove){
  var w=new ClassWriter(ClassWriter.COMPUTE_MAXS);int[] found={0};
  new ClassReader(bytes).accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var m=super.visitMethod(a,n,d,s,e);
    if(!(n+d).equals(CT))return m;found[0]++;return remove?new StripRle(m):m;
   }
  },ClassReader.SKIP_DEBUG);
  need(found[0]==1,"constructor absent");
  // Recalculate stack bounds in both comparison images; branch labels, instructions,
  // frames, access, descriptors and non-debug attributes are all retained.
  return method(w.toByteArray(),CT);
 }
 static byte[] detachedProjection(byte[] bytes){
  var w=new ClassWriter(0);int[] changed={0};
  new ClassReader(bytes).accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var m=super.visitMethod(a,n,d,s,e);if(!(n+d).equals(BASE))return m;
    return new MethodVisitor(ASM9,m){
     @Override public void visitFieldInsn(int op,String owner,String name,String desc){
      if(op==GETFIELD&&owner.equals(P)&&name.equals("generationBiomeProvider")&&desc.equals(BD)){changed[0]++;name="biomeProvider";}
      super.visitFieldInsn(op,owner,name,desc);
     }
    };
   }
  },ClassReader.SKIP_DEBUG);
  need(changed[0]==1,"detached generation-only provider GETFIELD count "+changed[0]);
  return method(w.toByteArray(),BASE);
 }
 public static void main(String[] args)throws Exception{
  need(args.length==4,"frozen adapter, native RLE donor, native column donor, recompiled combined dir");
  Path root=Path.of(args[3]);var pins=ProveTerra688.PINS;
  need(ProveTerra688.files(root).equals(pins.keySet()),"combined generator nested class set changed");
  try(var f=new ZipFile(args[0]);var r=new ZipFile(args[1]);var m=new ZipFile(args[2])){
   for(String n:new TreeSet<>(pins.keySet())){
    byte[] original=read(f,n),left=read(r,n),right=read(m,n),next=Files.readAllBytes(root.resolve(n));
    need(sha(original).equals(pins.get(n)),"wrong frozen class "+n);
    need(ProveTerra688.parameters(original).equals(ProveTerra688.parameters(next)),"parameter/method set differs "+n);
    if(n.equals(P+".class")){
     exact(canonicalOuter(original,false),canonicalOuter(next,true),"combined non-target structural canonical differs");
     var a=ProveTerra688.images(original);var b=ProveTerra688.images(next);
     var delta=new TreeSet<String>();for(String k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))delta.add(k);
     need(delta.equals(OUTER),"unexpected outer delta "+delta);
     exact(constructorProjection(left,true),constructorProjection(original,false),"native RLE initializer projection differs from frozen constructor");
     exact(constructorProjection(next,true),constructorProjection(right,false),"combined constructor minus exact RLE initializer differs from validated column donor");
     exact(detachedProjection(right),method(original,BASE),"column donor detached method beyond generation-only field substitution");
     exact(detachedProjection(next),method(left,BASE),"combined detached base method beyond generation-only field substitution");
     System.out.println("P121_STAGE699_OVERLAP_EXACT ctor=RLE-init-plus-validated-column detached=validated-RLE-plus-one-provider-GETFIELD original="+sha(original)+" left="+sha(left)+" right="+sha(right)+" combined="+sha(next));
    }else if(n.equals(P+"$TerrainStage.class")){
     exact(left,original,"RLE donor unexpectedly changed TerrainStage");
     exact(ProveTerra688.canonical(next,Set.of(),false),ProveTerra688.canonical(right,Set.of(),false),"combined TerrainStage differs from validated column donor");
     System.out.println("P121_STAGE699_TERRAIN_DONOR_EXACT "+sha(right));
    }else{
     exact(left,original,"RLE donor changed unrelated nested "+n);exact(right,original,"column donor changed unrelated nested "+n);
     exact(ProveTerra688.canonical(next,Set.of(),false),ProveTerra688.canonical(original,Set.of(),false),"combined unrelated nested drift "+n);
     System.out.println("P121_STAGE699_NESTED_FROZEN "+n+" "+sha(original));
    }
   }
  }
 }
}
