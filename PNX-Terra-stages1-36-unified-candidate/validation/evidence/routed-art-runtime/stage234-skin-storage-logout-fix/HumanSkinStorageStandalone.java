package org.powernukkitx.entity;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import org.jose4j.jwt.JwtClaims;
import org.cloudburstmc.protocol.bedrock.data.skin.*;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.network.process.auth.ClientSkinData;
import org.powernukkitx.utils.SkinUtils;
public final class HumanSkinStorageStandalone {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args){
  var c=new JwtClaims();c.setStringClaim("SkinId","LocalFixture");
  c.setClaim("SkinImageWidth",64);c.setClaim("SkinImageHeight",64);c.setStringClaim("SkinData",Base64.getEncoder().encodeToString(new byte[64*64*4]));
  c.setStringClaim("SkinResourcePatch",Base64.getEncoder().encodeToString("{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}".getBytes(StandardCharsets.UTF_8)));
  var skin=ClientSkinData.readSkin(c);System.out.println("skin="+(skin!=null)+" valid="+(skin!=null&&SkinUtils.isValid(skin))+" geometry="+(skin==null?"nullskin":String.valueOf(skin.getGeometryData()))+" animation="+(skin==null?"nullskin":String.valueOf(skin.getAnimationData())));must(skin!=null&&SkinUtils.isValid(skin)&&skin.getGeometryData()==null,"fixture valid and geometry absent");
  var nbt=new CompoundTag();HumanSkinStorage.writeOptionalFields(nbt,skin);must(!nbt.contains("GeometryData"),"absent geometry preserved");if(skin.getAnimationData()==null)must(!nbt.contains("SkinAnimationData"),"absent animation preserved");
  var rich=Skin.builder().skinId("Fixture2").skinData(ImageData.of(64,64,new byte[64*64*4])).skinResourcePatch("{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}").capeData(ImageData.EMPTY).capeId("fixtureCape").geometryData("{\"geometry\":\"цветок\"}").animationData("{\"anim\":\"🌸\"}").armSize("wide").skinColor("#C4B6D7").playFabId("local-fixture").build();var b=new CompoundTag();HumanSkinStorage.writeOptionalFields(b,rich);must(java.util.Arrays.equals(rich.getGeometryData().getBytes(StandardCharsets.UTF_8),b.getByteArray("GeometryData"))&&java.util.Arrays.equals(rich.getAnimationData().getBytes(StandardCharsets.UTF_8),b.getByteArray("SkinAnimationData"))&&b.getString("PlayFabId").equals("local-fixture"),"present exact");
  System.out.println("HUMAN_SKIN_OPTIONAL_STORAGE_PASS classic absent, populated byte-exact");
 }
}
