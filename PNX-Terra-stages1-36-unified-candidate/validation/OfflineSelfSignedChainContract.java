import org.powernukkitx.network.process.auth.OfflineSelfSignedChain;
import org.cloudburstmc.protocol.bedrock.data.auth.PlayerAuthenticationType;
import org.jose4j.jws.JsonWebSignature;
import org.jose4j.json.JsonUtil;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import java.util.*;

public final class OfflineSelfSignedChainContract {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static KeyPair key(String curve)throws Exception {var g=KeyPairGenerator.getInstance("EC");g.initialize(new ECGenParameterSpec(curve));return g.generateKeyPair();}
    static String cert(KeyPair signed,PublicKey header,PublicKey claim,UUID uuid)throws Exception{
        var j=new JsonWebSignature();j.setAlgorithmHeaderValue("ES384");j.setHeader("x5u",Base64.getEncoder().encodeToString(header.getEncoded()));
        j.setPayload(JsonUtil.toJson(Map.of("identityPublicKey",Base64.getEncoder().encodeToString(claim.getEncoded()),"extraData",Map.of("displayName","PNXRTPProbeA","identity",uuid.toString(),"XUID","","titleId",""))));
        j.setKey(signed.getPrivate());return j.getCompactSerialization();
    }
    static void refuse(String jwt)throws Exception {try{OfflineSelfSignedChain.verify(jwt);throw new AssertionError("invalid accepted");}catch(SecurityException|IllegalArgumentException|org.jose4j.lang.JoseException expected){}}
    public static void main(String[] args)throws Exception{
        var a=key("secp384r1");var b=key("secp384r1");var id=UUID.randomUUID();String valid=cert(a,a.getPublic(),a.getPublic(),id);
        var ok=OfflineSelfSignedChain.verify(valid);must(ok.claims().extraData.identity.equals(id)&&ok.identityKey().equals(a.getPublic()),"same locally verified identity");
        must(OfflineSelfSignedChain.supports(false,PlayerAuthenticationType.SELF_SIGNED,"",List.of(valid)),"explicit offline route");
        must(!OfflineSelfSignedChain.supports(true,PlayerAuthenticationType.SELF_SIGNED,"",List.of(valid)),"strict Xbox auth never selected");
        must(!OfflineSelfSignedChain.supports(false,PlayerAuthenticationType.FULL,"",List.of(valid)),"full auth never selected");
        must(!OfflineSelfSignedChain.supports(false,PlayerAuthenticationType.SELF_SIGNED,"token",List.of(valid)),"token path never selected");
        must(!OfflineSelfSignedChain.supports(false,PlayerAuthenticationType.SELF_SIGNED,"",List.of(valid,valid,valid)),"signed chain path never selected");
        refuse(cert(a,a.getPublic(),b.getPublic(),id));refuse(cert(a,b.getPublic(),b.getPublic(),id));
        String[] parts=valid.split("\\.");parts[1]=Base64.getUrlEncoder().withoutPadding().encodeToString("{}".getBytes());refuse(String.join(".",parts));
        refuse("not-a-certificate");
        System.out.println("OFFLINE_SELF_SIGNED_CHAIN_PASS locally verified P384 identity, strict/full/token/3-chain refusal and four adversarial certificate controls");
    }
}
