package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;

/** Actual stopped native journal reopened with its identical fixture receipt and fixed real ACK targets. */
public final class Stage723ColdProbe {
    static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    public static void main(String[] args)throws Exception{
        Path wal=Path.of(args[0]).toAbsolutePath().normalize(),expected=Path.of(args[1]);
        var receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
        byte[] originalReceipt=Files.readAllBytes(receipt);
        need(sha(originalReceipt).equals(args[3]),"native policy receipt changed");
        List<String> policy=Files.readAllLines(receipt,StandardCharsets.US_ASCII);
        need(policy.size()==7&&policy.get(0).equals("pnxterra-generation-policy-v1")&&policy.get(1).equals("immutable-base-v1"),"native policy receipt format");
        var identity=new GenerationPolicyReceipt.Identity(policy.get(2),policy.get(3),policy.get(4),policy.get(5),policy.get(6));
        List<String> rows=Files.readAllLines(expected,StandardCharsets.US_ASCII);
        need(rows.size()>=10&&rows.size()<=13,"fixed ACK limits");
        String world=new String(Base64.getDecoder().decode(rows.getFirst()),StandardCharsets.UTF_8);
        need(sha(world.getBytes(StandardCharsets.UTF_8)).equals(policy.get(2)),"native world key receipt mismatch");
        long sequence=Long.parseLong(args[2]);
        try(PlacementJournal j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
            need(j.lastSequence()==sequence,"native cold sequence");
            for(String row:rows.subList(1,rows.size())){
                String[] r=row.split("\t",-1);need(r.length==3&&r[2].matches("[a-f0-9]{64}"),"ACK fixture row");
                var target=new ChunkPos(Integer.parseInt(r[0]),Integer.parseInt(r[1]));
                need(j.appliedDigestFor(world,target).orElseThrow().equals(r[2]),"cold ACK mismatch "+target);
                need(j.placementDigestFor(target).equals(r[2]),"cold projection mismatch "+target);
            }
            need(j.lastSequence()==sequence,"cold read appended sequence");
        }
        need(Arrays.equals(originalReceipt,Files.readAllBytes(receipt)),"native cold receipt mutation");
        System.out.println("P121_STAGE723_COLD count="+(rows.size()-1)+" sequence="+sequence+" exactAckProjection=true");
    }
}
