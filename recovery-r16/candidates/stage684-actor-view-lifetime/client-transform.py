from pathlib import Path
import hashlib,sys,subprocess
src=Path('recovery-r16/candidates/stage659-native-survival-edge-motion/NativeTerraOfflineSpawnProbe.java')
assert subprocess.check_output(['git','hash-object',str(src)],text=True).strip()=='ae6d53b5966fd9e98814c6ce88d1dec966811ba2'
s=src.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace('                 @Override public PacketSignal handle(LevelChunkPacket p){','''                 @Override public PacketSignal handle(AddActorPacket p){
                    System.out.println("LOCAL684_ADD runtime="+p.getTargetRuntimeID()+" unique="+p.getTargetActorID());
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(RemoveActorPacket p){
                    System.out.println("LOCAL684_REMOVE unique="+p.getTargetActorID());
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(MoveActorDeltaPacket p){
                    var d=p.getMoveData();
                    // v2168+ decodes optional data fields, not legacy flags.
                    if(d.getNewPositionX()!=null)
                       System.out.println("LOCAL684_MOVE runtime="+d.getActorRuntimeID()+" x="+d.getNewPositionX());
                    return PacketSignal.HANDLED;
                 }
                 @Override public PacketSignal handle(LevelChunkPacket p){''')
replace('                       if(receivedChunks.add(packed)){','''                       if(receivedChunks.add(packed)){
                           if(receivedChunks.size()<=128)Stage684WireShape.check(p);''')
replace('      // Only real survival input after native spawn. The runner must not teleport or grant flight.','''      if(Boolean.getBoolean("pnx.fixture.actorView684")){
        Path done=dir.resolve(".stage684-fixture-done");long until684=System.nanoTime()+TimeUnit.SECONDS.toNanos(180);
        while(!Files.isRegularFile(done)&&System.nanoTime()<until684){
          if(decodeError.get()!=null)throw new IllegalStateException("disconnected during native actor test",decodeError.get());
          Thread.sleep(50);
        }
        if(!Files.isRegularFile(done))throw new IllegalStateException("native actor scenario missing");
        Thread.sleep(1500);
        if(decodeError.get()!=null)throw new IllegalStateException("decode error",decodeError.get());
        System.out.println("LOCAL684_CLIENT_DONE");return;
      }
      // Only real survival input after native spawn. The runner must not teleport or grant flight.''')
Path(sys.argv[1]).write_text(s)
