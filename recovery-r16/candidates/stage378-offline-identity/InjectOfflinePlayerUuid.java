import java.nio.file.*;import java.util.*;import java.util.zip.*;import java.security.*;import org.objectweb.asm.*;
/** Exact two-callsite rewrite on the pinned clean native PNX jar:
 * Player constructor and Server name-index update share one identity rule.
 * No login validation, packet identity claims, proxy settings, or authorization changes. */
public class InjectOfflinePlayerUuid {
 static final String P="org/powernukkitx/Player",S="org/powernukkitx/Server",H="org/powernukkitx/OfflinePlayerUuid";
 static final String INFO="L"+P+"$PlayerInfo;",PROXY="Lorg/powernukkitx/network/process/auth/ProxyAuthProvider;",STR="Ljava/lang/String;",UUID="Ljava/util/UUID;";
 static void patch(Path jar,Path out,String cls)throws Exception{
  byte[] old;try(var z=new ZipFile(jar.toFile())){var e=z.getEntry(cls+".class");if(e==null)throw new IllegalStateException("missing exact class");old=z.getInputStream(e).readAllBytes();}
  var reader=new ClassReader(old);var writer=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);int[] changed={0};
  reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var m=super.visitMethod(a,n,d,sig,ex);
    boolean player=cls.equals(P)&&n.equals("<init>")&&d.endsWith(INFO+")V");
    boolean server=cls.equals(S)&&n.equals("updateName")&&d.equals("("+INFO+")V");
    if(!player&&!server)return m;
    return new MethodVisitor(Opcodes.ASM9,m){
     boolean waiting;
     void guard(){if(waiting)throw new IllegalStateException("nonadjacent original UUID callsite "+cls+" "+n);}
     @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      if(waiting){
       if(op!=Opcodes.INVOKESTATIC||!owner.equals(S)||!name.equals("uuidFromXUID")||!desc.equals("("+STR+")"+UUID))throw new IllegalStateException("unexpected next UUID instruction: "+owner+" "+name+" "+desc);
       waiting=false;changed[0]++;return;
      }
      if(player&&op==Opcodes.INVOKEVIRTUAL&&owner.equals(P)&&name.equals("getXUID")&&desc.equals("()"+STR)){
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"fromPlayer","(L"+P+";)"+UUID,false);waiting=true;return;
      }
      if(server&&op==Opcodes.INVOKESTATIC&&owner.equals(S)&&name.equals("resolveXuid")&&desc.equals("("+INFO+PROXY+")"+STR)){
       super.visitMethodInsn(Opcodes.INVOKESTATIC,H,"fromInfo","("+INFO+PROXY+")"+UUID,false);waiting=true;return;
      }
      super.visitMethodInsn(op,owner,name,desc,itf);
     }
     @Override public void visitInsn(int o){guard();super.visitInsn(o);}
     @Override public void visitVarInsn(int o,int v){guard();super.visitVarInsn(o,v);}
     @Override public void visitFieldInsn(int o,String w,String n,String t){guard();super.visitFieldInsn(o,w,n,t);}
     @Override public void visitTypeInsn(int o,String t){guard();super.visitTypeInsn(o,t);}
     @Override public void visitIntInsn(int o,int v){guard();super.visitIntInsn(o,v);}
     @Override public void visitLdcInsn(Object o){guard();super.visitLdcInsn(o);}
     @Override public void visitJumpInsn(int o,Label l){guard();super.visitJumpInsn(o,l);}
     @Override public void visitIincInsn(int v,int i){guard();super.visitIincInsn(v,i);}
     @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... b){guard();super.visitInvokeDynamicInsn(n,d,h,b);}
     @Override public void visitTableSwitchInsn(int a,int b,Label d,Label... l){guard();super.visitTableSwitchInsn(a,b,d,l);}
     @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){guard();super.visitLookupSwitchInsn(d,k,l);}
     @Override public void visitMultiANewArrayInsn(String d,int n){guard();super.visitMultiANewArrayInsn(d,n);}
     @Override public void visitFrame(int type,int nl,Object[] l,int ns,Object[] st){guard();super.visitFrame(type,nl,l,ns,st);}
     @Override public void visitEnd(){guard();super.visitEnd();}
    };
   }
  },0);
  if(changed[0]!=1)throw new IllegalStateException("expected one exact UUID path in "+cls+", got "+changed[0]);
  Path dest=out.resolve(cls+".class");Files.createDirectories(dest.getParent());Files.write(dest,writer.toByteArray());
  System.out.println("P121_OFFLINE_UUID_CALLSITE class="+cls+" originalSha="+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(old))+" count=1");
 }
 public static void main(String[]a)throws Exception{
  Path jar=Path.of(a[0]),out=Path.of(a[1]);
  // Whole immutable input pinned by CI before applying this transformer.
  patch(jar,out,P);patch(jar,out,S);
 }
}
