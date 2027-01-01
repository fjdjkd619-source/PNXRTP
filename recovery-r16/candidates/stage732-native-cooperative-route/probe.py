"""Stage732 fixture-only read-only actual peer native position, health and mode sidecar.
No core/gameplay edits; no peer prediction or client packet receipt substitution."""
from pathlib import Path
p=Path('build705/R16NetworkReadinessProbe.java')
s=p.read_text()
old='   java.nio.file.Files.move(tmp,target,java.nio.file.StandardCopyOption.ATOMIC_MOVE,java.nio.file.StandardCopyOption.REPLACE_EXISTING);'
assert s.count(old)==1
p.write_text(s.replace(old,old+'''
   // Same native sampled owner and position as ground map. Atomic sidecar;
   // these observations cannot authorise movement through unsupported terrain.
   var peer=java.nio.file.Path.of(".stage732-peer-"+p.getName());
   var peerTmp=java.nio.file.Path.of(peer+".tmp");
   java.nio.file.Files.writeString(peerTmp,String.format(Locale.ROOT,"%d %.6f %.6f %.6f %s %s %.6f %s %s%n",System.currentTimeMillis(),p.getX(),p.getY(),p.getZ(),p.isOnGround(),p.isAlive(),p.getHealth(),p.isSurvival(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING)));
   java.nio.file.Files.move(peerTmp,peer,java.nio.file.StandardCopyOption.ATOMIC_MOVE,java.nio.file.StandardCopyOption.REPLACE_EXISTING);
'''))
print('P121_STAGE732_PEER_PROBE actual native positions, modes and health only')
