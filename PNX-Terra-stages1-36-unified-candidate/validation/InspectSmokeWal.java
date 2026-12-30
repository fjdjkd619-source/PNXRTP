import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Read-only diagnostic for one stopped, uncompacted v4 smoke WAL (no checkpoint). */
public class InspectSmokeWal {
    record Pos(int x, int z) {}
    public static void main(String[] args) throws IOException {
        if (args.length != 5) throw new IllegalArgumentException("wal worldKey centerX centerZ reachBlocks");
        int x = Integer.parseInt(args[2]), z = Integer.parseInt(args[3]);
        int reach = Integer.parseInt(args[4]);
        if (reach < 0 || reach > 256) throw new IllegalArgumentException("unsupported smoke reach");
        int r = (reach + 15) / 16;
        Set<Pos> started = new HashSet<>(), completed = new HashSet<>();
        long seq = 0, placements = 0, applied = 0, repeats = 0;
        CRC32C crc = new CRC32C();
        try (var in = new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(args[0]))))) {
            while (true) {
                int first = in.read();
                if (first < 0) break;
                if (first != 0x50 || in.readUnsignedByte()!=0x58 || in.readUnsignedShort()!=0x4a31)
                    throw new IOException("bad frame after " + seq);
                int length = in.readInt();
                if (length < 10 || length > 64*1024*1024) throw new IOException("bad length");
                byte[] payload = new byte[length];
                in.readFully(payload);
                crc.reset();
                crc.update(payload);
                if ((int)crc.getValue()!=in.readInt()) throw new IOException("CRC after " + seq);
                var frame = new DataInputStream(new ByteArrayInputStream(payload));
                if (frame.readUnsignedByte()!=4) throw new IOException("not v4");
                int kind = frame.readUnsignedByte();
                if (frame.readLong()!=++seq) throw new IOException("not contiguous from 1 at " + seq);
                if (kind == 1) { placements++; continue; }
                if (kind == 4) { applied++; continue; }
                if (kind != 2 && kind != 3) throw new IOException("unknown type");
                int size = frame.readInt();
                if (size != length-22 || !args[1].equals(new String(frame.readNBytes(size),
                        java.nio.charset.StandardCharsets.UTF_8))) throw new IOException("unexpected anchor world");
                Pos p = new Pos(frame.readInt(),frame.readInt());
                if (kind==3) {
                    if (!started.add(p)) repeats++;
                } else if (!started.contains(p) || !completed.add(p)) throw new IOException("unexpected completion " + p);
            }
        }
        System.out.printf("frames=%d placements=%d started=%d repeatedStarts=%d completed=%d appliedFrames=%d%n",
                seq,placements,started.size(),repeats,completed.size(),applied);
        started.removeAll(completed);
        System.out.println("unfinished sample=" + started.stream().limit(8).toList());
        for (Pos t : List.of(new Pos(x,z),new Pos(x-1,z),new Pos(x+1,z),new Pos(x,z-1),new Pos(x,z+1))) {
            int done=0, active=0;
            for (int i=-r;i<=r;i++) for (int j=-r;j<=r;j++) {
                Pos p = new Pos(t.x+i,t.z+j);
                if (completed.contains(p)) done++;
                if (started.contains(p)) active++;
            }
            System.out.printf("%s fullEnvelopeCompleted=%d unfinished=%d unstarted=%d%n",
                    t,done,active,(2*r+1)*(2*r+1)-done-active);
        }
    }
}
