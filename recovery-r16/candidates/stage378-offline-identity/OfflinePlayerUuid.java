package org.powernukkitx;
import org.powernukkitx.network.process.auth.ProxyAuthProvider;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.UUID;
import java.util.Objects;
/** Server-local offline name identity. This is not authentication.
 * Keep verified Xbox and explicitly installed proxy identity behavior exact;
 * never derive a signed Xbox data key from an unverified direct login.
 * Offline names remain spoofable when the operator explicitly disables auth.
 * Fresh-world candidate; no automatic migration from the former shared blank-XUID UUID. */
public final class OfflinePlayerUuid {
 private OfflinePlayerUuid(){}
 public static UUID choose(boolean signed,boolean proxy,String resolvedXuid,String displayName){
  if(signed||proxy)return Server.uuidFromXUID(resolvedXuid);
  String name=Objects.requireNonNull(displayName,"offline display name").toLowerCase(Locale.ENGLISH);
  if(name.isBlank())throw new IllegalArgumentException("blank offline display name");
  return UUID.nameUUIDFromBytes(("pnx-offline-name-v1:"+name).getBytes(StandardCharsets.UTF_8));
 }
 public static UUID fromInfo(Player.PlayerInfo info,ProxyAuthProvider proxy){
  return choose(info.isXboxAuth(),proxy!=null,Server.resolveXuid(info,proxy),info.getIdentityClaims().extraData.displayName);
 }
 public static UUID fromPlayer(Player player){return fromInfo(player.getPlayerInfo(),player.getServer().getProxyAuthProvider());}
}
