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
                UUID id=UUID.nameUUIDFromBytes(new byte[0]);byte[] value=reader.get(PlayerDataKeys.player(id),new ReadOptions().verifyChecksums(true));
                must(value!=null,"missing saved local fixture player");
                try(var nbt=NbtUtils.createGZIPReader(new ByteArrayInputStream(value))){
                    NbtMap player=(NbtMap)nbt.readTag();NbtMap skin=player.getCompound("Skin");
                    must(skin.getString("ModelId").equals("R16FixtureSkin"),"not the actual network fixture skin");
                    must(skin.getInt("SkinImageWidth")==64&&skin.getInt("SkinImageHeight")==64&&skin.getByteArray("Data").length==64*64*4,"skin dimensions");
                    must(!skin.containsKey("GeometryData"),"absent optional geometry became fabricated");
                    must(skin.getByteArray("SkinAnimationData").length==0,"classic empty animation not preserved");
                    System.out.println("LOCAL_LOGOUT_SKIN_PERSISTENCE_PASS valid saved classic 64x64 skin, absent geometry, empty animation");
                }
            }
        }finally{try(var files=Files.walk(copy)){for(var p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
    }
}
