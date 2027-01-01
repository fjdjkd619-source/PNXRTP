"""Add read-only actual typed loopback/config guard to exact Stage705 fixture probe."""
from pathlib import Path
p=Path('build705/R16NetworkReadinessProbe.java')
s=p.read_text()
old=' @Override public void onEnable(){'
assert s.count(old)==1
p.write_text(s.replace(old,old+'''
  // The actual loaded settings, not textual YAML formatting or a preboot assertion.
  var cfg=getServer().getSettings();
  var base=cfg.baseSettings();var nn=cfg.networkSettings().netherNetSettings();
  int wantPort=Integer.getInteger("pnxterra.stage712b.port",-1),wantUdp=Integer.getInteger("pnxterra.stage712b.udp",-1);
  String phase=System.getProperty("pnxterra.stage712b.phase","");
  if(!Set.of("fresh","cold").contains(phase)||wantPort<=0||wantPort>65535||wantUdp<=0||wantUdp>65535
     ||!"127.0.0.1".equals(base.ip())||base.port()!=wantPort||base.maxPlayers()!=2||!"world".equals(base.defaultLevelName())||!"eng".equals(base.language())||base.allowList()||base.xboxAuth()
     ||cfg.playerSettings().spawnRadius()!=2||cfg.gameplaySettings().viewDistance()!=6||cfg.gameplaySettings().forceResources()
     ||cfg.levelSettings().levelThread()||getServer().isLevelThreadMode()||cfg.chunkSettings().tickRadius()!=4||cfg.chunkSettings().generationQueueSize()!=-1
     ||cfg.networkSettings().enableQuery()||!"builtin".equals(nn.signalingMode())||nn.signalingPort()!=wantPort||nn.udpPort()!=wantUdp
     ||!nn.stunServers().isEmpty()||!nn.iceServers().isEmpty()||!nn.advertiseAddresses().equals(List.of("127.0.0.1")))
    throw new IllegalStateException("Stage712b actual typed local fixture settings refused");
  System.out.println("P121_STAGE712B_CONFIG phase="+phase+" ip="+base.ip()+" port="+base.port()+" maxPlayers="+base.maxPlayers()+" world="+base.defaultLevelName()+" lang="+base.language()+" allowList="+base.allowList()+" xboxAuth="+base.xboxAuth()+" spawnRadius="+cfg.playerSettings().spawnRadius()+" viewDistance="+cfg.gameplaySettings().viewDistance()+" forceResources="+cfg.gameplaySettings().forceResources()+" levelThread="+getServer().isLevelThreadMode()+" tickRadius="+cfg.chunkSettings().tickRadius()+" queue="+cfg.chunkSettings().generationQueueSize()+" query="+cfg.networkSettings().enableQuery()+" mode="+nn.signalingMode()+" signaling="+nn.signalingPort()+" udp="+nn.udpPort()+" stun="+nn.stunServers().size()+" ice="+nn.iceServers().size()+" advertise="+String.join(",",nn.advertiseAddresses()));
'''))
print('P121_STAGE712B_TYPED_PROBE only native settings read, existing route unchanged')
