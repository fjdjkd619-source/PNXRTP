from pathlib import Path
import subprocess
p=Path('recovery-r16/candidates/stage659-native-survival-edge-motion/NativeTerraOfflineSpawnProbe.java')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='ae6d53b5966fd9e98814c6ce88d1dec966811ba2'
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
once('''                 @Override public PacketSignal handle(LevelChunkPacket p){
                    var data=p.getSerializedChunkData();int bytes=data==null?0:data.readableBytes();''',
     '''                 @Override public PacketSignal handle(LevelChunkPacket p){
                    org.powernukkitx.network.Stage730Delivery.client(p);
                    var data=p.getSerializedChunkData();int bytes=data==null?0:data.readableBytes();''')
once('''      System.out.println("LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks="+count);
      if(reconnect)''',
     '''      System.out.println("LOCAL_TERRA_SPAWN_PACKET_PASS distinctChunks="+count);
      if(Boolean.getBoolean("pnx.fixture.stage730ReceiptOnly")){
         if(reconnect)throw new IllegalStateException("Stage730 is fresh receipt-only, not reconnect");
         Thread.sleep(1500L);
         if(decodeError.get()!=null)throw new IllegalStateException("native decode failed",decodeError.get());
         System.out.println("LOCAL_STAGE730_NATIVE_RECEIPT_PASS unique="+exactChunkCount.get());
         return;
      }
      if(reconnect)''')
Path('build730/NativeTerraOfflineSpawnProbe.java').write_text(s)
print('P121_STAGE730_EXACT_CLIENT added passive received LevelChunk fingerprint and explicit stationary receipt mode; no motion/render claim')
