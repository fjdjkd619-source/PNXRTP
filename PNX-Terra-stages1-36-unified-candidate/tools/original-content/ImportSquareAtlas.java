import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
/** Mechanical engine import for a single ORIGINAL 2 x 2 square albedo atlas. No third-party artwork is loaded. */
public final class ImportSquareAtlas {
    private static final String[] NAMES={"planks_oak","hardened_clay_stained_white","glazed_terracotta_white","amethyst_block"};
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("originalAtlas freshOutputDir");
        BufferedImage a=ImageIO.read(Path.of(args[0]).toFile());
        if(a==null || a.getWidth()!=a.getHeight() || a.getWidth()<128 || (a.getWidth()&1)!=0)throw new IllegalArgumentException("square even 2x2 atlas required");
        Path root=Files.createDirectory(Path.of(args[1]));var out=Files.createDirectories(root.resolve("textures/blocks"));int half=a.getWidth()/2;
        var icon=new BufferedImage(128,128,BufferedImage.TYPE_INT_RGB);
        for(int i=0;i<4;i++){var tile=new BufferedImage(32,32,BufferedImage.TYPE_INT_RGB);
            for(int y=0;y<32;y++)for(int x=0;x<32;x++){int pixel=a.getRGB((i%2)*half+(2*x+1)*half/64,(i/2)*half+(2*y+1)*half/64);
                if((pixel>>>24)!=255)throw new IllegalArgumentException("translucent pixel in opaque source");tile.setRGB(x,y,pixel);}
            for(int yy=0;yy<64;yy++)for(int xx=0;xx<64;xx++)icon.setRGB((i%2)*64+xx,(i/2)*64+yy,tile.getRGB(xx/2,yy/2));
            ImageIO.write(tile,"png",out.resolve(NAMES[i]+".png").toFile());
        }
        ImageIO.write(icon,"png",root.resolve("pack_icon.png").toFile());
    }
}
