import java.nio.file.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import java.util.HexFormat;
import org.objectweb.asm.*;

/** Rewrite exactly the second, after-force stableId invocation in the frozen group method.
 * No other method's instructions, control flow, exception handling or registry are revised. */
public final class Patch723 {
    static final String P="org/powernukkitx/terra/crosschunk/journal/";
    static final String J=P+"PlacementJournal", ITEM=J+"$PreparedPlacement";
    static final String RECORD=P+"PlacementRecord", KEY=P+"PlacementKey";
    static final String HELPER=P+"Stage723PlacementIdReuse";
    static final String GROUP="(Ljava/util/List;)Ljava/util/List;";
    static final String RESOLVE="(L"+RECORD+";Ljava/util/List;)Ljava/lang/String;";
    static final String SHA="7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731";
    static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static boolean stable(int op,String owner,String name,String desc){
        return op==Opcodes.INVOKEVIRTUAL&&owner.equals(KEY)&&name.equals("stableId")&&desc.equals("()Ljava/lang/String;");
    }
    static boolean force(int op,String owner,String name,String desc){
        return op==Opcodes.INVOKEVIRTUAL&&owner.equals(J)&&name.equals("appendBoundedFrameGroup")
            &&desc.equals("(Ljava/util/List;JL"+P+"JournalDiskBudget$Lease;)V");
    }
    public static void main(String[] args)throws Exception{
        byte[] old;
        try(var z=new ZipFile(Path.of(args[0]).toFile())){
            old=z.getInputStream(z.getEntry(J+".class")).readAllBytes();
        }
        need(sha(old).equals(SHA),"wrong native PlacementJournal class");
        ClassReader r=new ClassReader(old);
        ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
        int[] methods={0};
        r.accept(new ClassVisitor(Opcodes.ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                MethodVisitor m=super.visitMethod(a,n,d,sig,ex);
                if(!n.equals("appendPlacementGroupForTest")||!d.equals(GROUP))return m;
                methods[0]++;
                return new MethodVisitor(Opcodes.ASM9,m){
                    int forces,preStable,patched;
                    boolean lastAloadItem,recordOnStack,waiting;
                    void guard(){need(!waiting,"not adjacent original key/stableId call");lastAloadItem=false;recordOnStack=false;}
                    @Override public void visitVarInsn(int o,int v){guard();lastAloadItem=o==Opcodes.ALOAD&&v==25;super.visitVarInsn(o,v);}
                    @Override public void visitFieldInsn(int o,String owner,String name,String desc){
                        boolean item=lastAloadItem;guard();
                        recordOnStack=item&&o==Opcodes.GETFIELD&&owner.equals(ITEM)&&name.equals("record")&&desc.equals("L"+RECORD+";");
                        super.visitFieldInsn(o,owner,name,desc);
                    }
                    @Override public void visitMethodInsn(int o,String owner,String name,String desc,boolean itf){
                        boolean record=recordOnStack;lastAloadItem=false;recordOnStack=false;
                        if(waiting){
                            need(stable(o,owner,name,desc)&&!itf,"expected exact after-force stableId");
                            waiting=false;patched++;
                            super.visitMethodInsn(Opcodes.INVOKESTATIC,HELPER,"resolve",RESOLVE,false);
                            return;
                        }
                        if(force(o,owner,name,desc))forces++;
                        if(stable(o,owner,name,desc)){need(forces==0,"unexpected unpatched after-force stableId");preStable++;}
                        if(forces==1&&o==Opcodes.INVOKEVIRTUAL&&owner.equals(RECORD)&&name.equals("key")
                                &&desc.equals("()L"+KEY+";")){
                            need(record&&!itf,"unexpected prepared-record key source local");
                            // Original stack contains the exact item.record. Add item.mutations
                            // without removing any prior preparation, force or validation.
                            super.visitVarInsn(Opcodes.ALOAD,25);
                            super.visitFieldInsn(Opcodes.GETFIELD,ITEM,"mutations","Ljava/util/List;");
                            waiting=true;return;
                        }
                        super.visitMethodInsn(o,owner,name,desc,itf);
                    }
                    @Override public void visitInsn(int o){guard();super.visitInsn(o);}
                    @Override public void visitTypeInsn(int o,String t){guard();super.visitTypeInsn(o,t);}
                    @Override public void visitIntInsn(int o,int v){guard();super.visitIntInsn(o,v);}
                    @Override public void visitLdcInsn(Object o){guard();super.visitLdcInsn(o);}
                    @Override public void visitJumpInsn(int o,Label l){guard();super.visitJumpInsn(o,l);}
                    @Override public void visitIincInsn(int v,int i){guard();super.visitIincInsn(v,i);}
                    @Override public void visitInvokeDynamicInsn(String n,String d,Handle h,Object... b){guard();super.visitInvokeDynamicInsn(n,d,h,b);}
                    @Override public void visitTableSwitchInsn(int a,int b,Label d,Label... l){guard();super.visitTableSwitchInsn(a,b,d,l);}
                    @Override public void visitLookupSwitchInsn(Label d,int[] k,Label[] l){guard();super.visitLookupSwitchInsn(d,k,l);}
                    @Override public void visitMultiANewArrayInsn(String d,int dims){guard();super.visitMultiANewArrayInsn(d,dims);}
                    @Override public void visitEnd(){need(!waiting&&forces==1&&preStable==1&&patched==1,"native group callsite counts");super.visitEnd();}
                };
            }
        },0);
        need(methods[0]==1,"native target method unique");
        byte[] changed=w.toByteArray();int[] seen={0,0,0};
        new ClassReader(changed).accept(new ClassVisitor(Opcodes.ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
                if(!n.equals("appendPlacementGroupForTest")||!d.equals(GROUP))return null;
                return new MethodVisitor(Opcodes.ASM9){
                    @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
                        if(stable(op,owner,name,desc)){need(seen[1]==0,"native original stableId moved after force");seen[0]++;}
                        if(force(op,owner,name,desc))seen[1]++;
                        if(owner.equals(HELPER)&&name.equals("resolve")&&desc.equals(RESOLVE)){
                            need(op==Opcodes.INVOKESTATIC&&seen[0]==1&&seen[1]==1,"helper position after force");seen[2]++;
                        }
                    }
                };
            }
        },0);
        need(java.util.Arrays.equals(seen,new int[]{1,1,1}),"rewritten invocation inventory");
        Path out=Path.of(args[1]).resolve(J+".class");Files.createDirectories(out.getParent());Files.write(out,changed);
        System.out.println("P121_STAGE723_PATCH original="+sha(old)+" changed="+sha(changed)+" originalStable=1 force=1 afterForceHelper=1");
    }
}
