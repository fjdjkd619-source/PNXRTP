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
      long tick=0; int lastCorrection=corrections.get();
      EdgeMotion edge=null; double fallingVelocity=0; int groundWait=0, jumps=0, rebases=0;
      int edgeLandings=0, edgeInvalidations=0, safeFalls=0;
      var planner=new RoutePlanner(map.x,map.z,direction);
      planner.observe(map);
      Path leaderGround=fixture.endsWith("B")&&Boolean.getBoolean("pnx.fixture.coTravel")?dir.resolve(".native-ground-R16FixtureA"):null;
      long stamp=Files.getLastModifiedTime(groundPath).toMillis();
      for(int phase=0;phase<2;phase++){
        int before=exactChunkCount.get(),correctionsBefore=corrections.get(),waitBefore=groundWait,jumpBefore=jumps,planBefore=planner.plans,detourBefore=planner.detours;
        int landsBefore=edgeLandings,invalidBefore=edgeInvalidations,fallsBefore=safeFalls;
        double speed=phase==0?4.317:5.612;
        String label=phase==0?"survival-walk":"survival-sprint";
        long began=System.nanoTime();
        System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_START mode=%s coords=%d x=%.3f z=%.3f startNanos=%d wallMs=%d%n",label,before,pos.getX(),pos.getZ(),began,System.currentTimeMillis());
        for(int n=0;n<640;n++){
          if(decodeError.get()!=null)throw new IllegalStateException("motion codec failed",decodeError.get());
          int c=corrections.get();
          if(c!=lastCorrection){pos=Objects.requireNonNull(serverPosition.get());lastCorrection=c;edge=null;planner.resetGoal();fallingVelocity=0;}
          long nowStamp=Files.getLastModifiedTime(groundPath).toMillis();
          if(nowStamp!=stamp){
            map=GroundSnapshot.read(groundPath);stamp=nowStamp;
            if(!map.survival||map.flying)throw new IllegalStateException("native survival state changed");
            planner.observe(map);
            // A co-traveller's last actual native owner sample is a navigation HINT only.
            // Every follower edge still requires its own delivered support and client receipt.
            if(leaderGround!=null){
              try{
                if(System.currentTimeMillis()-Files.getLastModifiedTime(leaderGround).toMillis()<4500){
                  // Read the native position header only; never use another
                  // player's support map for this player's path decisions.
                  try(var leader=Files.newBufferedReader(leaderGround)){
                    String line=leader.readLine();
                    String[] h=line==null?new String[0]:line.split(" ");
                    if(h.length==7&&h[4].equals("true")&&h[5].equals("false"))
                      planner.observePeer(Double.parseDouble(h[0]),Double.parseDouble(h[2]));
                    else planner.clearPeer();
                  }
                }else planner.clearPeer();
              }catch(java.io.IOException|NumberFormatException ex){planner.clearPeer();}
            }
            // Rebase only to native position when prediction actually drifted. Do not send an invented teleport.
            if(Math.hypot(pos.getX()-map.x,pos.getZ()-map.z)>1.25 || Math.abs(pos.getY()-map.eye-map.y)>1.4){
              pos=Vector3f.from((float)map.x,(float)(map.y+map.eye),(float)map.z);edge=null;planner.resetGoal();fallingVelocity=0;rebases++;
            }
          }
          double x=pos.getX(),y=pos.getY()-map.eye,z=pos.getZ(),dx=0,dz=0,dy=0;
          // Lock a physically witnessed edge from takeoff to landing. A waypoint must never
          // be replaced while its vertical velocity is still negative.
          boolean fresh=System.currentTimeMillis()-stamp<4500;
          boolean jumpStart=false,jumping=false;
          Cell current=map.near(x,y,z,.20);
          if(edge!=null && fresh && !edge.valid(map,receivedForGround)){
            fallingVelocity=Math.min(0,edge.velocity);edge=null;planner.resetGoal();edgeInvalidations++;
          }
          if(!(phase==0&&n==0)&&fresh){
            if(edge==null && current!=null && delivered(current,receivedForGround) && Math.abs(y-current.y)<=.035){
              Cell waypoint=planner.firstStep(map,current,receivedForGround);
              if(waypoint!=null){edge=new EdgeMotion(current,waypoint);fallingVelocity=0;}
            }
            if(edge!=null){
              Step delta=edge.advance(x,y,z,speed);
              dx=delta.dx;dy=delta.dy;dz=delta.dz;jumpStart=delta.jumpStart;jumping=delta.jumping;
              if(jumpStart)jumps++;
              if(delta.done){
                if(Math.hypot(edge.to.x+.5-(x+dx),edge.to.z+.5-(z+dz))<.016){
                  edgeLandings++;
                  // Local supported route memory prevents revisiting intervening cells missed
                  // by the one-second owner sample. It is not native movement proof.
                  planner.traversed(edge.to);
                }else edgeInvalidations++;
                edge=null;fallingVelocity=0;
              }
            }else if(current==null || Math.abs(y-current.y)>.035){
              // Recover only by ordinary falling, never by snapping up or teleporting.
              // The only floor at which we stop is an actual delivered supported column.
              Cell floor=map.floorBelow(x,y,z,receivedForGround);
              dy=Math.max(-3.92,fallingVelocity==0?-.0784:fallingVelocity);
              if(floor!=null && y+dy<=floor.y){dy=floor.y-y;fallingVelocity=0;safeFalls++;}
              else fallingVelocity=(dy-.08)*.98;
            }
          }
          if(Math.abs(dx)+Math.abs(dz)<1e-6&&Math.abs(dy)<1e-6){
            groundWait++;
            if(n%40==0)System.out.println("LOCAL_ROUTE_STALL mode="+label+" tick="+n+" current="+current+" target="+(edge==null?null:edge.to)+" mapColumns="+map.cells.size()+" grounded="+map.grounded+" fresh="+fresh+" feetY="+y);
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
          if(jumping)input.getInputData().add(PlayerAuthInputData.JUMPING);
          session.sendPacketImmediately(input);
          long remaining=began+(n+1L)*50_000_000L-System.nanoTime();
          if(remaining>0)TimeUnit.NANOSECONDS.sleep(remaining);
        }
        long ended=System.nanoTime();double elapsed=(ended-began)/1e9;
        System.out.printf(Locale.ROOT,"LOCAL_MOTION_PHASE_END mode=%s before=%d after=%d seconds=%.3f x=%.3f z=%.3f corrections=%d endNanos=%d wallMs=%d%n",label,before,exactChunkCount.get(),elapsed,pos.getX(),pos.getZ(),corrections.get()-correctionsBefore,ended,System.currentTimeMillis());
        System.out.printf("LOCAL_GROUNDED_ROUTE mode=%s waits=%d jumps=%d rebases=%d%n",label,groundWait-waitBefore,jumps-jumpBefore,rebases);
        System.out.println("LOCAL_ROUTE_NAVIGATION mode="+label+" plans="+(planner.plans-planBefore)+" detours="+(planner.detours-detourBefore));
        System.out.println("LOCAL_EDGE_MOTION mode="+label+" completed="+(edgeLandings-landsBefore)+" invalidated="+(edgeInvalidations-invalidBefore)+" gravityLandings="+(safeFalls-fallsBefore));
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
   Cell floorBelow(double x,double y,double z,Set<Long> coords){
     Cell best=null;for(Cell c:cells.getOrDefault(new Column((int)Math.floor(x),(int)Math.floor(z)),List.of()))
       if(c.y<=y && delivered(c,coords)&&(best==null||c.y>best.y))best=c;
     return best;
   }
   Cell flatAt(int x,int y,int z,Set<Long> coords){for(Cell c:cells.getOrDefault(new Column(x,z),List.of()))if(c.y==y&&delivered(c,coords))return c;return null;}
   Cell near(double x,double y,double z,double tolerance){
     Cell found=null;double best=tolerance;
     for(Cell c:cells.getOrDefault(new Column((int)Math.floor(x),(int)Math.floor(z)),List.of())){
       double d=Math.abs(y-c.y);if(d<=best){found=c;best=d;}
     }
     return found;
   }
 }
 private static boolean delivered(Cell c,Set<Long> coords){return coords.contains(((long)(c.x>>4)<<32)^((c.z>>4)&0xffffffffL));}
 private record Step(double dx,double dy,double dz,boolean jumpStart,boolean jumping,boolean done){}
 /** A single safe native edge. No target replacement while airborne, no negative
  * velocity after landing, and the downward clamp is to the witnessed support
  * under the projected center, not to an arbitrary height. */
 private static final class EdgeMotion{
   final Cell from,to;
   double velocity;
   boolean started,landed,airborne;
   EdgeMotion(Cell from,Cell to){this.from=from;this.to=to;}
   boolean valid(GroundSnapshot map,Set<Long> coords){return map.contains(from)&&map.contains(to)&&RoutePlanner.step(map,from,to,coords);}
   Step advance(double x,double y,double z,double speed){
     double dx=0,dy=0,dz=0,max=speed/20.0;
     boolean jumpStart=false;
     // Align within actual origin support before stepping onto a new column.
     if(!started){
       double vx=from.x+.5-x,vz=from.z+.5-z,dist=Math.hypot(vx,vz);
       if(dist>.015){double dd=Math.min(max,dist);return new Step(dd*vx/dist,0,dd*vz/dist,false,false,false);}
       started=true;
       if(to.y>from.y){velocity=.42;airborne=true;jumpStart=true;}
     }
     double vx=to.x+.5-x,vz=to.z+.5-z,dist=Math.hypot(vx,vz);
     if(airborne)dy=velocity;
     // Never enter an upward step's column until the ordinary arc actually clears its floor.
     if(dist>.015&&(to.y<=from.y||landed||y+dy>=to.y)){
       double dd=Math.min(max,dist);dx=dd*vx/dist;dz=dd*vz/dist;
     }
     int nx=(int)Math.floor(x+dx),nz=(int)Math.floor(z+dz);
     boolean atDestination=nx==to.x&&nz==to.z;
     int supportY=atDestination?to.y:from.y; // flat diagonal side cells have the same proven support
     // A 0.6-block-wide player can still stand on the source while its
     // center crosses the edge. Begin descent only after its whole footprint
     // enters the destination, not while straddling a high source floor.
     boolean insideTarget=atDestination&&x+dx>=to.x+.30&&x+dx<=to.x+.70&&z+dz>=to.z+.30&&z+dz<=to.z+.70;
     if(!airborne&&to.y<from.y&&!landed&&insideTarget){airborne=true;velocity=-.0784;dy=velocity;}
     if(airborne){
       velocity=(velocity-.08)*.98;
       if(dy<=0&&y>=supportY&&y+dy<=supportY){
         dy=supportY-y;velocity=0;airborne=false;
         // An unexpectedly short jump lands on the genuine origin. Let the next
         // iteration replan rather than move sideways into an uncleared riser.
         if(!atDestination&&to.y>from.y)return new Step(dx,dy,dz,jumpStart,false,true);
         landed=true;
       }
     }
     boolean done=!airborne&&Math.hypot(to.x+.5-(x+dx),to.z+.5-(z+dz))<.016&&Math.abs(y+dy-to.y)<=.035;
     return new Step(dx,dy,dz,jumpStart,airborne&&velocity>0,done);
   }
 }
 /** Bounded weighted graph over only actual ready/delivered supported columns.
  * Flat diagonals require both orthogonal supports; a missing corner is not a
  * path. Prefer progress along the same fixed primary heading to reduce
  * unnecessary lateral zig-zags. Deterministic detours remain possible. */
 private static final class RoutePlanner{
   final double originX,originZ;
   final int primary;
   int hx,hz,plans,detours,detourSign=0;
   double furthestPrimary,furthestSide;
   double peerX=Double.NaN,peerZ=Double.NaN;
   Cell goal;
   Column observed;
   final Map<Column,Integer> visits=new HashMap<>();
   RoutePlanner(double x,double z,int direction){originX=x;originZ=z;primary=direction;hx=direction;hz=0;}
   void resetGoal(){goal=null;}
   void observePeer(double x,double z){peerX=x;peerZ=z;}
   void clearPeer(){peerX=peerZ=Double.NaN;}
   double primaryAt(Cell c){return (c.x+.5-originX)*primary;}
   double sideAt(Cell c){return (c.z+.5-originZ)*detourSign;}
   void traversed(Cell c){
     visits.merge(c.column(),1,Integer::sum);
     furthestPrimary=Math.max(furthestPrimary,primaryAt(c));
     if(detourSign!=0)furthestSide=Math.max(furthestSide,sideAt(c));
   }
   void observe(GroundSnapshot map){
     if(!map.grounded)return;
     var here=new Column((int)Math.floor(map.x),(int)Math.floor(map.z));
     if(!here.equals(observed)){
       visits.putIfAbsent(here,1);observed=here;
       furthestPrimary=Math.max(furthestPrimary,(map.x-originX)*primary);
       if(detourSign!=0)furthestSide=Math.max(furthestSide,(map.z-originZ)*detourSign);
     }
   }
   private static boolean step(Cell from,Cell to){
     return Math.abs(to.x-from.x)+Math.abs(to.z-from.z)==1 && Math.abs(to.y-from.y)<=1
       && (to.y<=from.y||from.jumpClear&&to.jumpClear) && (to.y>=from.y||to.jumpClear);
   }
   private static boolean step(GroundSnapshot map,Cell from,Cell to,Set<Long> coords){
     if(!delivered(from,coords)||!delivered(to,coords))return false;
     int dx=Math.abs(to.x-from.x),dz=Math.abs(to.z-from.z);
     if(dx+dz==1)return step(from,to);
     return dx==1&&dz==1&&from.y==to.y&&map.flatAt(to.x,from.y,from.z,coords)!=null&&map.flatAt(from.x,from.y,to.z,coords)!=null;
   }
   private record Node(Cell cell,double cost,int order){}
   Cell firstStep(GroundSnapshot map,Cell current,Set<Long> coords){
     if(current==null || !delivered(current,coords))return null;
     Map<Cell,Cell> parent=new LinkedHashMap<>();Map<Cell,Double> cost=new HashMap<>();
     PriorityQueue<Node> queue=new PriorityQueue<>(Comparator.comparingDouble(Node::cost).thenComparingInt(Node::order));
     int order=0;parent.put(current,current);cost.put(current,0.0);queue.add(new Node(current,0,order++));
     // Fixed canonical neighbor order, independent of temporary detour headings.
     int[][] steps={{primary,0},{primary,1},{primary,-1},{0,1},{0,-1},{-primary,1},{-primary,-1},{-primary,0}};
     while(!queue.isEmpty()){
       Node n=queue.remove();Cell c=n.cell;
       if(n.cost>cost.get(c)+1e-9)continue;
       for(int[] d:steps)for(Cell next:map.cells.getOrDefault(new Column(c.x+d[0],c.z+d[1]),List.of())){
         if(!step(map,c,next,coords))continue;
         int seen=visits.getOrDefault(next.column(),0);
         double nc=n.cost+Math.hypot(d[0],d[1])+.65*Math.abs(next.y-c.y)+Math.min(12,2.5*seen);
         if(nc+1e-9>=cost.getOrDefault(next,Double.POSITIVE_INFINITY))continue;
         parent.put(next,c);cost.put(next,nc);queue.add(new Node(next,nc,order++));
       }
     }
     if(goal==null || goal.equals(current) || !parent.containsKey(goal)){
       goal=null;
       // Only NEW progress beyond the historical frontier allows switching back
       // from a coast detour. Repeating a previously reached eastern shore cell
       // cannot reset lateral heading.
       double east=-1,positive=-1,negative=-1;
       for(Cell c:parent.keySet())if(!c.equals(current)&&!visits.containsKey(c.column())){
         east=Math.max(east,primaryAt(c)-furthestPrimary);
         positive=Math.max(positive,c.z-current.z);
         negative=Math.max(negative,current.z-c.z);
       }
       boolean forward=east>=2.0;
       double peerDistance=Double.isFinite(peerX)?Math.hypot(peerX-current.x-.5,peerZ-current.z-.5):0;
       if(forward){hx=primary;hz=0;detourSign=0;}
       else if(detourSign==0){
         // Common deterministic tie break for co-travel; the same coast need not
         // send one client north and the other south. Prefer actual leader when
         // far enough to matter, otherwise positive Z when both are viable.
         if(peerDistance>6&&Math.abs(peerZ-current.z-.5)>4&&
            (peerZ>current.z&&positive>=2||peerZ<current.z&&negative>=2))
           detourSign=peerZ>current.z?1:-1;
         else detourSign=positive>=2||negative<2?1:-1;
         furthestSide=(current.z+.5-originZ)*detourSign;hx=0;hz=detourSign;
       }
       double sideAdvance=-1;
       if(!forward)for(Cell c:parent.keySet())if(!visits.containsKey(c.column()))
          sideAdvance=Math.max(sideAdvance,sideAt(c)-furthestSide);
       boolean lateral=!forward&&sideAdvance>=1.0;
       boolean rendezvous=peerDistance>14;
       double best=-Double.MAX_VALUE;
       for(Cell c:parent.keySet()){
         if(c.equals(current)||visits.containsKey(c.column()))continue;
         double primaryProgress=primaryAt(c)-furthestPrimary;
         double sideProgress=sideAt(c)-furthestSide;
         // When the leader is distant, choose the independently reachable local
         // frontier along its actual direction. Never select peer coordinates
         // outside the guide, and never trust peer support.
         double approach=peerDistance==0?0:peerDistance-Math.hypot(peerX-c.x-.5,peerZ-c.z-.5);
         if(!rendezvous&&forward&&primaryProgress<1.0)continue;
         if(!rendezvous&&lateral&&sideProgress<.5)continue;
         double dist=Math.hypot(c.x-current.x,c.z-current.z);
         double score=rendezvous?
             6.0*approach + .4*dist- .75*cost.get(c):
             forward?
             8.0*primaryProgress-1.6*Math.abs(c.z-current.z)-.8*cost.get(c):
             lateral?
             8.0*sideProgress+ .7*primaryProgress- .8*cost.get(c):
             2.5*dist+1.5*(primaryAt(c)-primaryAt(current))+
             .8*(sideAt(c)-sideAt(current))-.85*cost.get(c);
         if(!rendezvous&&peerDistance>6)score+=2.0*approach;
         if(score>best){best=score;goal=c;}
       }
       // Never turn a fully exhausted local guide into repeated movement in a
       // tiny circle. Wait for a new native guide or fail the motion gate.
       if(goal==null)return null;
       plans++;if(!forward)detours++;
       System.out.println("LOCAL_ROUTE_PLAN goal="+goal.x+","+goal.y+","+goal.z+" heading="+hx+","+hz+" detour="+(!forward)+" reachable="+parent.size()+" frontier="+furthestPrimary+","+furthestSide+" rendezvous="+rendezvous);
     }
     Cell first=goal;
     while(!parent.get(first).equals(current))first=parent.get(first);
     if(!step(map,current,first,coords))throw new AssertionError("unapproved ground edge");
     return first;
   }
 }
 private static void motionContract(Cell from,Cell to,double speed,boolean expectJump){
   EdgeMotion e=new EdgeMotion(from,to);double x=from.x+.5,y=from.y,z=from.z+.5;int jumps=0;
   for(int n=0;n<40;n++){
     Step d=e.advance(x,y,z,speed);
     x+=d.dx;y+=d.dy;z+=d.dz;if(d.jumpStart)jumps++;
     boolean at=(int)Math.floor(x)==to.x&&(int)Math.floor(z)==to.z;
     if(y<(at?to.y:from.y)-1e-8||Math.hypot(d.dx,d.dz)>speed/20.0+1e-8)throw new AssertionError("unsupported position");
     if(d.done){
       if(Math.abs(y-to.y)>1e-8||Math.hypot(x-to.x-.5,z-to.z-.5)>.016||e.airborne||e.velocity!=0||jumps!=(expectJump?1:0))throw new AssertionError("edge landing");
       return;
     }
   }
   throw new AssertionError("edge never completed");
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
   var square=new HashMap<Column,List<Cell>>();
   for(int x=0;x<=1;x++)for(int z=0;z<=1;z++){var c0=new Cell(x,64,z,true);square.put(c0.column(),List.of(c0));}
   var full=new GroundSnapshot(.5,64,.5,1.62,true,false,true,square);var from=new Cell(0,64,0,true);var diag=new Cell(1,64,1,true);
   if(!RoutePlanner.step(full,from,diag,Set.of(0L)))throw new AssertionError("flat supported diagonal lost");
   square.remove(new Column(1,0));
   if(RoutePlanner.step(full,from,diag,Set.of(0L)))throw new AssertionError("unsafe diagonal corner");
   var crossing=new HashMap<Column,List<Cell>>();
   for(int x=15;x<=16;x++)for(int z=15;z<=16;z++){var c0=new Cell(x,64,z,true);crossing.put(c0.column(),List.of(c0));}
   var cross=new GroundSnapshot(15.5,64,15.5,1.62,true,false,true,crossing);
   Cell cfrom=new Cell(15,64,15,true),cto=new Cell(16,64,16,true);
   if(RoutePlanner.step(cross,cfrom,cto,Set.of(0L, (1L<<32)|1))||
      !RoutePlanner.step(cross,cfrom,cto,Set.of(0L,1L,1L<<32,(1L<<32)|1)))throw new AssertionError("undelivered diagonal side");
   var meadow=new HashMap<Column,List<Cell>>();
   for(int x=0;x<=12;x++)for(int z=0;z<=12;z++){var c0=new Cell(x,64,z,true);meadow.put(c0.column(),List.of(c0));}
   var meadowMap=new GroundSnapshot(6.5,64,6.5,1.62,true,false,true,meadow);
   var pEast=new RoutePlanner(6.5,6.5,1);Cell east=pEast.firstStep(meadowMap,new Cell(6,64,6,true),Set.of(0L));
   if(east==null||east.x!=7||east.z!=6||pEast.goal.z!=6)throw new AssertionError("straight route unnecessary zigzag");

   // Rolling shoreline: Stage659 actually oscillated x110..117,z-14..6
   // because local primaryForward forgot the previously reached frontier.
   // Both clients get only their local supported 13x13 guide.
   for(int initialZ:new int[]{0,2}){
     var planner=new RoutePlanner(8.5,initialZ+.5,1);
     var walk=new Cell(8,63,initialZ,true);var path=new HashSet<Column>();path.add(walk.column());
     for(int move=0;move<120;move++){
       var shoreline=new HashMap<Column,List<Cell>>();var got=new HashSet<Long>();
       for(int x=walk.x-6;x<=walk.x+6;x++)for(int z=walk.z-6;z<=walk.z+6;z++){
         // Real local land shape in this synthetic contract only; x<=12.
         if(x>12)continue;
         var cc=new Cell(x,63,z,true);shoreline.put(cc.column(),List.of(cc));
         got.add(((long)(x>>4)<<32)^((z>>4)&0xffffffffL));
       }
       var snap=new GroundSnapshot(walk.x+.5,63,walk.z+.5,1.62,true,false,true,shoreline);
       planner.observe(snap);Cell nextStep=planner.firstStep(snap,walk,got);
       if(nextStep==null||!RoutePlanner.step(snap,walk,nextStep,got))throw new AssertionError("shoreline no safe route");
       walk=nextStep;planner.traversed(walk);
       if(!path.add(walk.column()))throw new AssertionError("shoreline loop");
     }
     if(walk.z-initialZ<80)throw new AssertionError("shoreline not escaping "+walk);
   }

   // Same edge code exercised for both native speeds. Never tunnel below a
   // support or finish with leftover negative velocity.
   for(double speed:new double[]{4.317,5.612}){
     motionContract(from,new Cell(1,65,0,true),speed,true);
     motionContract(from,new Cell(1,63,0,true),speed,false);
     motionContract(from,new Cell(1,64,0,true),speed,false);
     motionContract(from,diag,speed,false);
   }
   System.out.println("P121_ROUTE_CONTRACT detour=true deliveredGuard=true exactFloor=true jumpClear=true edgeLanding=true flatDiagonal=true");

 }
 
}
