package org.powernukkitx.terra.crosschunk.bounds;
/** Isolated cloud-only exact identity extension. No release authorization. */
public final class Stage724bAddonIdentity {
    private static final String OLD="2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e";
    private static final String NEW="d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b";
    private Stage724bAddonIdentity(){}
    public static boolean accept(String expected,Object actual){
        return OLD.equals(expected) && (OLD.equals(actual)||NEW.equals(actual));
    }
    public static void main(String[] args){
        if(args.length!=1||args[0].equals(OLD)||args[0].equals(NEW)||!args[0].matches("[0-9a-f]{64}"))throw new AssertionError("repacked digest");
        if(!accept(OLD,OLD)||!accept(OLD,NEW)||accept(OLD,args[0])||accept(OLD,"0".repeat(64))||
           accept(OLD,"104bd03121c26692b8b3bef5f45ce6df386f4825bc5b16bfd8d6d64f6c376b4d")||
           accept(OLD,"73a0c03b15559be5614b3b221be98bac86c0092320d6b4578cb299cfee7d67cf")||accept(OLD,"93e27da44da5bca047e7ab1b4323f8670b2ed62bfe9f0fa632f4c108b1bef982")||
           accept(OLD,null)||accept(NEW,NEW)||accept(null,OLD)||accept(OLD,new Object()))throw new AssertionError("exact identity predicate");
        System.out.println("P121_STAGE724B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false");
    }
}
