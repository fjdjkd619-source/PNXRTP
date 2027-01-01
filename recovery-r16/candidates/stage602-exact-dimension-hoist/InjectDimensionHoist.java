import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import java.security.*;
import org.objectweb.asm.*;

public final class InjectDimensionHoist implements Opcodes {
 static final String LEVEL="org/powernukkitx/level/Level", GEN="org/powernukkitx/level/generator/Generator", POP="org/powernukkitx/level/generator/PopulatedGenerator", TERRA="org/powernukkitx/terra/TerraGenerator", DATA="org/powernukkitx/level/DimensionData", DD="L"+DATA+";", GG="L"+GEN+";", HELPER="org/powernukkitx/level/DimensionHoist", FIELD="p121DimensionHoist";
 static final String GET="getDimensionData", RET="()"+DD;
 static byte[] read(String jar,String name)throws Exception{try(var z=new ZipFile(jar)){return z.getInputStream(Objects.requireNonNull(z.getEntry(name+".class"))).readAllBytes();}}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static void require(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 static final class Shape extends ClassVisitor{
  final String owner; String parent; int finalData, anyData, getters, finalGen, genWrites, setLevelCalls, matchedCtor, existingCache; int gettersAccess; List<String> instructions=new ArrayList<>(); Map<String,String> dataFields=new HashMap<>();
  Shape(String owner){super(ASM9);this.owner=owner;}
  @Override public void visit(int v,int access,String n,String sig,String sup,String[] i){require(owner.equals(n),"class mismatch "+n);parent=sup;}
  @Override public FieldVisitor visitField(int a,String n,String d,String sig,Object val){
   if(n.equals("dimensionData")){anyData++;if(d.equals(DD)&&(a&ACC_FINAL)!=0&&(a&ACC_STATIC)==0)finalData++;}
   if(n.equals("generator")&&d.equals(GG)&&(a&ACC_FINAL)!=0&&(a&ACC_STATIC)==0)finalGen++;
   if(n.equals(FIELD))existingCache++;
   if(owner.equals(DATA)&&(a&ACC_STATIC)==0){require((a&ACC_FINAL)!=0,"mutable DimensionData field "+n);dataFields.put(n,d);}
   return null;
  }
  @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
   boolean get=n.equals(GET)&&d.equals(RET), ctor=n.equals("<init>");
   if(get){getters++;gettersAccess=a;}
   return new MethodVisitor(ASM9){
    int localWrites, localCalls;
    void rec(String s){if(get)instructions.add(s);}
    @Override public void visitInsn(int op){rec("i:"+op);}
    @Override public void visitVarInsn(int op,int i){rec("v:"+op+":"+i);}
    @Override public void visitIntInsn(int op,int operand){rec("int:"+op+":"+operand);}
    @Override public void visitTypeInsn(int op,String t){rec("type:"+op+":"+t);}
    @Override public void visitFieldInsn(int op,String o,String f,String fd){rec("f:"+op+":"+o+":"+f+":"+fd);if(owner.equals(LEVEL)&&op==PUTFIELD&&o.equals(LEVEL)&&f.equals("generator")&&fd.equals(GG)){require(ctor,"generator write outside constructor");genWrites++;localWrites++;}}
    @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){rec("m:"+op+":"+o+":"+m+":"+md);if(owner.equals(LEVEL)&&op==INVOKEVIRTUAL&&o.equals(GEN)&&m.equals("setLevel")&&md.equals("(L"+LEVEL+";)V")){require(ctor&&localWrites==1,"setLevel not after unique generator assignment");setLevelCalls++;localCalls++;}}
    @Override public void visitJumpInsn(int op,Label l){rec("jump:"+op);}
    @Override public void visitLdcInsn(Object c){rec("ldc:"+c);}
    @Override public void visitIincInsn(int var,int inc){rec("inc:"+var+":"+inc);}
    @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... b){rec("indy:"+n);}
    @Override public void visitTableSwitchInsn(int min,int max,Label d,Label... labels){rec("tableswitch");}
    @Override public void visitLookupSwitchInsn(Label d,int[] keys,Label[] labels){rec("lookupswitch");}
    @Override public void visitMultiANewArrayInsn(String d,int dims){rec("multiarray");}
    @Override public void visitTryCatchBlock(Label a,Label b,Label h,String type){rec("trycatch");}
    @Override public void visitEnd(){if(owner.equals(LEVEL)&&ctor&&(localWrites!=0||localCalls!=0)){require(localWrites==1&&localCalls==1,"constructor shape mismatch");matchedCtor++;}}
   };
  }
 }
 static Shape shape(byte[] bytes,String n){var s=new Shape(n);new ClassReader(bytes).accept(s,ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);return s;}
 static boolean fieldGetter(Shape s,Set<String> owners){return s.getters==1&&(s.gettersAccess&(ACC_STATIC|ACC_SYNCHRONIZED|ACC_NATIVE|ACC_ABSTRACT))==0&&s.instructions.size()==3&&s.instructions.get(0).equals("v:"+ALOAD+":0")&&owners.stream().anyMatch(o->s.instructions.get(1).equals("f:"+GETFIELD+":"+o+":dimensionData:"+DD))&&s.instructions.get(2).equals("i:"+ARETURN);}
 public static void main(String[] args)throws Exception{
  byte[] nativeLevel=read(args[0],LEVEL), level=read(args[1],LEVEL), generator=read(args[1],GEN), pop=read(args[1],POP), dim=read(args[1],DATA), terra=read(args[2],TERRA);
  require(Arrays.equals(nativeLevel,level),"Level changed from frozen SHA-pinned native core");
  for(String n:List.of(GEN,POP,DATA))require(Arrays.equals(read(args[0],n),read(args[1],n)),"native "+n+" changed");
  Shape l=shape(level,LEVEL),g=shape(generator,GEN),p=shape(pop,POP),d=shape(dim,DATA),t=shape(terra,TERRA);
  require(l.getters==1&&(l.gettersAccess&ACC_FINAL)!=0&&l.finalGen==1&&l.genWrites==1&&l.setLevelCalls==1&&l.matchedCtor==1&&l.existingCache==0,"Level exact ctor/getter schema");
  require(l.instructions.equals(List.of("v:"+ALOAD+":0","f:"+GETFIELD+":"+LEVEL+":generator:"+GG,"m:"+INVOKEVIRTUAL+":"+GEN+":"+GET+":"+RET,"i:"+ARETURN)),"Level getter preimage "+l.instructions);
  require(g.finalData==1&&g.anyData==1&&fieldGetter(g,Set.of(GEN)),"Generator dimension field/getter preimage");
  require(p.parent.equals(GEN)&&p.anyData==0&&t.parent.equals(POP)&&t.anyData==0&&fieldGetter(t,Set.of(TERRA,POP,GEN)),"Terra exact immutable inherited getter "+t.instructions);
  require(d.dataFields.equals(Map.of("dimensionName","Ljava/lang/String;","dimensionId","I","minHeight","I","maxHeight","I","height","I","chunkSectionCount","I")),"DimensionData immutable schema "+d.dataFields);
  var reader=new ClassReader(level);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] inserted={0,0};
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String md,String s,String[] e){
    var v=super.visitMethod(a,n,md,s,e);
    if(n.equals(GET)&&md.equals(RET))return new MethodVisitor(ASM9,v){
     @Override public void visitCode(){super.visitCode();inserted[0]++;Label fallback=new Label();
      mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,LEVEL,FIELD,DD);mv.visitInsn(DUP);mv.visitJumpInsn(IFNULL,fallback);
      mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,LEVEL,"generator",GG);
      mv.visitMethodInsn(INVOKESTATIC,HELPER,"checked","("+DD+GG+")"+DD,false);mv.visitInsn(ARETURN);
      mv.visitLabel(fallback);mv.visitFrame(F_SAME1,0,null,1,new Object[]{DATA});mv.visitInsn(Opcodes.POP);
     }
    };
    if(n.equals("<init>"))return new MethodVisitor(ASM9,v){
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      super.visitMethodInsn(op,o,m,desc,itf);
      if(op==INVOKEVIRTUAL&&o.equals(GEN)&&m.equals("setLevel")&&desc.equals("(L"+LEVEL+";)V")){
       inserted[1]++;
       mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ALOAD,0);mv.visitFieldInsn(GETFIELD,LEVEL,"generator",GG);
       mv.visitMethodInsn(INVOKESTATIC,HELPER,"admit","("+GG+")"+DD,false);mv.visitFieldInsn(PUTFIELD,LEVEL,FIELD,DD);
      }
     }
    };
    return v;
   }
   @Override public void visitEnd(){super.visitField(ACC_PRIVATE|ACC_FINAL|ACC_SYNTHETIC,FIELD,DD,null,null).visitEnd();super.visitEnd();}
  },0);
  require(Arrays.equals(inserted,new int[]{1,1}),"injection callsite count");
  Path dest=Path.of(args[3]).resolve(LEVEL+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());
  Files.writeString(Path.of(args[4]),"package org.powernukkitx.level; final class DimensionHoistPin {static final String SHA=\""+sha(terra)+"\";}\n");
  System.out.println("P121_DIMENSION_HOIST_EXACT_PREIMAGE level="+sha(level)+" generator="+sha(generator)+" dimension="+sha(dim)+" terra="+sha(terra));
 }
}
