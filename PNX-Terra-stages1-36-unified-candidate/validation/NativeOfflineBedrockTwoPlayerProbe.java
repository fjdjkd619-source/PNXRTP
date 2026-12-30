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
import org.cloudburstmc.protocol.bedrock.netty.codec.compression.CompressionCodec;
import org.cloudburstmc.protocol.bedrock.netty.codec.packet.*;
import org.cloudburstmc.protocol.bedrock.netty.initializer.*;
import org.cloudburstmc.protocol.bedrock.packet.*;
import org.cloudburstmc.protocol.common.PacketSignal;
import org.powernukkitx.network.FlushablePeer;
import org.powernukkitx.network.nethernet.NetherNetFrameCodec;
import tel.schich.libdatachannel.LibDataChannelArchDetect;
import org.jose4j.jws.JsonWebSignature;
import org.jose4j.json.JsonUtil;
import com.google.gson.JsonParser;
import java.net.*;
import java.nio.file.*;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.ZipFile;

/** Two real local protocol sessions, explicit offline self-signed test accounts.
 * No Xbox authentication, no external server, no user credential. Every pack
 * byte is compared to the exact fixture file instead of falsely claiming cached packs. */
public final class NativeOfflineBedrockTwoPlayerProbe {
    static final org.cloudburstmc.protocol.bedrock.codec.BedrockCodec CODEC=Bedrock_v2225.CODEC;
    static void must(boolean v,String s){if(!v)throw new AssertionError(s);}
    record Expected(UUID id,String version,byte[] bytes,byte[] digest){}
    static Map<UUID,Expected> expected(Path root)throws Exception{
        var map=new LinkedHashMap<UUID,Expected>();
        try(var stream=Files.list(root.resolve("resource_packs"))){
            for(var p:stream.filter(f->f.toString().endsWith(".mcpack")).sorted().toList()){
                byte[] bytes=Files.readAllBytes(p);must(bytes.length<16*1024*1024,"pack budget");
                try(var z=new ZipFile(p.toFile())){
                    var header=JsonParser.parseString(new String(z.getInputStream(z.getEntry("manifest.json")).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("header");
                    UUID id=UUID.fromString(header.get("uuid").getAsString());var parts=new ArrayList<String>();for(var v:header.getAsJsonArray("version"))parts.add(v.getAsString());
                    must(map.put(id,new Expected(id,String.join(".",parts),bytes,MessageDigest.getInstance("SHA-256").digest(bytes)))==null,"duplicate pack");
                }
            }
        }
        must(map.size()==3,"expected exact three packs");return Map.copyOf(map);
    }
    static String sign(KeyPair key,Map<String,Object> claims)throws Exception{
        var j=new JsonWebSignature();j.setAlgorithmHeaderValue("ES384");j.setHeader("x5u",Base64.getEncoder().encodeToString(key.getPublic().getEncoded()));
        j.setPayload(JsonUtil.toJson(claims));j.setKey(key.getPrivate());return j.getCompactSerialization();
    }
    static LoginPacket login(String name,int port)throws Exception{
        var gen=KeyPairGenerator.getInstance("EC");gen.initialize(new ECGenParameterSpec("secp384r1"));var key=gen.generateKeyPair();
        UUID uuid=UUID.nameUUIDFromBytes(("pnxrtp-private-probe:"+name).getBytes(java.nio.charset.StandardCharsets.UTF_8));
        String chain=sign(key,Map.of("identityPublicKey",Base64.getEncoder().encodeToString(key.getPublic().getEncoded()),"extraData",Map.of("displayName",name,"identity",uuid.toString(),"XUID","","titleId","")));
        var claims=new LinkedHashMap<String,Object>();
        claims.put("ClientRandomId",1234567890123L+name.hashCode());claims.put("CompatibleWithClientSideChunkGen",false);
        claims.put("CurrentInputMode",2);claims.put("DefaultInputMode",2);claims.put("DeviceId",uuid.toString());claims.put("DeviceModel","PNXRTP local automated probe");
        claims.put("DeviceOS",1);claims.put("GameVersion",CODEC.getMinecraftVersion());claims.put("GraphicsMode",0);claims.put("GuiScale",0);claims.put("ClientIsEditorCapable",false);claims.put("LanguageCode","en_US");claims.put("MaxViewDistance",6);claims.put("MemoryTier",2);
        claims.put("PlatformOfflineId","");claims.put("PlatformOnlineId","");claims.put("PlatformType",2);claims.put("SelfSignedId",uuid.toString());claims.put("ServerAddress","127.0.0.1:"+port);claims.put("ThirdPartyName",name);claims.put("TrustedSkin",false);claims.put("UIProfile",1);claims.put("ClientEditorConnectionIntent",0);
        byte[] skin=new byte[64*64*4];for(int i=0;i<skin.length;i+=4){skin[i]=(byte)170;skin[i+1]=(byte)125;skin[i+2]=(byte)200;skin[i+3]=(byte)255;}
        claims.put("SkinId","PNXRTPTest-"+name);claims.put("SkinImageWidth",64);claims.put("SkinImageHeight",64);claims.put("SkinData",Base64.getEncoder().encodeToString(skin));
        claims.put("SkinResourcePatch",Base64.getEncoder().encodeToString("{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}".getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        var p=new LoginPacket();p.setAuthenticationType(PlayerAuthenticationType.SELF_SIGNED);p.setClientNetworkVersion(CODEC.getProtocolVersion());p.setChain(List.of(chain));p.setClientJwt(sign(key,claims));return p;
    }
    static final class Download {
        final Expected e;final int chunkSize,count;int next;
        Download(Expected e,ResourcePackDataInfoPacket p){this.e=e;this.chunkSize=Math.toIntExact(p.getChunkSize());this.count=Math.toIntExact(p.getNumberOfChunks());must(chunkSize>0&&count==(e.bytes.length+chunkSize-1)/chunkSize&&p.getFileSize()==e.bytes.length&&Arrays.equals(e.digest,p.getFileHash()),"data info identity");}
        void request(BedrockClientSession s){var p=new ResourcePackChunkRequestPacket();p.setPackId(e.id);p.setPackVersion(e.version);p.setChunk(next);s.sendPacket(p);}
        boolean accept(ResourcePackChunkDataPacket p){
            int pos=Math.multiplyExact(next,chunkSize),n=Math.min(chunkSize,e.bytes.length-pos);must(p.getChunkID()==next&&p.getByteOffset()==pos&&p.getChunkData().readableBytes()==n,"pack chunk order/size");
            var data=p.getChunkData();for(int i=0;i<n;i++)must(data.getByte(data.readerIndex()+i)==e.bytes[pos+i],"resource pack byte mismatch");
            return ++next==count;
        }
    }
    static final class Probe implements BedrockPacketHandler {
        final String name;final int port;final BedrockClientSession s;final Map<UUID,Expected> expected;final CompletableFuture<Void> complete;
        final Map<UUID,Download> downloads=new HashMap<>();final Set<UUID> received=new HashSet<>();final Set<Long> chunks=new HashSet<>();
        long runtime=-1;boolean login,stack,start,spawn,initialized;int dataChunks;
        Probe(String name,int port,BedrockClientSession s,Map<UUID,Expected> expected,CompletableFuture<Void> complete){this.name=name;this.port=port;this.s=s;this.expected=expected;this.complete=complete;}
        void log(String m){System.out.println(name+" "+m);}
        PacketSignal guarded(Runnable r){try{r.run();}catch(Throwable t){complete.completeExceptionally(t);}return PacketSignal.HANDLED;}
        void reply(ResourcePackResponse response,List<String> packs){var p=new ResourcePackClientResponsePacket();p.setResponse(response);p.getDownloadingPacks().addAll(packs);s.sendPacket(p);}
        @Override public PacketSignal handle(NetworkSettingsPacket p){return guarded(()->{try{s.setCompression(p.getCompressionAlgorithm());s.sendPacket(login(name,port));log("LOGIN_PACKET_SENT");}catch(Exception e){throw new RuntimeException(e);}});}
        @Override public PacketSignal handle(PlayStatusPacket p){return guarded(()->{
            if(p.getStatus()==PlayStatus.LOGIN_SUCCESS){login=true;log("LOGIN_SUCCESS");}
            else if(p.getStatus()==PlayStatus.PLAYER_SPAWN){spawn=true;log("PLAYER_SPAWN");initialize();}
            else log("PLAY_STATUS "+p.getStatus());
            finish();
        });}
        @Override public PacketSignal handle(ResourcePacksInfoPacket p){return guarded(()->{
            var ids=new HashSet<UUID>();var list=new ArrayList<String>();
            for(var info:p.getResourcePacks()){
                var pv=info.getPackIdVersion();var e=expected.get(pv.getPackUUID());
                must(e!=null&&ids.add(e.id)&&pv.getPackVersion().equals(e.version)&&info.getPackSize()==e.bytes.length,"advertised pack identity");
                list.add(e.id+"_"+e.version);
            }
            must(ids.equals(expected.keySet()),"all three advertised");reply(ResourcePackResponse.DOWNLOADING,list);log("PACK_INFO3");
        });}
        @Override public PacketSignal handle(ResourcePackDataInfoPacket p){return guarded(()->{
            Expected e=expected.get(p.getPackId());must(e!=null&&!downloads.containsKey(e.id)&&e.version.equals(p.getPackVersion()),"data info duplicate/version");
            var d=new Download(e,p);downloads.put(e.id,d);d.request(s);
        });}
        @Override public PacketSignal handle(ResourcePackChunkDataPacket p){return guarded(()->{
            var d=downloads.get(p.getPackId());must(d!=null&&!received.contains(d.e.id)&&d.e.version.equals(p.getPackVersion()),"unknown chunk");
            if(d.accept(p)){received.add(d.e.id);log("PACK_BYTES_EXACT "+d.e.id+" bytes="+d.e.bytes.length);if(received.equals(expected.keySet()))reply(ResourcePackResponse.DOWNLOADING_FINISHED,List.of());}
            else d.request(s);
        });}
        @Override public PacketSignal handle(ResourcePackStackPacket p){return guarded(()->{
            must(received.equals(expected.keySet())&&p.getTexturePackList().size()==3,"resource pack stack before byte proof");
            var ids=new HashSet<UUID>();for(var v:p.getTexturePackList()){UUID id=UUID.fromString(v.getPackID());must(expected.containsKey(id)&&ids.add(id)&&expected.get(id).version.equals(v.getVersion()),"stack identity");}
            must(ids.equals(expected.keySet()),"exact stack");stack=true;reply(ResourcePackResponse.RESOURCE_PACK_STACK_FINISHED,List.of());log("STACK3_EXACT");
        });}
        @Override public PacketSignal handle(StartGamePacket p){return guarded(()->{
            must(stack&&login,"start before login+packs");start=true;runtime=p.getRuntimeID();log("START_GAME "+runtime+" "+p.getPosition());
            var cache=new ClientCacheStatusPacket();cache.setCacheSupported(false);s.sendPacket(cache);
            var radius=new RequestChunkRadiusPacket();radius.setChunkRadius(6);radius.setMaxChunkRadius(6);s.sendPacket(radius);initialize();
        });}
        @Override public PacketSignal handle(LevelChunkPacket p){return guarded(()->{
            if(p.getSerializedChunkData()!=null&&p.getSerializedChunkData().readableBytes()>0){
                long key=((long)p.getChunkX()<<32)|Integer.toUnsignedLong(p.getChunkZ());chunks.add(key);if(p.getSubChunksCount()>0)dataChunks++;
                if(chunks.size()==1||chunks.size()%20==0)log("LEVEL_CHUNKS "+chunks.size());
            }
            finish();
        });}
        void initialize(){if(spawn&&start&&!initialized){var p=new SetLocalPlayerAsInitializedPacket();p.setPlayerID(runtime);s.sendPacket(p);initialized=true;log("LOCAL_INITIALIZED_SENT");finish();}}
        void finish(){if(login&&stack&&start&&spawn&&initialized&&chunks.size()>=5&&dataChunks>0&&!complete.isDone()){log("OFFLINE_PLAYER_PROTOCOL_PASS packs=3 chunks="+chunks.size());complete.complete(null);}}
        @Override public void onDisconnect(String reason){if(!complete.isDone())complete.completeExceptionally(new IllegalStateException(name+" disconnected: "+reason));}
    }
    static Channel connect(String name,int port,InetSocketAddress addr,NetherNetHTTPClientSignaling signaling,TokenTrust trust,NioEventLoopGroup loop,Map<UUID,Expected> expected,CompletableFuture<Void> done)throws Exception{
        var identity=OperatorIdentity.generate("local-"+name);
        var connection=new Bootstrap().group(loop).channelFactory(NetherNetChannelFactory.client(signaling))
          .option(NetherChannelOption.NETHER_CLIENT_IDENTITY,identity).option(NetherChannelOption.NETHER_CLIENT_SERVER_TRUST,trust)
          .option(NetherChannelOption.NETHER_CLIENT_HANDSHAKE_TIMEOUT_MS,20000)
          .handler(new BedrockClientInitializer(){
             @Override protected void preInitChannel(Channel c){
               c.attr(PacketDirection.ATTRIBUTE).set(PacketDirection.SERVER_BOUND);
               c.pipeline().addLast(NetherNetFrameCodec.NAME,NetherNetFrameCodec.INSTANCE)
                 .addLast(CompressionCodec.NAME,new CompressionCodec(BedrockChannelInitializer.getCompression(PacketCompressionAlgorithm.ZLIB,CODEC.getRaknetProtocolVersion(),true),false));
             }
             @Override protected void initPacketCodec(Channel c){c.pipeline().addLast(BedrockPacketCodec.NAME,new BedrockPacketCodec_v3(false));}
             @Override protected BedrockPeer createPeer(Channel c){return new FlushablePeer(c,this::createSession){@Override public int getRakVersion(){return CODEC.getRaknetProtocolVersion();}};}
             @Override protected void initSession(BedrockClientSession s){
               s.setCodec(CODEC);s.setPacketHandler(new Probe(name,port,s,expected,done));
               var p=new RequestNetworkSettingsPacket();p.setClientNetworkVersion(CODEC.getProtocolVersion());s.sendPacket(p);
             }
          }).connect(addr);
        connection.get(25,TimeUnit.SECONDS);return connection.channel();
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("separate marked offline loopback fixture and local port");
        Path root=Path.of(args[0]).toRealPath();int port=Integer.parseInt(args[1]);
        must(Files.readString(root.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n"),"exact marked local fixture");
        String config=Files.readString(root.resolve("pnx.yml"));must(config.contains("  xboxAuth: false")&&config.contains("  ip: 127.0.0.1"),"explicit offline loopback fixture only");
        var expected=expected(root);var addr=new InetSocketAddress(InetAddress.getLoopbackAddress(),port);
        var settings=HttpSignalingSettings.DEFAULT.withScheme(HttpSignalingSettings.Scheme.HTTP).withClientInfo(new ClientInfo(CODEC.getMinecraftVersion(),CODEC.getProtocolVersion(),7));
        var ad=NetherNetHTTPClientSignaling.probe(addr,settings).get(10,TimeUnit.SECONDS);
        must(ad.motd().protocol()==CODEC.getProtocolVersion()&&!ad.motd().onlineAuth()&&ad.motd().selfSignedAuth(),"explicit offline advertised protocol");
        LibDataChannelArchDetect.initialize();
        var key=OperatorIdentity.fromPem(root.resolve("keys/identity.pem").toFile(),"localhost").publicKey();var trust=TokenTrust.pinnedTo(key);
        var signaling=new NetherNetHTTPClientSignaling(settings);var loop=new NioEventLoopGroup(2);var a=new CompletableFuture<Void>();var b=new CompletableFuture<Void>();Channel ca=null,cb=null;
        try{
            ca=connect("PNXRTPProbeA",port,addr,signaling,trust,loop,expected,a);
            cb=connect("PNXRTPProbeB",port,addr,signaling,trust,loop,expected,b);
            CompletableFuture.allOf(a,b).get(900,TimeUnit.SECONDS);
            System.out.println("OFFLINE_TWO_PLAYER_PROTOCOL_PASS both self-signed, 6 actual resource pack transfers, both received real LevelChunk and PLAYER_SPAWN");
        }finally{if(ca!=null)ca.close().syncUninterruptibly();if(cb!=null)cb.close().syncUninterruptibly();signaling.close();loop.shutdownGracefully(0,2,TimeUnit.SECONDS).syncUninterruptibly();}
    }
}
