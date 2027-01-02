import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import org.objectweb.asm.*;

/** Stage783: exact old methods; zero-arg observer calls only. No native run. */
public final class InjectStage783 implements Opcodes {
 static final String J="org/powernukkitx/terra/crosschunk/journal/";
 static final String F="org/powernukkitx/terra/crosschunk/finalize/";
 static final String C=J+"PlacementJournal", H=F+"JournalPhases783", OWNER=F+"OwnerPersistence779";
 static final String POS="L"+J+"ChunkPos;", DIGEST="("+POS+")Ljava/lang/String;";
 static final String READ="(Ljava/lang/String;"+POS+"Ljava/lang/String;)Z";
 static final String ACK="(Ljava/lang/String;"+POS+"Ljava/lang/String;)J";
 static final String ITER="("+POS+"L"+J+"PlacementDigest$RecordConsumer;)V";
 static final String FIN="(L"+OWNER+"$Sample;Z)V";
 static final String LOCK="java/util/concurrent/locks/ReentrantLock";
 static final Set<String> JOURNAL_METHODS=Set.of("placementDigestFor"+DIGEST,"isChunkApplied"+READ,
   "appendChunkApplied"+ACK,"placementDigestForUnsafe"+DIGEST,"lambda$placementDigestForUnsafe$0"+ITER);
 static final Set<String> OWNER_METHODS=Set.of("finish"+FIN);
 record Hook(String before,String after,int times){}
 static final Map<String,Map<String,Hook>> CALLS=new LinkedHashMap<>();
 static String call(int op,String owner,String name,String desc){return op+" "+owner+"."+name+desc;}
 static void add(String target,int op,String owner,String name,String desc,String before,String after,int times){
   var map=CALLS.computeIfAbsent(target,k->new LinkedHashMap<>());
   if(map.put(call(op,owner,name,desc),new Hook(before,after,times))!=null)throw new AssertionError("duplicate spec");
 }
 static final Map<String,List<String>> RETS=Map.of("placementDigestFor"+DIGEST,List.of("preReturn"),
     "isChunkApplied"+READ,List.of("readReturn"),"appendChunkApplied"+ACK,List.of("ackExisting","ackNew"));
 static {
   for(var row:List.of(new String[]{"placementDigestFor"+DIGEST,"pre","2"},new String[]{"isChunkApplied"+READ,"read","2"},new String[]{"appendChunkApplied"+ACK,"ack","3"})){
     add(row[0],INVOKEVIRTUAL,LOCK,"lock","()V",row[1]+"Lock",row[1]+"Locked",1);
     add(row[0],INVOKEVIRTUAL,LOCK,"unlock","()V",row[1]+"Unlock",row[1]+"Unlocked",Integer.parseInt(row[2]));
   }
   add("placementDigestFor"+DIGEST,INVOKEVIRTUAL,C,"placementDigestForUnsafe",DIGEST,"preDigest","preDigestEnd",1);
   String applied="(L"+C+"$ChunkId;)L"+C+"$AppliedChunkState;";
   add("isChunkApplied"+READ,INVOKEVIRTUAL,C,"readAppliedChunkState",applied,"readApplied","readAppliedEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,C,"placementDigestForUnsafe",DIGEST,"ackDigest","ackDigestEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,C,"readAppliedChunkState",applied,"ackApplied","ackAppliedEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,J+"JournalShardedIndex","preflightBatch","(Ljava/util/List;)V","ackIndex","ackIndexEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,C,"appendFrame","([B)V","ackAppend","ackAppendEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,C,"appendEncodedToHistory","([B)V","ackHistory","ackHistoryEnd",1);
   add("appendChunkApplied"+ACK,INVOKEVIRTUAL,C,"writeAppliedChunkState","(L"+C+"$ChunkId;L"+C+"$AppliedChunkState;)V","ackWrite","ackWriteEnd",1);
   add("placementDigestForUnsafe"+DIGEST,INVOKEVIRTUAL,J+"JournalTargetIndex","count","("+POS+")I","digestCount","digestCountEnd",1);
   add("placementDigestForUnsafe"+DIGEST,INVOKESTATIC,J+"PlacementDigest","computeStreaming","("+POS+"IL"+J+"PlacementDigest$RecordSource;)Ljava/lang/String;","digestCompute","digestComputeEnd",1);
   add("lambda$placementDigestForUnsafe$0"+ITER,INVOKEVIRTUAL,J+"JournalTargetIndex","forEach","("+POS+"L"+J+"JournalTargetIndex$IdConsumer;)V","digestIterate","digestIterateEnd",1);
 }
 static void req(boolean b,String m){ExactClassComposition.require(b,m);}
 static Map<String,Integer> expected(boolean owner){
   var r=new TreeMap<String,Integer>();if(owner){r.put("flush",1);return r;}
   for(var m:CALLS.values())for(var h:m.values()){r.merge(h.before,h.times,Integer::sum);r.merge(h.after,h.times,Integer::sum);}
   for(var l:RETS.values())for(String n:l)r.merge(n,1,Integer::sum);return r;
 }
 static byte[] edit(byte[] in,boolean owner,boolean reverse,Map<String,Integer> totals){
   var cr=new ClassReader(in);var cw=new ClassWriter(cr,0);var targetSet=owner?OWNER_METHODS:JOURNAL_METHODS;
   var seen=new HashSet<String>();
   cr.accept(new ClassVisitor(ASM9,cw){
      @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
        var mv=super.visitMethod(a,n,d,s,e);String target=n+d;
        if(!targetSet.contains(target))return mv;
        req(seen.add(target),"duplicate target method "+target);
        return new MethodVisitor(ASM9,mv){
          final Map<String,Integer> local=new HashMap<>();
          final Map<String,Hook> calls=CALLS.getOrDefault(target,Map.of());
          int retn;
          void marker(String m){totals.merge(m,1,Integer::sum);super.visitMethodInsn(INVOKESTATIC,H,m,"()V",false);}
          @Override public void visitMethodInsn(int op,String o,String m,String md,boolean itf){
            if(reverse&&o.equals(H)&&expected(owner).containsKey(m)&&op==INVOKESTATIC&&md.equals("()V")&&!itf){
               totals.merge(m,1,Integer::sum);return;
            }
            String k=call(op,o,m,md);Hook h=calls.get(k);
            if(!reverse&&h!=null){req(!itf,"unexpected interface at "+k);local.merge(k,1,Integer::sum);marker(h.before);}
            super.visitMethodInsn(op,o,m,md,itf);
            if(!reverse&&h!=null)marker(h.after);
          }
          @Override public void visitInsn(int op){
            if(!reverse){
              if(owner&&op==RETURN){if(++retn==3)marker("flush");}
              if(!owner&&(op==IRETURN||op==LRETURN||op==ARETURN)&&RETS.containsKey(target)){
                var r=RETS.get(target);req(retn<r.size(),"too many normal returns "+target);marker(r.get(retn++));
              }
            }
            super.visitInsn(op);
          }
          @Override public void visitEnd(){
            if(!reverse){
              req(local.keySet().equals(calls.keySet()),"missing call anchor "+target);
              for(var h:calls.entrySet())req(local.get(h.getKey())==h.getValue().times,"call cardinality "+target+" "+h.getKey());
              if(owner)req(retn==3,"exact finish normal exits");
              else req(retn==RETS.getOrDefault(target,List.of()).size(),"return cardinality "+target);
            }
            super.visitEnd();
          }
        };
      }
   },0);
   req(seen.equals(targetSet),"missing target methods "+seen);return cw.toByteArray();
 }
 static void prove(byte[] old,Path dst,boolean owner)throws Exception{
   Set<String> targets=owner?OWNER_METHODS:JOURNAL_METHODS;var f=new TreeMap<String,Integer>();var r=new TreeMap<String,Integer>();
   byte[] n=edit(old,owner,false,f),back=edit(n,owner,true,r);
   req(f.equals(expected(owner))&&r.equals(f),"exact insertion and inverse "+f+"/"+r);
   req(ExactClassComposition.changed(old,n).equals(targets),"non-target method change");
   req(ExactClassComposition.methodParameters(old).equals(ExactClassComposition.methodParameters(n)),"method parameter drift");
   req(Arrays.equals(ExactClassComposition.canonical(old,targets,0),ExactClassComposition.canonical(n,targets,0)),"non-target full class change");
   req(Arrays.equals(ExactClassComposition.canonical(old,Set.of(),0),ExactClassComposition.canonical(back,Set.of(),0)),"full canonical inverse red");
   Files.createDirectories(dst.getParent());Files.write(dst,n);
   System.out.println("P121_STAGE783_INVERSE targets="+targets+" old="+ExactClassComposition.sha(old)+" new="+ExactClassComposition.sha(n)+" inverse="+ExactClassComposition.sha(back)+" markers="+f);
 }
 public static void main(String[] args)throws Exception{
   req(args.length==2,"exact Stage779b-over-712 adapter & class directory");
   try(var z=new ZipFile(args[0])){
      byte[] p=ExactClassComposition.read(z,C+".class"),o=ExactClassComposition.read(z,OWNER+".class");
      req(ExactClassComposition.sha(p).equals("7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731"),"frozen legacy journal");
      req(ExactClassComposition.sha(o).equals("aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f"),"actual Stage779b helper");
      prove(p,Path.of(args[1],C+".class"),false);prove(o,Path.of(args[1],OWNER+".class"),true);
   }
 }
}
