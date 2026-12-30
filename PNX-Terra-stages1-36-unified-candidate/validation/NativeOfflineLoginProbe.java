import io.netty.bootstrap.Bootstrap;
import io.netty.channel.Channel;
import io.netty.channel.nio.NioEventLoopGroup;
import org.cloudburstmc.netty.channel.nethernet.NetherNetChannelFactory;
import org.cloudburstmc.netty.channel.nethernet.config.NetherChannelOption;
import org.cloudburstmc.netty.channel.nethernet.signaling.*;
import org.cloudburstmc.netty.util.nethernet.OperatorIdentity;
import org.cloudburstmc.netty.util.nethernet.TokenTrust;
import org.cloudburstmc.protocol.bedrock.*;
import org.cloudburstmc.protocol.bedrock.codec.v2225.Bedrock_v2225;
import org.cloudburstmc.protocol.bedrock.data.*;
import org.cloudburstmc.protocol.bedrock.data.auth.PlayerAuthenticationType;
import org.jose4j.jwt.JwtClaims;
import org.jose4j.jws.JsonWebSignature;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import java.util.*;
import org.cloudburstmc.protocol.bedrock.netty.codec.compression.CompressionCodec;
import org.cloudburstmc.protocol.bedrock.netty.codec.packet.*;
import org.cloudburstmc.protocol.bedrock.netty.initializer.*;
import org.cloudburstmc.protocol.bedrock.packet.*;
import org.cloudburstmc.protocol.common.PacketSignal;
import org.powernukkitx.network.FlushablePeer;
import org.powernukkitx.network.nethernet.NetherNetFrameCodec;
import tel.schich.libdatachannel.LibDataChannelArchDetect;
import java.net.*;
import java.nio.file.*;
import java.util.concurrent.*;

/** Correct 1.26.60 local NetherNet HTTP/WebRTC transport probe.
 * Pins the exact public identity of a marked disposable local server and
 * uses a separate self-signed probe identity. No credentials or real player
 * authentication. Uses only the explicitly offline marked loopback fixture; stops at ResourcePacksInfo.
 */
public final class NativeOfflineLoginProbe {
 private static String sign(java.security.KeyPair key,JwtClaims c)throws Exception {
    var sig=new JsonWebSignature();sig.setAlgorithmHeaderValue("ES384");sig.setKey(key.getPrivate());
    sig.setPayload(c.toJson());return sig.getCompactSerialization();
 }
 private static LoginPacket localLogin(int protocol,String version,int port)throws Exception{
    var gen=KeyPairGenerator.getInstance("EC");gen.initialize(new ECGenParameterSpec("secp384r1"));var key=gen.generateKeyPair();
    // Fresh self-signed local test identity only. No external account, XUID, or Mojang-issued claim.
    var identity=new JwtClaims();identity.setIssuedAtToNow();identity.setExpirationTimeMinutesInTheFuture(5);
    identity.setStringClaim("cpk",Base64.getEncoder().encodeToString(key.getPublic().getEncoded()));
    identity.setStringClaim("xname","R16Fixture");identity.setStringClaim("xid","");identity.setStringClaim("mid","");
    var c=new JwtClaims();
    c.setClaim("ClientRandomId",171717171717L);c.setClaim("CompatibleWithClientSideChunkGen",false);
    c.setClaim("CurrentInputMode",InputMode.MOUSE.ordinal());c.setClaim("DefaultInputMode",InputMode.MOUSE.ordinal());
    c.setStringClaim("DeviceId",UUID.randomUUID().toString());c.setStringClaim("DeviceModel","R16 local diagnostic fixture");
    c.setClaim("DeviceOS",BuildPlatform.LINUX.getId());c.setStringClaim("GameVersion",version);
    c.setClaim("GraphicsMode",GraphicsMode.SIMPLE.ordinal());c.setClaim("GuiScale",0);c.setClaim("ClientIsEditorCapable",false);
    c.setStringClaim("LanguageCode","en_US");c.setClaim("MaxViewDistance",4);c.setClaim("MemoryTier",MemoryTier.MID.ordinal());
    c.setStringClaim("PlatformOfflineId","");c.setStringClaim("PlatformOnlineId","");c.setClaim("PlatformType",PlatformType.DESKTOP.ordinal());
    c.setStringClaim("SelfSignedId",UUID.randomUUID().toString());c.setStringClaim("ServerAddress","127.0.0.1:"+port);
    c.setStringClaim("ThirdPartyName","R16Fixture");c.setClaim("TrustedSkin",false);c.setClaim("UIProfile",UserInterfaceProfile.CLASSIC.ordinal());
    c.setClaim("ClientEditorConnectionIntent",0);
    // Original synthetic opaque RGBA checker skin; no third-party art or user data.
    byte[] rgba=new byte[64*64*4];for(int i=0;i<64*64;i++){int j=i*4;rgba[j]=(byte)(((i/64+i%64)%2==0)?110:150);rgba[j+1]=(byte)170;rgba[j+2]=(byte)180;rgba[j+3]=(byte)255;}
    c.setStringClaim("SkinId","R16FixtureSkin");c.setClaim("SkinImageWidth",64);c.setClaim("SkinImageHeight",64);
    c.setStringClaim("SkinData",Base64.getEncoder().encodeToString(rgba));
    c.setStringClaim("SkinResourcePatch",Base64.getEncoder().encodeToString("{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}".getBytes(java.nio.charset.StandardCharsets.UTF_8)));
    var p=new LoginPacket();p.setClientNetworkVersion(protocol);p.setAuthenticationType(PlayerAuthenticationType.SELF_SIGNED);
    p.setChain(List.of());p.setToken(sign(key,identity));p.setClientJwt(sign(key,c));return p;
 }
 public static void main(String[] args)throws Exception{
    if(args.length!=2)throw new IllegalArgumentException("marked fresh server directory and loopback port");
    Path dir=Path.of(args[0]).toRealPath();
    if(!Files.readString(dir.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\n"+dir+"\n"))
       throw new IllegalArgumentException("marked fresh loopback fixture only");
    if(!Files.readString(dir.resolve("pnx.yml")).contains("xboxAuth: false"))throw new IllegalArgumentException("offline fixture only");
    int port=Integer.parseInt(args[1]);var addr=new InetSocketAddress(InetAddress.getLoopbackAddress(),port);
    var codec=Bedrock_v2225.CODEC;var login=localLogin(codec.getProtocolVersion(),codec.getMinecraftVersion(),port);
    var settings=HttpSignalingSettings.DEFAULT.withScheme(HttpSignalingSettings.Scheme.HTTP)
            .withClientInfo(new ClientInfo(codec.getMinecraftVersion(),codec.getProtocolVersion(),7));
    var discovery=NetherNetHTTPClientSignaling.probe(addr,settings).get(10,TimeUnit.SECONDS);
    System.out.printf("NETHERNET_HTTP_ADVERTISEMENT protocol=%d version=%s onlineAuth=%s selfSignedAuth=%s%n",
      discovery.motd().protocol(),discovery.motd().version(),discovery.motd().onlineAuth(),discovery.motd().selfSignedAuth());
    if(discovery.motd().protocol()!=codec.getProtocolVersion())throw new AssertionError("protocol mismatch");
    LibDataChannelArchDetect.initialize();
    var serverKey=OperatorIdentity.fromPem(dir.resolve("keys/identity.pem").toFile(),"localhost").publicKey();
    // Local generated key only. Supported expiring player-transport identity
    // provides the expiration without Xbox/player claims. Stops at NetworkSettings.
    var probeIdentity=OperatorIdentity.generate("local-protocol-probe").forPlayer(null,null);
    var signaling=new NetherNetHTTPClientSignaling(settings);
    var loop=new NioEventLoopGroup(1);
    var received=new CompletableFuture<NetworkSettingsPacket>();var loggedIn=new CompletableFuture<Boolean>();var packs=new CompletableFuture<ResourcePacksInfoPacket>();
    Channel channel=null;
    try {
      var connection=new Bootstrap().group(loop).channelFactory(NetherNetChannelFactory.client(signaling))
       .option(NetherChannelOption.NETHER_CLIENT_IDENTITY,probeIdentity)
       .option(NetherChannelOption.NETHER_CLIENT_SERVER_TRUST,TokenTrust.pinnedTo(serverKey))
       .option(NetherChannelOption.NETHER_CLIENT_HANDSHAKE_TIMEOUT_MS,15000)
       .handler(new BedrockClientInitializer(){
         @Override protected void preInitChannel(Channel c){
           c.attr(PacketDirection.ATTRIBUTE).set(PacketDirection.SERVER_BOUND);
           c.pipeline().addLast(NetherNetFrameCodec.NAME,NetherNetFrameCodec.INSTANCE)
             .addLast(CompressionCodec.NAME,new CompressionCodec(
                 BedrockChannelInitializer.getCompression(PacketCompressionAlgorithm.ZLIB,codec.getRaknetProtocolVersion(),true),false));
         }
         @Override protected void initPacketCodec(Channel c){c.pipeline().addLast(BedrockPacketCodec.NAME,new BedrockPacketCodec_v3(false));}
         @Override protected BedrockPeer createPeer(Channel c){return new FlushablePeer(c,this::createSession){
             @Override public int getRakVersion(){return codec.getRaknetProtocolVersion();}
         };}
         @Override protected void initSession(BedrockClientSession session){
             session.setCodec(codec);
             session.setPacketHandler(new BedrockPacketHandler(){
                 @Override public PacketSignal handle(NetworkSettingsPacket p){
                    received.complete(p);session.setCompression(p.getCompressionAlgorithm());session.sendPacket(login);
                    System.out.println("LOCAL_OFFLINE_LOGIN_SENT");
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(PlayStatusPacket p){
                    System.out.println("LOCAL_PLAY_STATUS "+p.getStatus());
                    if(p.getStatus()==PlayStatus.LOGIN_SUCCESS)loggedIn.complete(true);
                    else if(p.getStatus().name().startsWith("LOGIN_FAILED"))loggedIn.completeExceptionally(new IllegalStateException("login refused: "+p.getStatus()));
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(ResourcePacksInfoPacket p){packs.complete(p);return PacketSignal.HANDLED;}
                 @Override public void onDisconnect(String reason){var e=new IllegalStateException(reason);received.completeExceptionally(e);loggedIn.completeExceptionally(e);packs.completeExceptionally(e);}
             });
             RequestNetworkSettingsPacket request=new RequestNetworkSettingsPacket();request.setClientNetworkVersion(codec.getProtocolVersion());
             session.sendPacket(request);
             System.out.println("NETHERNET_REQUEST_NETWORK_SETTINGS_SENT");
         }
       }).connect(addr);
      channel=connection.channel();connection.get(22,TimeUnit.SECONDS);
      var packet=received.get(15,TimeUnit.SECONDS);
      System.out.printf("NETHERNET_NETWORK_SETTINGS_PASS algorithm=%s threshold=%d%n",packet.getCompressionAlgorithm(),packet.getCompressionThreshold());
      if(!loggedIn.get(25,TimeUnit.SECONDS))throw new AssertionError("offline login not accepted");
      var info=packs.get(10,TimeUnit.SECONDS);
      System.out.println("LOCAL_OFFLINE_LOGIN_RESOURCE_PACK_INFO_PASS count="+info.getResourcePacks().size()+" required="+info.isResourcePackRequired());
    } finally {if(channel!=null)channel.close().syncUninterruptibly();signaling.close();loop.shutdownGracefully(0,2,TimeUnit.SECONDS).syncUninterruptibly();}
 }
}
