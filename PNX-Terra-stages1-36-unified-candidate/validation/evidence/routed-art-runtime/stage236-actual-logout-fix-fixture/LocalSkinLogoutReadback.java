package org.powernukkitx;

import java.io.ByteArrayInputStream;
import java.nio.file.*;
import java.util.*;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;

/** Offline readback of the synthetic local fixture only. Opens a copy, never the original database. */
public final class LocalSkinLogoutReadback {
    static void must(boolean v, String m){if(!v)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception{
        must(args.length==1,"marked disposable fixture root");
        Path root=Path.of(args[0]).toRealPath();
        must(Files.readString(root.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n"),"marked fixture only");
        must(Files.readString(root.resolve("server.exit")).trim().equals("0") && Files.readString(root.resolve("client.exit")).trim().equals("0"),"fixture runner observed both child processes stopped successfully");
        Path db=root.resolve("server_data");Path copy=Files.createTempDirectory("pnx-local-skin-save-");
        try{
            try(var entries=Files.list(db)){for(Path p:entries.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected database entry");Files.copy(p,copy.resolve(p.getFileName()));}}
            try(DB reader=new Iq80DBFactory().open(copy.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
                var rd=new ReadOptions().verifyChecksums(true);
                byte[] mapped=reader.get(PlayerDataKeys.name("R16Fixture"),rd);
                must(mapped!=null&&mapped.length==16,"saved local fixture name mapping");
                var buf=java.nio.ByteBuffer.wrap(mapped);UUID id=new UUID(buf.getLong(),buf.getLong());
                must(id.equals(UUID.nameUUIDFromBytes("pocket-auth-1-xuid:".getBytes(java.nio.charset.StandardCharsets.UTF_8))),"only expected local offline fixture identity");
                byte[] value=reader.get(PlayerDataKeys.player(id),rd);
                must(value!=null,"missing saved local fixture player");
                try(var nbt=NbtUtils.createGZIPReader(new ByteArrayInputStream(value))){
                    NbtMap player=(NbtMap)nbt.readTag();
                    // Server intentionally removes the Skin tag from player DB records.
                    // The focused unit test verifies transient skin NBT; here prove logout save.
                    must(!player.containsKey("Skin")&&player.containsKey("UniqueID")&&player.containsKey("Pos")&&player.containsKey("Inventory"),"player data save incomplete or policy drift");
                }
                byte[] extra=reader.get(PlayerDataKeys.pnxExtra(id),rd);must(extra!=null,"missing player sidecar");
                try(var nbt=NbtUtils.createGZIPReader(new ByteArrayInputStream(extra))){
                    NbtMap side=(NbtMap)nbt.readTag();
                    must(side.getLong("lastPlayed")>0&&side.getString("lastIP").equals("127.0.0.1"),"logout save sidecar absent");
                }
                System.out.println("LOCAL_LOGOUT_PLAYER_PERSISTENCE_PASS exact fixture name mapping, player data and actual logout sidecar, intentional Skin cleanup");
            }
        }finally{try(var files=Files.walk(copy)){for(var p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
    }
}
