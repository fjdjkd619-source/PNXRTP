package org.powernukkitx.terra.crosschunk.identity;
import java.io.IOException;
import java.nio.file.*;
import java.util.Objects;

/** Independent actual pack fingerprint and bounded replacement controls. */
public final class GenerationInputFingerprintContract {
 public static void main(String[] args)throws Exception{
  if(args.length!=3)throw new IllegalArgumentException("real pack root, expected digest, new test dir");
  var actual=GenerationInputFingerprint.capture(Path.of(args[0]));
  if(!actual.contentSha256().equals(args[1])||actual.files()!=1591)throw new AssertionError("actual pack digest mismatch "+actual);
  Path r=Files.createDirectory(Path.of(args[2]));Files.writeString(r.resolve("pack.yml"),"pack1");Files.createDirectories(r.resolve("nested"));Files.writeString(r.resolve("nested/a.tesf"),"foo");
  var a=GenerationInputFingerprint.capture(r);var b=GenerationInputFingerprint.capture(r);
  if(!a.equals(b))throw new AssertionError("stable input differs");
  Path original=r.resolve("nested/a.tesf"), replacement=r.resolve("nested/b.tmp");
  Files.writeString(replacement,"foo");Files.move(replacement,original,StandardCopyOption.REPLACE_EXISTING);
  var c=GenerationInputFingerprint.capture(r);if(!a.contentSha256().equals(c.contentSha256())||a.loadStampSha256().equals(c.loadStampSha256()))throw new AssertionError("identical byte replacement not detected");
  Files.writeString(original,"bar");var d=GenerationInputFingerprint.capture(r);if(c.contentSha256().equals(d.contentSha256()))throw new AssertionError("changed content accepted");
  Files.createSymbolicLink(r.resolve("link"),original);boolean refused=false;try{GenerationInputFingerprint.capture(r);}catch(IOException expected){refused=true;}if(!refused)throw new AssertionError("link was accepted");Files.delete(r.resolve("link"));
  var linked=r.resolveSibling(r.getFileName()+"-symlink");Files.createSymbolicLink(linked,r);
  refused=false;try{GenerationInputFingerprint.capture(linked);}catch(IOException expected){refused=true;}if(!refused)throw new AssertionError("symlink root was accepted");Files.delete(linked);
  Path single=r.resolve("file-config.yml");Files.writeString(single,"exact bytes");
  var fileA=GenerationInputFingerprint.captureFile(single);
  if(!fileA.equals(GenerationInputFingerprint.captureFile(single))||fileA.files()!=1||fileA.bytes()!=11)throw new AssertionError("single file identity changed");
  Path fileReplacement=r.resolve("file-config.tmp");Files.writeString(fileReplacement,"exact bytes");Files.move(fileReplacement,single,StandardCopyOption.REPLACE_EXISTING);
  var fileB=GenerationInputFingerprint.captureFile(single);
  if(!fileA.contentSha256().equals(fileB.contentSha256())||fileA.loadStampSha256().equals(fileB.loadStampSha256()))throw new AssertionError("same-byte single file replacement accepted");
  Files.writeString(single,"new bytes");var fileC=GenerationInputFingerprint.captureFile(single);
  if(fileB.contentSha256().equals(fileC.contentSha256()))throw new AssertionError("single file content substitution accepted");
  Path fileLink=r.resolve("file-link");Files.createSymbolicLink(fileLink,single);
  refused=false;try{GenerationInputFingerprint.captureFile(fileLink);}catch(IOException expected){refused=true;}if(!refused)throw new AssertionError("single file symlink accepted");Files.delete(fileLink);
  System.out.println("GENERATION_INPUT_FINGERPRINT_PASS real="+actual+" exact manifest, stable repeat, same-byte replacement, changed content, symlink/ancestry red controls; single-file stable/replacement/change/link");
 }
}
