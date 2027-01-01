import org.objectweb.asm.*;
import java.util.*;
import java.nio.file.*;
import java.util.zip.ZipFile;
import static org.objectweb.asm.Opcodes.*;

/** Exact, reversible bytecode transformation of only three already-emitted diagnostic lines. */
public class AtomicObserver709 {
 static final String P="org/powernukkitx/terra/RleDetachedCache.class";
 static final String RLE="P121_STAGE688_RLE phase=%s hits=%d captures=%d refusals=%d shadowCells=%d shadowMismatches=%d entries=%d bytes=%d evictions=%d%n";
 static final String TICK="P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d atMs=%d heapUsed=%d heapMax=%d%n";
 static final String LEVEL="P121_ACTUAL_LEVEL_CADENCE auto=%s threaded=%s base=%d limit=%d serverTick=%d schedulerTick=%d rate=%d counter=%d lastMs=%.3f levelTps=%.3f atMs=%d%n";
 static final String PRINT_DESC="(Ljava/util/Locale;Ljava/lang/String;[Ljava/lang/Object;)Ljava/io/PrintStream;";
 static final String FORMAT_DESC="(Ljava/util/Locale;Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;";
 static final String LINE_DESC="(Ljava/lang/String;)V";
 static final String RLE_OLD="5181dd5c78646a5e93010b8d7139bfaab7ef40830ccf0ce7e20d09c8359c6f2f";
 static void require(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static byte[] transform(byte[] in,Map<String,String> wanted,boolean reverse){
  var reader=new ClassReader(in);var writer=new ClassWriter(reader,0);
  var seen=new TreeSet<String>();
  reader.accept(new ClassVisitor(ASM9,writer){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
    var mv=super.visitMethod(a,n,d,s,e);String key=n+d,fmt=wanted.get(key);
    if(fmt==null)return mv;
    require(seen.add(key),"duplicate method "+key);
    String trimmed=fmt.substring(0,fmt.length()-2);
    return new MethodVisitor(ASM9,mv){
      int stage=0,literals=0,finished=0;
      @Override public void visitLdcInsn(Object value){
       if(value.equals(reverse?trimmed:fmt)){
        require(stage==0 && ++literals==1,"duplicate/interleaved marker constant "+key);
        stage=1;super.visitLdcInsn(reverse?fmt:trimmed);
       }else super.visitLdcInsn(value);
      }
      @Override public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
       if(!reverse&&stage==1&&op==INVOKEVIRTUAL&&owner.equals("java/io/PrintStream")&&name.equals("printf")&&desc.equals(PRINT_DESC)){
        require(!itf,"printf interface");
        super.visitMethodInsn(INVOKESTATIC,"java/lang/String","format",FORMAT_DESC,false);
        super.visitMethodInsn(INVOKEVIRTUAL,"java/io/PrintStream","println",LINE_DESC,false);
        stage=2;return;
       }
       if(reverse&&stage==1&&op==INVOKESTATIC&&owner.equals("java/lang/String")&&name.equals("format")&&desc.equals(FORMAT_DESC)){
        require(!itf,"format interface");stage=2;return;
       }
       if(reverse&&stage==2&&op==INVOKEVIRTUAL&&owner.equals("java/io/PrintStream")&&name.equals("println")&&desc.equals(LINE_DESC)){
        require(!itf,"println interface");
        super.visitMethodInsn(INVOKEVIRTUAL,"java/io/PrintStream","printf",PRINT_DESC,false);
        super.visitInsn(POP);stage=0;finished++;return;
       }
       super.visitMethodInsn(op,owner,name,desc,itf);
      }
      @Override public void visitInsn(int op){
       if(!reverse&&stage==2){require(op==POP,"expected exact discarded printf return "+key);stage=0;finished++;return;}
       super.visitInsn(op);
      }
      @Override public void visitEnd(){require(stage==0&&literals==1&&finished==1,"incomplete trace conversion "+key);super.visitEnd();}
    };
   }
  },0);
  require(seen.equals(wanted.keySet()),"missing marker methods "+seen);
  return writer.toByteArray();
 }
 static byte[] prove(byte[] in,Map<String,String> wanted,String label)throws Exception{
  byte[] out=transform(in,wanted,false),back=transform(out,wanted,true);
  require(ExactClassComposition.changed(in,out).equals(wanted.keySet()),label+" unexpected changed methods");
  require(Arrays.equals(ExactClassComposition.canonical(in,wanted.keySet(),0),ExactClassComposition.canonical(out,wanted.keySet(),0)),label+" unrelated class metadata changed");
  require(Arrays.equals(ExactClassComposition.canonical(in,Set.of(),0),ExactClassComposition.canonical(back,Set.of(),0)),label+" exact inverse full canonical class mismatch");
  System.out.println("P121_STAGE709_EXACT_METHOD_INVERSE "+label+" original="+ExactClassComposition.sha(in)+" overlay="+ExactClassComposition.sha(out)+" methods="+new TreeSet<>(wanted.keySet()));
  return out;
 }
 public static void main(String[] args)throws Exception{
  require(args.length==4,"base adapter, output RLE class, fixture probe class, output probe class");
  byte[] rle;
  try(var z=new ZipFile(args[0])){rle=ExactClassComposition.read(z,P);}
  require(ExactClassComposition.sha(rle).equals(RLE_OLD),"RLE donor not pinned Stage703");
  Files.write(Path.of(args[1]),prove(rle,Map.of("trace(Ljava/lang/String;)V",RLE),"RLE"));
  byte[] probe=Files.readAllBytes(Path.of(args[2]));
  Files.write(Path.of(args[3]),prove(probe,Map.of("sample()V",TICK,"sampleLevelCadence(Lorg/powernukkitx/level/Level;)V",LEVEL),"fixture-probe"));
 }
}
