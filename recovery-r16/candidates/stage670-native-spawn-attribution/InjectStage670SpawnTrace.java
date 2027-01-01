import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;

/** Add only exact observation calls, preserving stack values and all native branches. */
public final class InjectStage670SpawnTrace implements Opcodes {
 static final String P="org/powernukkitx/Player",L="org/powernukkitx/level/Level",
  Q="org/powernukkitx/level/Position",V="org/powernukkitx/math/Vector3",
  S="org/powernukkitx/Server",H="org/powernukkitx/Stage670SpawnTrace";
 static final String PD="L"+P+";",LD="L"+L+";",QD="L"+Q+";",VD="L"+V+";";
 static final String FOUR="("+VD+"IZZ)"+QD, COLUMN="("+VD+"Z)"+QD, ZERO="()"+QD,
  NEW="(Ljava/util/UUID;)Lorg/powernukkitx/Server$PlayerDataRecord;";
 static final Map<String,String> PLAYER_METHODS=Map.of("initEntity","()V","processLogin","()V","resolveInitialRespawnPosition",ZERO,
   "isInitialRespawnAreaReady","()Z","sendInitialRespawnReady","()V","isInitialSpawnReady","()Z","doFirstSpawn","()V","checkNetwork","()V");
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static byte[] read(ZipFile z,String n)throws Exception{
  var e=z.getEntry(n+".class");if(e==null)throw new IllegalStateException("missing "+n);
  try(var in=z.getInputStream(e)){return in.readAllBytes();}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException("Stage670 "+m);}
 static byte[] methodImage(byte[] cls,String n,String d){
  var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"Stage670MethodImage",null,"java/lang/Object",null);int[] k={0};
  new ClassReader(cls).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String name,String desc,String sig,String[] ex){
    if(!name.equals(n)||!desc.equals(d))return null;k[0]++;return w.visitMethod(a,name,desc,sig,ex);
   }
  },0);need(k[0]==1,"method image "+n+" count="+k[0]);w.visitEnd();return w.toByteArray();
 }
 static SortedMap<String,byte[]> constructors(byte[] cls){
  var out=new TreeMap<String,byte[]>();
  new ClassReader(cls).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    if(n.equals("<init>")&&d.endsWith("L"+P+"$PlayerInfo;)V")){
     need(!out.containsKey(d),"duplicate Player identity constructor");
     out.put(d,methodImage(cls,n,d));
    }
    return null;
   }
  },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
  need(!out.isEmpty(),"missing Player identity constructor");return out;
 }
 static void provePlayerReplay(byte[] frozen,byte[] fixture){
  for(var m:PLAYER_METHODS.entrySet())
   need(Arrays.equals(methodImage(frozen,m.getKey(),m.getValue()),methodImage(fixture,m.getKey(),m.getValue())),
        "prior identity overlay altered lifecycle "+m.getKey());
  var base=constructors(frozen);var replay=constructors(fixture);
  need(base.keySet().equals(replay.keySet()),"identity constructor descriptor changed");
  long changed=base.keySet().stream().filter(k->!Arrays.equals(base.get(k),replay.get(k))).count();
  need(changed==1,"expected one prior native identity constructor rewrite: "+changed);
 }
 static void provePlayerAfter(byte[] fixture,byte[] candidate){
  var a=constructors(fixture);var b=constructors(candidate);
  need(a.keySet().equals(b.keySet()),"candidate identity constructor set changed");
  for(String d:a.keySet())need(Arrays.equals(a.get(d),b.get(d)),"spawn trace altered prior Player identity constructor "+d);
 }
 static void proveOther(byte[] server,byte[] serverFrozen,byte[] vec){
  need(Arrays.equals(methodImage(server,"newPlayerData",NEW),methodImage(serverFrozen,"newPlayerData",NEW)),
      "newPlayerData changed by prior identity overlay");
  int[] k={0,0,0,0,0};
  new ClassReader(server).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    if(!n.equals("newPlayerData")||!d.equals(NEW))return null;k[0]++;
    return new MethodVisitor(ASM9){
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      if(o.equals(L)&&m.equals("getSafeSpawn")&&desc.equals(ZERO))k[1]++;
     }
    };
   }
  },0);
  new ClassReader(vec).accept(new ClassVisitor(ASM9){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    if(!n.equals("setY")||!d.equals("(D)"+VD))return null;k[2]++;
    return new MethodVisitor(ASM9){
     @Override public void visitFieldInsn(int op,String o,String m,String desc){if(op==PUTFIELD&&o.equals(V)&&m.equals("y")&&desc.equals("D"))k[3]++;}
     @Override public void visitInsn(int op){if(op==ARETURN)k[4]++;}
    };
   }
  },0);need(Arrays.equals(k,new int[]{1,1,1,1,1}),"native data/setY anchors "+Arrays.toString(k));
 }
 static class Hook extends MethodVisitor{
  Hook(MethodVisitor v){super(ASM9,v);}
  void player(String kind){super.visitVarInsn(ALOAD,0);super.visitLdcInsn(kind);super.visitMethodInsn(INVOKESTATIC,H,"player","("+PD+"Ljava/lang/String;)V",false);}
  void levelInput(String kind,boolean arg){
   super.visitVarInsn(ALOAD,0);
   if(arg)super.visitVarInsn(ALOAD,1);else super.visitInsn(ACONST_NULL);
   super.visitLdcInsn(kind);super.visitMethodInsn(INVOKESTATIC,H,"levelEntry","("+LD+VD+"Ljava/lang/String;)V",false);
  }
  void result(String kind){
   super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);super.visitLdcInsn(kind);
   super.visitMethodInsn(INVOKESTATIC,H,"resolved","("+QD+PD+"Ljava/lang/String;)V",false);
  }
  void boolResult(String method){
   super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);
   super.visitMethodInsn(INVOKESTATIC,H,method,"(Z"+PD+")V",false);
  }
  void levelResult(String kind,boolean arg){
   super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);
   if(arg)super.visitVarInsn(ALOAD,1);else super.visitInsn(ACONST_NULL);
   super.visitLdcInsn(kind);
   super.visitMethodInsn(INVOKESTATIC,H,"levelResult","("+QD+LD+VD+"Ljava/lang/String;)V",false);
  }
  void highest(String kind){
   super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);super.visitVarInsn(ALOAD,1);super.visitLdcInsn(kind);
   super.visitMethodInsn(INVOKESTATIC,H,"highest","(I"+LD+VD+"Ljava/lang/String;)V",false);
  }
  void setY(String kind){
   // Keep the original returned Vector3 on stack; an extra copy is observed only.
   super.visitInsn(DUP);super.visitVarInsn(ALOAD,0);super.visitInsn(SWAP);super.visitLdcInsn(kind);
   super.visitMethodInsn(INVOKESTATIC,H,"levelEntry","("+LD+VD+"Ljava/lang/String;)V",false);
  }
 }
 static byte[] player(byte[] old){
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
  var seen=new LinkedHashMap<String,Integer>();var calls=new LinkedHashMap<String,Integer>();
  var targets=PLAYER_METHODS;
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var v=super.visitMethod(a,n,d,sig,ex);
    if(!d.equals(targets.get(n)))return v;need(!seen.containsKey(n),"duplicate player "+n);seen.put(n,0);
    return new Hook(v){
     @Override public void visitCode(){
      super.visitCode();
      if(n.equals("resolveInitialRespawnPosition"))player("RESOLVE_ENTRY");
      if(n.equals("sendInitialRespawnReady"))player("READY_ENTRY");
      if(n.equals("doFirstSpawn"))player("FIRST_ENTRY");
     }
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      boolean anchor=(n.equals("resolveInitialRespawnPosition")&&o.equals(L)&&m.equals("getSafeSpawn")&&desc.equals("("+VD+")"+QD))
       ||(n.equals("isInitialRespawnAreaReady")&&o.equals(L)&&m.equals("isAreaLoaded"))
       ||((n.equals("sendInitialRespawnReady")||n.equals("doFirstSpawn"))&&o.equals(P)&&m.equals("resolveInitialRespawnPosition"))
       ||(n.equals("doFirstSpawn")&&o.equals(P)&&m.equals("teleport"))
       ||(n.equals("checkNetwork")&&o.equals(P)&&Set.of("isInitialRespawnAreaReady","sendInitialRespawnReady","isInitialSpawnReady","doFirstSpawn").contains(m));
      if(anchor)calls.merge(n+":"+m,1,Integer::sum);
      super.visitMethodInsn(op,o,m,desc,itf);
     }
     @Override public void visitInsn(int op){
      if(op==RETURN||op==ARETURN||op==IRETURN){
       int i=seen.merge(n,1,Integer::sum);
       switch(n){
        case "initEntity" -> player("INIT_RETURN");
        case "processLogin" -> player("LOGIN_RETURN_"+i);
        case "resolveInitialRespawnPosition" -> result("RESOLVE_RETURN_"+i);
        case "isInitialRespawnAreaReady" -> boolResult("area");
        case "sendInitialRespawnReady" -> player("READY_RETURN_"+i);
        case "isInitialSpawnReady" -> boolResult("spawnReady");
        case "doFirstSpawn" -> player("FIRST_RETURN");
        default -> {}
       }
      }
      super.visitInsn(op);
     }
    };
   }
  },0);
  // Source-exact expected return sites in the pinned lifecycle methods.
  Map<String,Integer> expected=Map.of("initEntity",1,"processLogin",5,"resolveInitialRespawnPosition",2,
    "isInitialRespawnAreaReady",1,"sendInitialRespawnReady",2,"isInitialSpawnReady",1,"doFirstSpawn",1);
  for(var e:expected.entrySet())need(Objects.equals(seen.get(e.getKey()),e.getValue()),"player return sites "+seen);
  need(seen.size()==8&&seen.containsKey("checkNetwork"),"player methods "+seen);
  need(calls.equals(Map.of("resolveInitialRespawnPosition:getSafeSpawn",1,"isInitialRespawnAreaReady:isAreaLoaded",1,
    "sendInitialRespawnReady:resolveInitialRespawnPosition",1,"doFirstSpawn:resolveInitialRespawnPosition",1,"doFirstSpawn:teleport",1,
    "checkNetwork:isInitialRespawnAreaReady",1,"checkNetwork:sendInitialRespawnReady",1,"checkNetwork:isInitialSpawnReady",1,
    "checkNetwork:doFirstSpawn",1)), "player anchors "+calls);
  System.out.println("P121_STAGE670_PLAYER_CLASS_ANCHORS returns="+seen+" calls="+calls);
  return w.toByteArray();
 }
 static byte[] level(byte[] old){
  var r=new ClassReader(old);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);var seen=new LinkedHashMap<String,Integer>();var calls=new LinkedHashMap<String,Integer>();
  r.accept(new ClassVisitor(ASM9,w){
   @Override public MethodVisitor visitMethod(int a,String n,String d,String sig,String[] ex){
    var v=super.visitMethod(a,n,d,sig,ex);
    String label=n.equals("getSafeSpawn")&&d.equals(ZERO)?"SAFE_ZERO":
                  n.equals("getSafeSpawn")&&d.equals(FOUR)?"SAFE_RECURSIVE":
                  n.equals("getSafeSpawnAtColumn")&&d.equals(COLUMN)?"SAFE_COLUMN":null;
    if(label==null)return v;need(!seen.containsKey(label),"duplicate level "+label);seen.put(label,0);
    boolean arg=!label.equals("SAFE_ZERO");
    return new Hook(v){
     @Override public void visitCode(){super.visitCode();levelInput(label+"_ENTRY",arg);}
     @Override public void visitMethodInsn(int op,String o,String m,String desc,boolean itf){
      super.visitMethodInsn(op,o,m,desc,itf);
      if(arg&&o.equals(L)&&m.equals("getHighestBlockAt")&&desc.equals("(II)I")){
       calls.merge(label+":highest",1,Integer::sum);highest(label+"_HIGHEST");
      }
      if(arg&&o.equals(V)&&m.equals("setY")&&desc.equals("(D)"+VD)){
       calls.merge(label+":setY",1,Integer::sum);setY(label+"_AFTER_SET_Y");
      }
     }
     @Override public void visitInsn(int op){
      if(op==ARETURN)levelResult(label+"_RETURN_"+seen.merge(label,1,Integer::sum),arg);
      super.visitInsn(op);
     }
    };
   }
  },0);
  need(seen.equals(Map.of("SAFE_ZERO",3,"SAFE_RECURSIVE",6,"SAFE_COLUMN",6)), "level return sites "+seen);
  need(calls.equals(Map.of("SAFE_RECURSIVE:highest",1,"SAFE_RECURSIVE:setY",1,"SAFE_COLUMN:highest",1,"SAFE_COLUMN:setY",1)), "level height anchors "+calls);
  System.out.println("P121_STAGE670_LEVEL_CLASS_ANCHORS returns="+seen+" calls="+calls);
  return w.toByteArray();
 }
 public static void main(String[] args)throws Exception{
  need(args.length==4,"frozen core jar, fixture core jar, output directory, independent Stage378 replay directory");
  Path original=Path.of(args[0]);need(sha(Files.readAllBytes(original)).equals("0d0049bd76811b4491a86db4740227f48ca1309b8ed37294bfa732698fd6651f"),"frozen jar hash");
  try(var frozen=new ZipFile(original.toFile());var fixture=new ZipFile(args[1])){
   // Stage378 is installed before auth fixture construction. Replay its independently pinned
   // source against the whole-jar-pinned frozen input. Never trust a fixture-derived expected hash.
   byte[] frozenPlayer=read(frozen,P),frozenServer=read(frozen,S),p=read(fixture,P),server=read(fixture,S);
   need(sha(frozenPlayer).equals("a7538f964dfca2a51b5817aadca0e9c1b7504460dcb6fb252873882868944564"),"frozen Player pin");
   need(sha(frozenServer).equals("2890746a6c07c92aa06e1872a13f475e3d270787711befdaf904a113d320be1b"),"frozen Server pin");
   Path replay=Path.of(args[3]);
   for(String n:List.of(P,S)){
    byte[] expected=Files.readAllBytes(replay.resolve(n+".class")),actual=read(fixture,n);
    need(Arrays.equals(expected,actual),"fixture does not match independent Stage378 replay "+n+" expected="+sha(expected)+" actual="+sha(actual));
   }
   for(String n:List.of(L,V))need(Arrays.equals(read(frozen,n),read(fixture,n)),"unexpected original class overlay "+n);
   need(fixture.getEntry(H+".class")==null,"helper already present");
   provePlayerReplay(frozenPlayer,p);
   proveOther(server,frozenServer,read(fixture,V));
   byte[] l=read(fixture,L),pp=player(p),ll=level(l);
   provePlayerAfter(p,pp);
   for(var e:Map.of(P,pp,L,ll).entrySet()){
    Path target=Path.of(args[2],e.getKey()+".class");Files.createDirectories(target.getParent());Files.write(target,e.getValue());
   }
   System.out.println("P121_STAGE670_BYTECODE actualFrozenPlayer="+sha(frozenPlayer)+" stage378PlayerReplay="+sha(p)+" nativePlayerAfter="+sha(pp)
    +" stage378ServerReplay="+sha(server)+" actualFrozenLevel="+sha(l)+" nativeLevelAfter="+sha(ll)+" vector="+sha(read(fixture,V))
    +" serverNewDataMethodExact=true playerLifecycleMethodsExact=8 identityConstructorPreserved=true unchangedLevelVector=true");
  }
 }
}
