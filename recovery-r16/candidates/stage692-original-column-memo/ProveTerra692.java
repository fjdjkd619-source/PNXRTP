import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.security.MessageDigest;
import org.objectweb.asm.*;

/** Stage680 frozen-class preimages, full non-debug canonical equivalence and exact allowed delta. */
public final class ProveTerra692 implements Opcodes {
    static final String P="org/powernukkitx/terra/TerraGenerator";
    static final String FIELD="generationBiomeProvider";
    static final String FIELD_DESC="Lcom/dfsek/terra/api/world/biome/generation/BiomeProvider;";
    static final Set<String> METHODS=Set.of(
            "<init>(Lorg/powernukkitx/level/DimensionData;Ljava/util/Map;)V",
            "immutableBaseTerrainForPlacement(II)Lorg/powernukkitx/terra/TerraGenerator$BaseTerrain;");
    static final Map<String,String> PINS=Map.ofEntries(
            Map.entry(P+".class","30ec5a24698b905798b2bc3c1b2ebd22e05f117397fd09da092c65529c8283cb"),
            Map.entry(P+"$1.class","e58060baaaeca8ac9d844c7782d45ef3b0f5ca9063c4af7424f01e60175fe1df"),
            Map.entry(P+"$2.class","641c8f674ca2d58c8e11c2c726bef0b8b316a4a25cafa29cbd2f32eed589ef24"),
            Map.entry(P+"$3.class","fe5140bad06c4395b8f87a38d747d15b61c37aa74bad62bd0bfe85c885748e18"),
            Map.entry(P+"$BaseTerrain.class","5fa56a300fcc08ffe0ad87fc57d3cbbdc7cc1e38f886bfdd34feb75255916a03"),
            Map.entry(P+"$CrossChunkApplyStage.class","747b1501f6017ee4a3d48fd53ddf6a8436ae8aca31babe33ea381cd2c6e8b480"),
            Map.entry(P+"$PopulateStage.class","a3613994b3a44ad4200949cbfa56dd35148f23d0656bf540c084448ddcc45de1"),
            Map.entry(P+"$StructureStage.class","d8a68c802dc1c774697b62ddda4e97d70a0a646d50115e612658830e3e11fac6"),
            Map.entry(P+"$TerraBiomeResult.class","0406315aac2dd4d7f81171fe507b4fa3ca8555730b003fb9b9d32f237cef98ea"),
            Map.entry(P+"$TerrainStage.class","2b656b052e295231740d9de7ea782bbc2cc8f0336d01c943292dcc97e1165858"));
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static void need(boolean t,String msg){if(!t)throw new IllegalStateException(msg);}
    static byte[] read(ZipFile jar,String n)throws Exception{
        var e=jar.getEntry(n);need(e!=null,"missing "+n);
        try(var in=jar.getInputStream(e)){return in.readAllBytes();}
    }
    static byte[] canonical(byte[] in,Set<String> omit,boolean omitCacheField){
        var w=new ClassWriter(0);
        new ClassReader(in).accept(new ClassVisitor(ASM9,w){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                return omit.contains(n+d)?null:super.visitMethod(a,n,d,s,e);
            }
            @Override public FieldVisitor visitField(int a,String n,String d,String s,Object v){
                if(omitCacheField&&FIELD.equals(n)){
                    need(d.equals(FIELD_DESC)&&a==(ACC_PRIVATE|ACC_FINAL)&&s==null&&v==null,"unexpected cache field");
                    return null;
                }
                return super.visitField(a,n,d,s,v);
            }
            @Override public void visitAttribute(Attribute a){throw new IllegalStateException("unknown class attribute "+a.type);}
        },ClassReader.SKIP_DEBUG);
        return w.toByteArray();
    }
    static Map<String,List<String>> parameters(byte[] in){
        Map<String,List<String>> out=new TreeMap<>();
        new ClassReader(in).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                var values=new ArrayList<String>();need(out.put(n+d,values)==null,"duplicate method");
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
    static Map<String,byte[]> images(byte[] in){
        Map<String,ClassWriter> map=new TreeMap<>();
        new ClassReader(in).accept(new ClassVisitor(ASM9){
            @Override public MethodVisitor visitMethod(int a,String n,String d,String s,String[] e){
                var w=new ClassWriter(0);w.visit(V21,ACC_PUBLIC,"MethodImage",null,"java/lang/Object",null);
                need(map.put(n+d,w)==null,"duplicate method");return w.visitMethod(a,n,d,s,e);
            }
        },ClassReader.SKIP_DEBUG);
        Map<String,byte[]> out=new TreeMap<>();
        for(var e:map.entrySet()){e.getValue().visitEnd();out.put(e.getKey(),e.getValue().toByteArray());}
        return out;
    }
    static Set<String> files(Path root)throws Exception{
        Set<String> out=new TreeSet<>();
        try(var stream=Files.walk(root)){
            for(Path p:stream.filter(Files::isRegularFile).toList()){
                String n=root.relativize(p).toString().replace('\\','/');
                if(n.startsWith(P)&&n.endsWith(".class"))out.add(n);
            }
        }
        return out;
    }
    public static void main(String[] args)throws Exception{
        need(args.length==3,"frozen adapter baseline donor candidate donor");
        Path baseline=Path.of(args[1]),candidate=Path.of(args[2]);
        Set<String> baselineFiles=files(baseline),candidateFiles=files(candidate);
        need(baselineFiles.equals(PINS.keySet())&&candidateFiles.equals(PINS.keySet()),"generator/nested class set changed: frozen="+new TreeSet<>(PINS.keySet())+" baseline="+baselineFiles+" candidate="+candidateFiles);
        try(var jar=new ZipFile(args[0])){
            for(String n:new TreeSet<>(PINS.keySet())){
                byte[] original=read(jar,n),base=Files.readAllBytes(baseline.resolve(n)),next=Files.readAllBytes(candidate.resolve(n));
                need(sha(original).equals(PINS.get(n)),"wrong frozen Stage680 class "+n);
                need(parameters(original).equals(parameters(base))&&parameters(original).equals(parameters(next)),"parameter/method set differs "+n);
                need(Arrays.equals(canonical(original,Set.of(),false),canonical(base,Set.of(),false)),"recompiled exact Stage680 source differs "+n);
                if(n.equals(P+".class")){
                    var a=images(original);var b=images(next);
                    Set<String> changes=new TreeSet<>();
                    for(String k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))changes.add(k);
                    need(changes.equals(METHODS),"unexpected generator method delta: "+changes);
                    int[] cacheField={0};
                    new ClassReader(next).accept(new ClassVisitor(ASM9){
                        @Override public FieldVisitor visitField(int a,String name,String desc,String s,Object v){
                            if(name.equals(FIELD))cacheField[0]++;
                            return null;
                        }
                    },ClassReader.SKIP_CODE);
                    need(cacheField[0]==1,"missing/duplicate cache field");
                    need(Arrays.equals(canonical(original,METHODS,false),canonical(next,METHODS,true)),"unrelated generator canonical class difference");
                    System.out.println("P121_STAGE692_GENERATOR_EXACT original="+sha(original)+" candidate="+sha(next)+" changed="+changes);
                }else if(n.equals(P+"$TerrainStage.class")){
                    var a=images(original);var b=images(next);
                    Set<String> changes=new TreeSet<>();
                    for(String k:a.keySet())if(!Arrays.equals(a.get(k),b.get(k)))changes.add(k);
                    Set<String> expected=Set.of("apply(Lorg/powernukkitx/level/generator/ChunkGenerateContext;)V");
                    need(changes.equals(expected),"unexpected TerrainStage method delta: "+changes);
                    need(Arrays.equals(canonical(original,expected,false),canonical(next,expected,false)),"unrelated TerrainStage difference");
                    System.out.println("P121_STAGE692_TERRAIN_EXACT original="+sha(original)+" candidate="+sha(next)+" changed="+changes);
                }else {
                    need(Arrays.equals(canonical(original,Set.of(),false),canonical(next,Set.of(),false)),"unrelated nested semantic difference "+n);
                    System.out.println("P121_STAGE692_NESTED_EXACT retainedFrozen="+n+" sha="+sha(original));
                }
            }
        }
    }
}
