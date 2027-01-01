package org.powernukkitx.level.format.leveldb;

import org.powernukkitx.level.format.IChunk;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;

/** Opt-in: reorder already encoded independent LE NBT compounds, never live block entity calls. */
public final class StableBlockEntityOrder717 {
    public static final boolean ENABLED=Boolean.getBoolean("pnx.stage717.stableBlockEntityOrder");
    private record Coord(int x,int y,int z){}
    private record Slice(int start,int end,Coord coord){}
    private static final Comparator<Coord> ORDER=Comparator.comparingInt(Coord::x).thenComparingInt(Coord::y).thenComparingInt(Coord::z);
    private StableBlockEntityOrder717(){}
    public static byte[] order(byte[] original,IChunk chunk){
        if(!ENABLED||original==null||original.length==0)return original;
        try{
            var dim=chunk.getDimensionData();
            return ordered(original,chunk.getX(),chunk.getZ(),dim.getMinHeight(),dim.getMaxHeight());
        }catch(RuntimeException malformed){return original;}
    }
    /** Exact raw output; any ambiguity/malformed/duplicate leaves original array unchanged. */
    static byte[] ordered(byte[] original,int cx,int cz,int minY,int maxY){
        if(original==null||original.length==0||original.length>16*1024*1024)return original;
        try{
            Scanner s=new Scanner(original);List<Slice> slices=new ArrayList<>();Set<Coord> positions=new HashSet<>();
            while(s.p<original.length){
                if(slices.size()>=65536)throw new IllegalArgumentException("compound count");
                int start=s.p;require(s.u8()==10);s.string();
                Root root=new Root();s.compound(0,root);
                require(root.x!=null&&root.y!=null&&root.z!=null&&root.id!=null&&!root.id.isEmpty());
                Coord c=new Coord(root.x,root.y,root.z);
                require((c.x>>4)==cx&&(c.z>>4)==cz&&c.y>=minY&&c.y<=maxY&&positions.add(c));
                slices.add(new Slice(start,s.p,c));
            }
            require(s.p==original.length);
            if(slices.size()<2)return original;
            boolean ordered=true;
            for(int i=1;i<slices.size();i++)if(ORDER.compare(slices.get(i-1).coord,slices.get(i).coord)>0){ordered=false;break;}
            if(ordered)return original;
            slices.sort(Comparator.comparing(Slice::coord,ORDER));
            byte[] result=new byte[original.length];int at=0;
            for(Slice slice:slices){int n=slice.end-slice.start;System.arraycopy(original,slice.start,result,at,n);at+=n;}
            require(at==original.length);
            return result;
        }catch(RuntimeException malformed){return original;}
    }
    private static void require(boolean good){if(!good)throw new IllegalArgumentException("ambiguous LE NBT");}
    private static final class Root {Integer x,y,z;String id;}
    private static final class Scanner {
        final byte[] b;int p,nodes;
        final CharsetDecoder decoder=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT);
        Scanner(byte[] b){this.b=b;}
        void need(int n){require(n>=0&&n<=b.length-p);}
        void skip(int n){need(n);p+=n;}
        int u8(){need(1);return b[p++]&255;}
        int u16(){return u8()|(u8()<<8);}
        int i32(){return u8()|(u8()<<8)|(u8()<<16)|(u8()<<24);}
        int size(){int n=i32();require(n>=0&&n<=1000000);return n;}
        String string(){
            int n=u16();need(n);
            try{String s=decoder.decode(ByteBuffer.wrap(b,p,n)).toString();p+=n;return s;}
            catch(CharacterCodingException e){throw new IllegalArgumentException("malformed UTF8",e);}
        }
        void node(int depth){require(depth<=64&&++nodes<=1000000);}
        void compound(int depth,Root root){
            node(depth);Set<String> names=new HashSet<>();
            while(true){
                int kind=u8();if(kind==0)return;
                require(kind>=1&&kind<=12);
                String name=string();require(names.add(name));
                if(root!=null&&(name.equals("x")||name.equals("y")||name.equals("z"))){
                    require(kind==3);node(depth+1);int v=i32();
                    switch(name){case "x"->root.x=v;case "y"->root.y=v;default->root.z=v;}
                }else if(root!=null&&name.equals("id")){
                    require(kind==8);node(depth+1);root.id=string();
                }else payload(kind,depth+1);
            }
        }
        void payload(int kind,int depth){
            node(depth);
            switch(kind){
                case 1->skip(1);case 2->skip(2);case 3,5->skip(4);case 4,6->skip(8);
                case 7->skip(size());case 8->string();
                case 9->{int type=u8(),len=size();require(type>=0&&type<=12&&(type!=0||len==0));for(int i=0;i<len;i++)payload(type,depth+1);}
                case 10->compound(depth,null);
                case 11->skip(Math.multiplyExact(size(),4));case 12->skip(Math.multiplyExact(size(),8));
                default->throw new IllegalArgumentException("unknown NBT type");
            }
        }
    }
}
