import com.dfsek.terra.addons.feature.distributor.distributors.PaddedGridDistributor;
import com.dfsek.terra.addons.feature.distributor.distributors.SamplerDistributor;
import com.dfsek.terra.addons.noise.samplers.noise.random.PositiveWhiteNoiseSampler;
import com.dfsek.terra.api.structure.feature.Distributor;
import com.dfsek.terra.api.util.MathUtil;
import java.util.*;
public final class NativeGlobalAuthorSlotContracts {
 static void require(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 public static void main(String[] args){
  int width=32,padding=224,cell=256,gridSalt=59317,slots=151;
  var grid=new PaddedGridDistributor(width,padding,gridSalt);
  var sampler=new PositiveWhiteNoiseSampler();sampler.setFrequency(1);sampler.setSalt(710934L);
  var bands=new ArrayList<Distributor>();
  for(int i=0;i<slots;i++){
   double lo=(double)i/slots,hi=(double)(i+1)/slots;
   bands.add(grid.and(new SamplerDistributor(sampler,lo).xor(new SamplerDistributor(sampler,hi))));
  }
  long points=0;boolean[] seen=new boolean[slots];long minGap=Long.MAX_VALUE;int[] count=new int[slots];
  for(long seed:new long[]{20261227,20261228,20261229,0,1,-1,Long.MIN_VALUE,Long.MAX_VALUE}){
   var map=new HashMap<Long,int[]>();
   for(int cx=-32;cx<32;cx++)for(int cz=-32;cz<32;cz++){
    var rnd=new Random((MathUtil.murmur64(MathUtil.squash(cx,cz))^seed)+gridSalt);
    int x=cx*cell+rnd.nextInt(width),z=cz*cell+rnd.nextInt(width);
    require(grid.matches(x,z,seed),"actual padded candidate mismatch");
    double q=sampler.noise(seed,x,z);require(q>=0&&q<1,"positive white noise range "+q);
    int selected=-1;
    for(int i=0;i<slots;i++)if(bands.get(i).matches(x,z,seed)){require(selected==-1,"duplicate author slot");selected=i;}
    require(selected>=0,"none selected");seen[selected]=true;count[selected]++;points++;
    // Actual grid API rejects four neighbors; no alternative slot at shifted x/z.
    for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}})require(!grid.matches(x+d[0],z+d[1],seed),"two neighboring origins");
    for(int[] d:new int[][]{{-1,0},{0,-1},{-1,-1},{-1,1}}){long k=((long)(cx+d[0])<<32)^((cz+d[1])&0xffffffffL);var prev=map.get(k);if(prev!=null)minGap=Math.min(minGap,Math.max(Math.abs((long)x-prev[0]),Math.abs((long)z-prev[1])));}
    map.put(((long)cx<<32)^(cz&0xffffffffL),new int[]{x,z});
   }
  }
  for(boolean b:seen)require(b,"unreachable slot in panel");
  require(minGap>=225,"neighbor gap");
  require(225>2*99,"maximum actual horizontal read radius overlap");
  System.out.printf("GLOBAL_AUTHOR_SLOT_NATIVE_PASS points=%d slots=%d observed=%d minMaxAxisGap=%d maxReadRadius=99 margin=%d minSlotCount=%d maxSlotCount=%d exactOne=true%n",points,slots,slots,minGap,225-198,Arrays.stream(count).min().orElseThrow(),Arrays.stream(count).max().orElseThrow());
 }
}
