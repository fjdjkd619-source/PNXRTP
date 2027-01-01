import org.objectweb.asm.*;
import java.nio.file.*;
import java.util.zip.ZipFile;
import java.util.*;
import java.security.MessageDigest;

/** Exactly one native refill: old helper owner replaced and observational launch marker.
 * Existing native candidate admission, score, sort, fairness, launch and requeue all untouched. */
public final class InjectLiveNearHolePriority implements Opcodes {
    static final String P="org/powernukkitx/level/generator/";
    static final String C=P+"ChunkGenerationManager",S=P+"ScopedViewReadinessPriority",R=C+"$GenerationRequest",K=C+"$Candidate",H=P+"LiveNearHolePriority",OLD=P+"NearHolePriority",SNAP="L"+S+"$Snapshot;",L="Lorg/powernukkitx/level/Level;",GS=P+"ChunkGenerationState";
    static final Map<String,String> PINS=Map.ofEntries(
      Map.entry(C,"af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35"),
      Map.entry(R,"1c56869c06f29b94a9fa633c52e75741868f9eb8e570698c2e18b1583e95d5a2"),
      Map.entry(S,"63c8123e2ef91dd38e9901045924ced2e34b188caf6ab0bbb17b5d09b05c4f4d"),
      Map.entry(S+"$Snapshot","c64a81fe235ece0ec74b3da8f360c6b1ed92697a32341539702c175e7919222c"),
      Map.entry(OLD,"01c16d52b6fc946a12ceff823e33925222116f5c7db1eb3e7c84c46b997709d7"),
      Map.entry(GS,"4011fa46661dfe979092f6974169a12c6824505a3cbd72d2d4dae1f4e755451a"),
      Map.entry("org/powernukkitx/level/Level","1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01"),
      Map.entry("org/powernukkitx/level/format/Chunk","ba61bc91a8305b171d3bef826fa77cb28655fd3120e2cd6f5735a56b4176aea5"));
    static byte[] read(ZipFile jar,String n)throws Exception{var e=jar.getEntry(n+".class");if(e==null)throw new IllegalStateException("missing "+n);try(var in=jar.getInputStream(e)){return in.readAllBytes();}}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static Map<String,byte[]> images(byte[] cls){
        var out=new TreeMap<String,byte[]>();var writers=new TreeMap<String,ClassWriter>();new ClassReader(cls).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"LiveHoleMethodImage",null,"java/lang/Object",null);String k=n+d;if(writers.put(k,w)!=null)throw new IllegalStateException("duplicate method");return w.visitMethod(a,n,d,sig,ex);}
        },0);writers.forEach((k,w)->{w.visitEnd();out.put(k,w.toByteArray());});return out;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("Stage680-core.jar output-dir");byte[] old;
        try(var j=new ZipFile(args[0])){for(var p:PINS.entrySet())if(!sha(read(j,p.getKey())).equals(p.getValue()))throw new IllegalStateException("unexpected native preimage "+p.getKey());old=read(j,C);}
        var cr=new ClassReader(old);var cw=new ClassWriter(cr,ClassWriter.COMPUTE_MAXS);int[] counts=new int[6];
        cr.accept(new ClassVisitor(ASM9,cw){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor mv=super.visitMethod(a,n,d,sig,ex);if(!n.equals("refill")||!d.equals("()V"))return mv;counts[0]++;
                return new MethodVisitor(ASM9,mv){
                    @Override public void visitCode(){super.visitCode();super.visitMethodInsn(INVOKESTATIC,H,"clear","()V",false);}
                    @Override public void visitInsn(int op){
                        if(op==RETURN){counts[5]++;super.visitMethodInsn(INVOKESTATIC,H,"clear","()V",false);}
                        super.visitInsn(op);
                    }
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(op==INVOKESTATIC&&owner.equals(OLD)&&name.equals("focus")&&desc.equals("("+SNAP+L+")"+SNAP)){
                            counts[1]++;super.visitMethodInsn(op,H,name,desc,itf);return;
                        }
                        super.visitMethodInsn(op,owner,name,desc,itf);
                        if(op==INVOKEVIRTUAL&&owner.equals(S+"$Snapshot")&&name.equals("score")&&desc.equals("(IIII)I"))counts[2]++;
                        if(op==INVOKESTATIC&&owner.equals(S)&&name.equals("interleave")&&desc.equals("(Ljava/util/List;Ljava/util/List;JI)Ljava/util/List;"))counts[3]++;
                        if(op==INVOKEVIRTUAL&&owner.equals(C)&&name.equals("launch")&&desc.equals("(L"+K+";)Z")){
                            counts[4]++;
                            // Exact pinned native refill offsets 715-737: local11 is the
                            // registered generation request of the native candidate. Original
                            // launch boolean remains on stack unchanged for native accounting.
                            super.visitInsn(DUP);
                            super.visitVarInsn(ALOAD,11);super.visitFieldInsn(GETFIELD,R,"state","L"+GS+";");
                            super.visitMethodInsn(INVOKEVIRTUAL,GS,"getNativeId","()I",false);
                            super.visitVarInsn(ALOAD,11);super.visitFieldInsn(GETFIELD,R,"chunkX","I");
                            super.visitVarInsn(ALOAD,11);super.visitFieldInsn(GETFIELD,R,"chunkZ","I");
                            super.visitMethodInsn(INVOKESTATIC,H,"dispatched","(ZIII)V",false);
                        }
                    }
                };
            }
        },0);
        if(!Arrays.equals(counts,new int[]{1,1,1,1,1,4}))throw new IllegalStateException("exact native refill anchor mismatch "+Arrays.toString(counts));
        byte[] candidate=cw.toByteArray();var a=images(old);var b=images(candidate);if(!a.keySet().equals(b.keySet()))throw new IllegalStateException("method set changed");
        var changed=new ArrayList<String>();for(var k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))changed.add(k);
        if(!changed.equals(List.of("refill()V")))throw new IllegalStateException("other method changed "+changed);
        Path out=Path.of(args[1],C+".class");Files.createDirectories(out.getParent());Files.write(out,candidate);
        System.out.println("P121_STAGE683_EXACT_NATIVE pre="+sha(old)+" post="+sha(candidate)+" changedMethods="+changed+" anchors="+Arrays.toString(counts));
    }
}
