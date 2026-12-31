package org.powernukkitx;
import java.util.*;
public final class OfflinePlayerUuidContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]args){
  UUID a=OfflinePlayerUuid.choose(false,false,"","R16FixtureA"),b=OfflinePlayerUuid.choose(false,false,"","R16FixtureB");
  must(!a.equals(b),"distinct blank-XUID direct offline names");
  must(a.equals(OfflinePlayerUuid.choose(false,false,"","r16fixturea")),"casefold stable across reconnect");
  must(a.equals(OfflinePlayerUuid.choose(false,false,"claimed-online-xuid","R16FixtureA")),"unverified XUID not data key");
  must(!a.equals(Server.uuidFromXUID("")),"no former shared blank identity");
  var signed=Server.uuidFromXUID("123456789");
  must(signed.equals(OfflinePlayerUuid.choose(true,false,"123456789","R16FixtureA")),"verified Xbox unchanged");
  must(signed.equals(OfflinePlayerUuid.choose(false,true,"123456789","R16FixtureA")),"explicit proxy unchanged");
  must(!signed.equals(OfflinePlayerUuid.choose(false,false,"123456789","R16FixtureA")),"offline namespace separate");
  try{OfflinePlayerUuid.choose(false,false,""," ");throw new AssertionError("blank accepted");}catch(IllegalArgumentException expected){}
  System.out.println("P121_OFFLINE_UUID_CONTRACT_PASS distinct casefold Xbox proxy namespace blank");
 }
}
