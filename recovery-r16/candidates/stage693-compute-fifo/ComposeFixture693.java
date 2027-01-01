import java.util.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
public class ComposeFixture693 {
 public static void main(String[] args)throws Exception {
  String s="org/powernukkitx/Server.class";byte[] original,production,fixture;
  try(var a=new ZipFile(args[0]);var b=new ZipFile(args[1]);var c=new ZipFile(args[2])){
   original=ExactClassComposition.read(a,s);production=ExactClassComposition.read(b,s);fixture=ExactClassComposition.read(c,s);
  }
  var p=ExactClassComposition.changed(original,production);var f=ExactClassComposition.changed(original,fixture);
  if(p.size()!=1||!p.iterator().next().startsWith("<init>(")||f.size()!=1||!f.iterator().next().startsWith("updateName(")||!Collections.disjoint(p,f))throw new IllegalStateException("composition mismatch "+p+" "+f);
  String ctor=p.iterator().next();byte[] out=ExactClassComposition.merge(fixture,production,ctor);
  if(!ExactClassComposition.changed(fixture,out).equals(p)||!Arrays.equals(ExactClassComposition.canonical(fixture,p,0),ExactClassComposition.canonical(out,p,0))||!Arrays.equals(ExactClassComposition.images(production).get(ctor),ExactClassComposition.images(out).get(ctor)))throw new IllegalStateException("non-target fixture delta");
  Path file=Path.of(args[3],s);Files.createDirectories(file.getParent());Files.write(file,out);
  System.out.println("P121_STAGE693_FIXTURE_CTOR_EXACT "+ctor+" identity methods="+f);
 }
}
