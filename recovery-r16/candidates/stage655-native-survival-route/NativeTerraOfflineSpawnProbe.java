import io.netty.bootstrap.Bootstrap;
import io.netty.channel.Channel;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelHandlerContext;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.atomic.AtomicInteger;
import org.cloudburstmc.math.vector.Vector2f;
import org.cloudburstmc.math.vector.Vector3f;
import org.cloudburstmc.protocol.common.SimpleDefinitionRegistry;
import org.cloudburstmc.protocol.bedrock.data.definitions.ItemDefinition;
import org.powernukkitx.utils.RuntimeBlockDefinitionRegistry;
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
 * authentication. Uses only the explicitly offline marked loopback fixture; tests the normal no-pack fixture through actual LevelChunk and PLAYER_SPAWN.
 */
public final class NativeTerraOfflineSpawnProbe {
 private static String sign(java.security.KeyPair key,JwtClaims c)throws Exception {
    var sig=new JsonWebSignature();sig.setAlgorithmHeaderValue("ES384");sig.setKey(key.getPrivate());
    sig.setPayload(c.toJson());return sig.getCompactSerialization();
 }
 private static LoginPacket localLogin(int protocol,String version,int port,String fixture)throws Exception{
    var gen=KeyPairGenerator.getInstance("EC");gen.initialize(new ECGenParameterSpec("secp384r1"));var key=gen.generateKeyPair();
    // Fresh self-signed local test identity only. No external account, XUID, or Mojang-issued claim.
    var identity=new JwtClaims();identity.setIssuedAtToNow();identity.setExpirationTimeMinutesInTheFuture(5);
    identity.setStringClaim("cpk",Base64.getEncoder().encodeToString(key.getPublic().getEncoded()));
    identity.setStringClaim("xname",fixture);identity.setStringClaim("xid","");identity.setStringClaim("mid","");
    var c=new JwtClaims();
    c.setClaim("ClientRandomId",171717171717L+fixture.charAt(fixture.length()-1));c.setClaim("CompatibleWithClientSideChunkGen",false);
    c.setClaim("CurrentInputMode",InputMode.MOUSE.ordinal());c.setClaim("DefaultInputMode",InputMode.MOUSE.ordinal());
    c.setStringClaim("DeviceId",UUID.randomUUID().toString());c.setStringClaim("DeviceModel","R16 local diagnostic fixture");
    c.setClaim("DeviceOS",BuildPlatform.LINUX.getId());c.setStringClaim("GameVersion",version);
    c.setClaim("GraphicsMode",GraphicsMode.SIMPLE.ordinal());c.setClaim("GuiScale",0);c.setClaim("ClientIsEditorCapable",false);
    c.setStringClaim("LanguageCode","en_US");c.setClaim("MaxViewDistance",8);c.setClaim("MemoryTier",MemoryTier.MID.ordinal());
    c.setStringClaim("PlatformOfflineId","");c.setStringClaim("PlatformOnlineId","");c.setClaim("PlatformType",PlatformType.DESKTOP.ordinal());
    c.setStringClaim("SelfSignedId",UUID.nameUUIDFromBytes(("pnx-local-only:"+fixture).getBytes(java.nio.charset.StandardCharsets.UTF_8)).toString());c.setStringClaim("ServerAddress","127.0.0.1:"+port);
    c.setStringClaim("ThirdPartyName",fixture);c.setClaim("TrustedSkin",false);c.setClaim("UIProfile",UserInterfaceProfile.CLASSIC.ordinal());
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
    if(args.length==1&&args[0].equals("route-contract")){routeContracts();return;}
    if((args.length!=3&&args.length!=4)||!Set.of("R16FixtureA","R16FixtureB").contains(args[2])||(args.length==4&&!args[3].equals("reconnect")))throw new IllegalArgumentException("marked local test directory, port, and exact fixture name");
    String fixture=args[2];int direction=fixture.endsWith("A")||Boolean.getBoolean("pnx.fixture.coTravel")?1:-1;boolean reconnect=args.length==4;
    Path dir=Path.of(args[0]).toRealPath();
    if(!Files.readString(dir.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\n"+dir+"\n"))
       throw new IllegalArgumentException("marked fresh loopback fixture only");
    if(!Files.readString(dir.resolve("pnx.yml")).contains("xboxAuth: false"))throw new IllegalArgumentException("offline fixture only");
    int port=Integer.parseInt(args[1]);var addr=new InetSocketAddress(InetAddress.getLoopbackAddress(),port);
    var codec=Bedrock_v2225.CODEC;var login=localLogin(codec.getProtocolVersion(),codec.getMinecraftVersion(),port,fixture);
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
    var probeIdentity=OperatorIdentity.generate("local-protocol-probe-"+fixture).forPlayer(null,null);
    var signaling=new NetherNetHTTPClientSignaling(settings);
    var loop=new NioEventLoopGroup(1);
    var received=new CompletableFuture<NetworkSettingsPacket>();var loggedIn=new CompletableFuture<Boolean>();var packs=new CompletableFuture<ResourcePacksInfoPacket>();var spawned=new CompletableFuture<Integer>();var decodeError=new AtomicReference<Throwable>();var exactChunkCount=new java.util.concurrent.atomic.AtomicInteger();
    var liveSession=new AtomicReference<BedrockClientSession>();
    var serverPosition=new AtomicReference<Vector3f>();
    var corrections=new AtomicInteger();
    final Set<Long> receivedForGround=ConcurrentHashMap.newKeySet();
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
             liveSession.set(session);
             // Correct bounded client-side codec profile, not server-side or unlimited.
             var helper=session.getPeer().getCodecHelper();
             helper.setEncodingSettings(EncodingSettings.CLIENT);
             // Opaque runtime block IDs for packet flow only, not client rendering/material acceptance.
             helper.setBlockDefinitions(new RuntimeBlockDefinitionRegistry());
             session.getPeer().getChannel().pipeline().addLast("local-fixture-decode-errors",new ChannelInboundHandlerAdapter(){
                @Override public void exceptionCaught(ChannelHandlerContext ctx,Throwable cause){
                    decodeError.compareAndSet(null,cause);spawned.completeExceptionally(cause);ctx.close();
                }
             });
             session.setPacketHandler(new BedrockPacketHandler(){
                 private long runtimeId=-1;
                 private final Set<Long> receivedChunks=new HashSet<>();
                 private long chunkPayloadBytes=0;
                 private boolean spawnStatus;
                 private void checkSpawn(){
                    if(!spawned.isDone()&&spawnStatus&&runtimeId>=0&&!receivedChunks.isEmpty()){
                      var initialized=new SetLocalPlayerAsInitializedPacket();initialized.setPlayerID(runtimeId);
                      session.sendPacketImmediately(initialized);
                      System.out.println("LOCAL_INITIALIZED_SENT");
                      spawned.complete(receivedChunks.size());
                    }
                 }
                 @Override public PacketSignal handle(NetworkSettingsPacket p){
                    received.complete(p);session.setCompression(p.getCompressionAlgorithm());session.sendPacket(login);
                    System.out.println("LOCAL_OFFLINE_LOGIN_SENT");
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(PlayStatusPacket p){
                    System.out.println("LOCAL_PLAY_STATUS "+p.getStatus());
                    if(p.getStatus()==PlayStatus.LOGIN_SUCCESS)loggedIn.complete(true);
                    else if(p.getStatus()==PlayStatus.PLAYER_SPAWN){spawnStatus=true;checkSpawn();}
                    else if(p.getStatus().name().startsWith("LOGIN_FAILED"))loggedIn.completeExceptionally(new IllegalStateException("login refused: "+p.getStatus()));
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(ResourcePacksInfoPacket p){
                    if(!p.getResourcePacks().isEmpty()||p.isResourcePackRequired()){
                      packs.completeExceptionally(new IllegalStateException("normal no-pack fixture only; no simulated download"));
                      return PacketSignal.HANDLED;
                    }
                    packs.complete(p);
                    var reply=new ResourcePackClientResponsePacket();reply.setResponse(ResourcePackResponse.DOWNLOADING_FINISHED);session.sendPacketImmediately(reply);
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(ResourcePackStackPacket p){
                    if(!p.getTexturePackList().isEmpty()||p.isTexturePackRequired()){spawned.completeExceptionally(new IllegalStateException("unexpected resource stack"));return PacketSignal.HANDLED;}
                    var reply=new ResourcePackClientResponsePacket();reply.setResponse(ResourcePackResponse.RESOURCE_PACK_STACK_FINISHED);session.sendPacketImmediately(reply);
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(ItemRegistryPacket p){
                    var registry=SimpleDefinitionRegistry.<ItemDefinition>builder().addAll(p.getItemData()).build();
                    session.getPeer().getCodecHelper().setItemDefinitions(registry);
                    System.out.println("LOCAL_ITEM_REGISTRY count="+p.getItemData().size());return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(StartGamePacket p){
                    runtimeId=p.getRuntimeID();serverPosition.set(p.getPosition());System.out.println("LOCAL_START_GAME pos="+p.getPosition());
                    var r=new RequestChunkRadiusPacket();r.setChunkRadius(6);r.setMaxChunkRadius(8);session.sendPacketImmediately(r);
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(MovePlayerPacket p){
                    if(p.getPlayerRuntimeID()==runtimeId){
                       serverPosition.set(p.getPosition());corrections.incrementAndGet();
                       var v=p.getPosition();
                       System.out.printf(Locale.ROOT,"LOCAL_SERVER_POSITION x=%.3f y=%.3f z=%.3f mode=%s%n",v.getX(),v.getY(),v.getZ(),p.getPositionMode());
                    }
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(LevelChunkPacket p){
                    var data=p.getSerializedChunkData();int bytes=data==null?0:data.readableBytes();
                    if(bytes>0){
                       long packed=((long)p.getChunkX()<<32)^(p.getChunkZ()&0xffffffffL);
                       if(receivedChunks.add(packed)){
                           receivedForGround.add(packed);
                           exactChunkCount.set(receivedChunks.size());
                           chunkPayloadBytes+=bytes;
                           System.out.printf("LOCAL_RECEIVED_COORD %d %d bytes=%d atNanos=%d%n",p.getChunkX(),p.getChunkZ(),bytes,System.nanoTime());
                           if(receivedChunks.size()==1||receivedChunks.size()%25==0)System.out.printf("LOCAL_LEVEL_CHUNK unique=%d totalPayload=%d%n",receivedChunks.size(),chunkPayloadBytes);
                       }
                    }
                    if(!spawned.isDone())checkSpawn();return PacketSignal.HANDLED;
                 }
                 @Override public void onDisconnect(String reason){var e=new IllegalStateException(reason);received.completeExceptionally(e);loggedIn.completeExceptionally(e);packs.completeExceptionally(e);spawned.completeExceptionally(e);decodeError.compareAndSet(null,e);}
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
      int count=spawned.get(750,TimeUnit.SECONDS);if(count<=0)throw new AssertionError("no chunks");
      System.out.println("LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks="+count);
      if(reconnect){Path marker=dir.resolve(".end-reconnect");long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(480);while(!Files.isRegularFile(marker)&&System.nanoTime()<until){if(decodeError.get()!=null)throw new IllegalStateException("disconnected during joint reconnect",decodeError.get());Thread.sleep(50);}if(!Files.isRegularFile(marker))throw new IllegalStateException("joint reconnect not confirmed");System.out.println("LOCAL_RECONNECT_PASS");return;}
      // Only real survival input after native spawn. The runner must not teleport or grant flight.
      Path marker=dir.resolve(".begin-native-motion");
      long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(480);
      while(!Files.isRegularFile(marker)&&System.nanoTime()<until){if(decodeError.get()!=null)throw new IllegalStateException("disconnected before grounded movement",decodeError.get());Thread.sleep(50);}
      if(!Files.isRegularFile(marker))throw new IllegalStateException("motion fixture not armed");
      var session=Objects.requireNonNull(liveSession.get(),"session");
      Path groundPath=dir.resolve(".native-ground-"+fixture);
      GroundSnapshot map=GroundSnapshot.read(groundPath);
      if(!map.survival || map.flying || !map.grounded || map.near(map.x,map.y,map.z,.35)==null)throw new IllegalStateException("no native supported grounded spawn");
      var pos=Vector3f.from((float)map.x,(float)(map.y+map.eye),(float)map.z);
      long tick=0; int lastCorrection=corrections.get(); double vv=0;
      Cell waypoint=null; int groundWait=0, jumps=0, rebases=0;
      var planner=new RoutePlanner(map.x,map.z,direction);
      planner.observe(map);
      long stamp=Files.getLastModifiedTime(groundPath).toMillis();
      for(int phase=0;phase<2;phase++){
        int before=exactChunkCount.get(),correctionsBefore=corrections.get(),waitBefore=groundWait,jumpBefore=jumps,planBefore=planner.plans,detourBefore=planner.detours;
        double speed=phase==0?4.317:5.612;
        String label=phase==0?"survival-walk":"survival-sprint";
        long began=System.nanoTime();
        System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_START mode=%s coords=%d x=%.3f z=%.3f startNanos=%d wallMs=%d%n",label,before,pos.getX(),pos.getZ(),began,System.currentTimeMillis());
        for(int n=0;n<640;n++){
          if(decodeError.get()!=null)throw new IllegalStateException("motion codec failed",decodeError.get());
          int c=corrections.get();
          if(c!=lastCorrection){pos=Objects.requireNonNull(serverPosition.get());lastCorrection=c;waypoint=null;planner.resetGoal();vv=0;}
          long nowStamp=Files.getLastModifiedTime(groundPath).toMillis();
          if(nowStamp!=stamp){
            map=GroundSnapshot.read(groundPath);stamp=nowStamp;
            if(!map.survival||map.flying)throw new IllegalStateException("native survival state changed");
            planner.observe(map);
            // Rebase only to native position when prediction actually drifted. Do not send an invented teleport.
            if(Math.hypot(pos.getX()-map.x,pos.getZ()-map.z)>1.25 || Math.abs(pos.getY()-map.eye-map.y)>1.4){
              pos=Vector3f.from((float)map.x,(float)(map.y+map.eye),(float)map.z);waypoint=null;planner.resetGoal();vv=0;rebases++;
            }
          }
          double x=pos.getX(),y=pos.getY()-map.eye,z=pos.getZ(),dx=0,dz=0,dy=0;
          // Match the exact supported level, not just a column. During a jump the same cell may be below.
          Cell current=map.near(x,y,z,1.35);
          if(waypoint!=null&&!map.contains(waypoint)){waypoint=null;planner.resetGoal();}
          if(waypoint==null || Math.hypot(waypoint.x+.5-x,waypoint.z+.5-z)<.055 && Math.abs(y-waypoint.y)<.15){
            waypoint=planner.firstStep(map,current,receivedForGround);
          }
          boolean fresh=System.currentTimeMillis()-stamp<4500;
          boolean jumpStart=false;
          if(fresh && waypoint!=null && current!=null && delivered(waypoint,receivedForGround)){
            double vx=waypoint.x+.5-x,vz=waypoint.z+.5-z,dist=Math.hypot(vx,vz);
            double rise=waypoint.y-current.y;
            // Small packet deltas and a normal jump arc. Never issue a teleport; native collision still decides position.
            if(rise>0 && y<waypoint.y-.025 && vv==0&&current.jumpClear){vv=.42;jumpStart=true;jumps++;}
            if(vv!=0){
              dy=vv; vv=(vv-.08)*.98;
              if(y+dy<=waypoint.y&&vv<0&&dist<.25){dy=waypoint.y-y;vv=0;}
            }
            if(rise<=0 || y+dy>=waypoint.y-.025){
              if(dist>.015){double dd=Math.min(speed/20.0,dist);dx=dd*vx/dist;dz=dd*vz/dist;}
              if(y>waypoint.y+.025 && dist<.25 && vv==0){dy=Math.max(-.35,waypoint.y-y);}
              if(rise==0 && vv==0 && Math.abs(y-waypoint.y)>.025 && Math.abs(y-waypoint.y)<.36){dy=waypoint.y-y;}
            }
            if(Math.abs(dx)+Math.abs(dz)<1e-6&&Math.abs(dy)<1e-6)groundWait++;
          }else{
            // No already delivered, ready surface route: wait; never invent heights or request chunks.
            groundWait++; if(vv!=0){dy=vv;vv=(vv-.08)*.98;if(current!=null&&y+dy<=current.y){dy=current.y-y;vv=0;}}
            if(n%40==0)System.out.println("LOCAL_ROUTE_STALL mode="+label+" tick="+n+" current="+current+" target="+waypoint+" mapColumns="+map.cells.size()+" grounded="+map.grounded+" fresh="+fresh);
          }
          if(phase==0&&n==0){dx=dy=dz=0;}
          pos=Vector3f.from((float)(x+dx),(float)(y+dy+map.eye),(float)(z+dz));
          double yaw=(Math.abs(dx)+Math.abs(dz)>1e-6)?Math.toDegrees(Math.atan2(-dx,dz)):-90*direction;
          var rot=Vector3f.from(0,(float)yaw,(float)yaw);
          var v=Vector2f.from(0,Math.abs(dx)+Math.abs(dz)>1e-6?1:0);
          var input=new PlayerAuthInputPacket();
          input.setPlayerRotation(rot);input.setPosition(pos);input.setMoveVector(v);input.setAnalogMoveVector(v);input.setRawMoveVector(v);
          input.setInputMode(InputMode.MOUSE);input.setPlayMode(ClientPlayMode.NORMAL);input.setNewInteractionModel(InputInteractionModel.CROSSHAIR);
          input.setInteractRotation(Vector2f.from(0,(float)yaw));input.setCameraOrientation(Vector3f.from((float)-Math.sin(Math.toRadians(yaw)),0,(float)Math.cos(Math.toRadians(yaw))));
          input.setVrGazeDirection(Vector3f.from((float)-Math.sin(Math.toRadians(yaw)),0,(float)Math.cos(Math.toRadians(yaw))));input.setClientTick(++tick);input.setPosDelta(Vector3f.from((float)dx,(float)dy,(float)dz));
          if(phase==0&&n==0)input.getInputData().add(PlayerAuthInputData.HANDLE_TELEPORT);
          if(Math.abs(dx)+Math.abs(dz)>1e-6)input.getInputData().add(PlayerAuthInputData.UP);
          if(phase==1&&n==0)input.getInputData().add(PlayerAuthInputData.START_SPRINTING);
          if(jumpStart)input.getInputData().add(PlayerAuthInputData.START_JUMPING);
          if(vv>0)input.getInputData().add(PlayerAuthInputData.JUMPING);
          session.sendPacketImmediately(input);
          long remaining=began+(n+1L)*50_000_000L-System.nanoTime();
          if(remaining>0)TimeUnit.NANOSECONDS.sleep(remaining);
        }
        long ended=System.nanoTime();double elapsed=(ended-began)/1e9;
        System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_END mode=%s before=%d after=%d seconds=%.3f x=%.3f z=%.3f corrections=%d endNanos=%d wallMs=%d%n",label,before,exactChunkCount.get(),elapsed,pos.getX(),pos.getZ(),corrections.get()-correctionsBefore,ended,System.currentTimeMillis());
        System.out.printf("LOCAL_GROUNDED_ROUTE mode=%s waits=%d jumps=%d rebases=%d%n",label,groundWait-waitBefore,jumps-jumpBefore,rebases);
        System.out.println("LOCAL_ROUTE_NAVIGATION mode="+label+" plans="+(planner.plans-planBefore)+" detours="+(planner.detours-detourBefore));
      }
      Thread.sleep(10000); // final native packet delivery, excluded from motion rates
      System.out.println("LOCAL_MOTION_INPUT_COMPLETE ticks="+tick);
      if(decodeError.get()!=null)throw new IllegalStateException("client packet decode failed",decodeError.get());
      System.out.println("LOCAL_CLIENT_DECODE_GATE_PASS");

    } finally {System.out.println("LOCAL_EXACT_NONEMPTY_CHUNK_COUNT "+exactChunkCount.get());if(channel!=null)channel.close().syncUninterruptibly();signaling.close();loop.shutdownGracefully(0,2,TimeUnit.SECONDS).syncUninterruptibly();}
 }
 private record Column(int x,int z){}
 private record Cell(int x,int y,int z,boolean jumpClear){Column column(){return new Column(x,z);}}
 private record GroundSnapshot(double x,double y,double z,double eye,boolean survival,boolean flying,boolean grounded,Map<Column,List<Cell>> cells){
   static GroundSnapshot read(Path path)throws java.io.IOException{
     List<String> lines=Files.readAllLines(path); if(lines.isEmpty())throw new java.io.IOException("no native ground sample");
     String[] h=lines.getFirst().split(" ");
     if(h.length!=7)throw new java.io.IOException("native ground header");
     Map<Column,List<Cell>> cells=new HashMap<>();
     for(String line:lines.subList(1,lines.size())){String[] a=line.split(" ");if(a.length!=4)throw new java.io.IOException("native ground cell");
       var c=new Cell(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]),a[3].equals("1"));
       cells.computeIfAbsent(c.column(),k->new ArrayList<>()).add(c);}
     if(cells.size()>169||lines.size()>1+169*7)throw new java.io.IOException("native guide cap");
     return new GroundSnapshot(Double.parseDouble(h[0]),Double.parseDouble(h[1]),Double.parseDouble(h[2]),Double.parseDouble(h[3]),Boolean.parseBoolean(h[4]),Boolean.parseBoolean(h[5]),Boolean.parseBoolean(h[6]),cells);
   }
   boolean contains(Cell c){return cells.getOrDefault(c.column(),List.of()).contains(c);}
   Cell near(double x,double y,double z,double tolerance){
     Cell found=null;double best=tolerance;
     for(Cell c:cells.getOrDefault(new Column((int)Math.floor(x),(int)Math.floor(z)),List.of())){
       double d=Math.abs(y-c.y);if(d<=best){found=c;best=d;}
     }
     return found;
   }
 }
 private static boolean delivered(Cell c,Set<Long> coords){return coords.contains(((long)(c.x>>4)<<32)^((c.z>>4)&0xffffffffL));}
 /** Bounded BFS over actual ready, delivered, full-support local columns. Persistent goal
  * follows coastlines/detours instead of rejecting components without strict +X advance.
  * Turns do not certify progress: server-sampled net travel and receipt gates do. */
 private static final class RoutePlanner{
   final double originX,originZ;
   int hx,hz,plans,detours; Cell goal;
   Column observed;
   final Map<Column,Integer> visits=new HashMap<>();
   RoutePlanner(double x,double z,int direction){originX=x;originZ=z;hx=direction;hz=0;}
   void resetGoal(){goal=null;}
   void observe(GroundSnapshot map){
     if(!map.grounded)return;
     var here=new Column((int)Math.floor(map.x),(int)Math.floor(map.z));
     if(!here.equals(observed)){visits.merge(here,1,Integer::sum);observed=here;}
   }
   private static boolean step(Cell from,Cell to){
     return Math.abs(to.x-from.x)+Math.abs(to.z-from.z)==1 && Math.abs(to.y-from.y)<=1 && (to.y<=from.y||from.jumpClear);
   }
   Cell firstStep(GroundSnapshot map,Cell current,Set<Long> coords){
     if(current==null || !delivered(current,coords))return null;
     Map<Cell,Cell> parent=new LinkedHashMap<>();Map<Cell,Integer> depth=new HashMap<>();
     ArrayDeque<Cell> queue=new ArrayDeque<>(); parent.put(current,current);depth.put(current,0);queue.add(current);
     int[][] steps={{hx,hz},{-hz,hx},{hz,-hx},{-hx,-hz}};
     while(!queue.isEmpty()){
       Cell c=queue.remove();
       for(int[] d:steps)for(Cell next:map.cells.getOrDefault(new Column(c.x+d[0],c.z+d[1]),List.of())){
         if(step(c,next)&&delivered(next,coords)&&!parent.containsKey(next)){parent.put(next,c);depth.put(next,depth.get(c)+1);queue.add(next);}
       }
     }
     if(goal==null || goal.equals(current) || !parent.containsKey(goal)){
       goal=null;
       boolean forward=false;
       for(Cell c:parent.keySet())if(!c.equals(current)&&!visits.containsKey(c.column())&&((c.x-current.x)*hx+(c.z-current.z)*hz)>=4){forward=true;break;}
       double best=-Double.MAX_VALUE,fromRadius=Math.hypot(current.x+.5-originX,current.z+.5-originZ);
       for(Cell c:parent.keySet()){
         if(c.equals(current))continue;
         int dx=c.x-current.x,dz=c.z-current.z,project=dx*hx+dz*hz;
         int visited=visits.getOrDefault(c.column(),0);
         if(forward&&(project<4||visited!=0))continue;
         double radius=Math.hypot(c.x+.5-originX,c.z+.5-originZ),dist=Math.hypot(dx,dz);
         double score=(forward?5.0:.7)*project+(forward?.7:2.5)*dist+1.6*(radius-fromRadius)
              -.5*(depth.get(c)-Math.abs(dx)-Math.abs(dz))-(visited==0?0:12+8*visited);
         if(score>best){best=score;goal=c;}
       }
       if(goal==null)return null;
       plans++;if(!forward)detours++;
       int dx=goal.x-current.x,dz=goal.z-current.z;
       if(!forward){
         if(Math.abs(dx)>Math.abs(dz)){hx=Integer.signum(dx);hz=0;}
         else if(dz!=0){hx=0;hz=Integer.signum(dz);}
       }
       System.out.println("LOCAL_ROUTE_PLAN goal="+goal.x+","+goal.y+","+goal.z+" heading="+hx+","+hz+" detour="+(!forward)+" reachable="+parent.size());
     }
     Cell first=goal;
     while(!parent.get(first).equals(current))first=parent.get(first);
     if(!step(current,first)||!delivered(first,coords))throw new AssertionError("unapproved ground edge");
     return first;
   }
 }
 private static void routeContracts(){
   var cells=new HashMap<Column,List<Cell>>();
   for(int z=0;z<9;z++){var c=new Cell(0,64,z,true);cells.put(c.column(),new ArrayList<>(List.of(c)));}
   // Overlapping cave floor in the current column is NOT reachable vertically.
   cells.get(new Column(0,0)).add(new Cell(0,60,0,true));
   var map=new GroundSnapshot(.5,64,.5,1.62,true,false,true,cells);
   var p=new RoutePlanner(map.x,map.z,1);p.observe(map);
   Cell current=map.near(.5,64,.5,.35),next=p.firstStep(map,current,Set.of(0L));
   if(next==null||next.z!=1||next.x!=0||next.y!=64||p.hz!=1)throw new AssertionError("coast detour/height");
   if(new RoutePlanner(map.x,map.z,1).firstStep(map,current,Set.of())!=null)throw new AssertionError("undelivered guard");
   var border=new Cell(15,64,0,true);var across=new Cell(16,64,0,true);
   var edge=new GroundSnapshot(15.5,64,.5,1.62,true,false,true,Map.of(border.column(),List.of(border),across.column(),List.of(across)));
   if(new RoutePlanner(edge.x,edge.z,1).firstStep(edge,border,Set.of(0L))!=null ||
      !across.equals(new RoutePlanner(edge.x,edge.z,1).firstStep(edge,border,Set.of(0L,1L<<32))))throw new AssertionError("delivered edge exact");
   var straight=new HashMap<Column,List<Cell>>();
   for(int x=0;x<7;x++){var c0=new Cell(x,64,0,true);straight.put(c0.column(),List.of(c0));}
   var dry=new GroundSnapshot(.5,64,.5,1.62,true,false,true,straight);var dryPlanner=new RoutePlanner(dry.x,dry.z,1);
   Cell dryNext=dryPlanner.firstStep(dry,dry.near(.5,64,.5,.35),Set.of(0L));
   if(dryNext==null||dryNext.x!=1||dryNext.z!=0||dryPlanner.hx!=1||dryPlanner.detours!=0)throw new AssertionError("ordinary east route degraded");
   var higher=new Cell(1,65,0,true);
   if(RoutePlanner.step(new Cell(0,64,0,false),higher)||!RoutePlanner.step(new Cell(0,64,0,true),higher))throw new AssertionError("jump clearance guard");
   if(map.near(.5,60,.5,.35).y!=60||map.near(.5,62,.5,.35)!=null)throw new AssertionError("exact floor");
   System.out.println("P121_ROUTE_CONTRACT detour=true deliveredGuard=true exactFloor=true jumpClear=true");
 }
 
}
