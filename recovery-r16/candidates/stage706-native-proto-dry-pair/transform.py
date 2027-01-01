from pathlib import Path
import subprocess
S=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXProtoChunk.java')
assert subprocess.check_output(['git','hash-object',str(S)],text=True).strip()=='8aef1616d0a44d1ef70c5c8179e523441ed5616d'
original=S.read_text();s=original
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('    public static org.powernukkitx.block.BlockState water = BlockFlowingWater.PROPERTIES.getDefaultState();',
'''    public static org.powernukkitx.block.BlockState water = BlockFlowingWater.PROPERTIES.getDefaultState();
    private static final boolean DRY706=Boolean.getBoolean("pnxterra.stage706.protoDry");
    private static final boolean TRACE706=Boolean.getBoolean("pnxterra.stage706.protoDry.trace");
    private static final ThreadLocal<long[]> COUNTERS706=ThreadLocal.withInitial(() -> new long[7]);
    private static void trace706(boolean eligible,boolean taken,boolean wet,boolean oldLayerWater,boolean intrinsic,boolean explicitTrue){
        long[] c=COUNTERS706.get();c[0]++;if(eligible)c[1]++;if(taken)c[2]++;if(wet)c[3]++;
        if(oldLayerWater)c[4]++;if(intrinsic)c[5]++;if(explicitTrue)c[6]++;
        if((c[0]&65535L)==0) System.out.println("P121_STAGE706_PROTO thread="+Thread.currentThread().getName()+" total="+c[0]+" eligible="+c[1]+" taken="+c[2]+" wet="+c[3]+" oldLayerWater="+c[4]+" intrinsic="+c[5]+" explicitTrue="+c[6]);
    }''')
replace('''        byte[] waterState = null;
        if (intrinsicWaterPlant || waterlogged) {''',
'''        boolean eligible706=(DRY706||TRACE706) && oldLayerOne==BlockAir.STATE && !previousFluid
                && identifier!=null && !intrinsicWaterPlant && !waterlogged
                && !isWaterIdentifier(identifier) && !Objects.equals(identifier,BlockID.LAVA)
                && !Objects.equals(identifier,BlockID.FLOWING_LAVA);
        // Full native old-layer reads and explicit property/wrapper classification already
        // happened above. Exact canonical AIR second-layer, no previous water and no
        // intrinsic/explicit selected water mean legacy resolve(false,false,null) only
        // allocates a dry Result; old layer-one is not fluid, so exactly the base write.
        if(DRY706 && eligible706){
            chunk.setBlockState(x,y,z,innerBlockState);
            if(TRACE706)trace706(true,true,false,false,false,false);
            return;
        }
        byte[] waterState = null;
        if (intrinsicWaterPlant || waterlogged) {''')
replace('''        } else if (oldLayerOneFluid) {
            chunk.setBlockState(x, y, z, BlockAir.STATE, 1);
        }
    }

    private static boolean isWaterIdentifier''',
'''        } else if (oldLayerOneFluid) {
            chunk.setBlockState(x, y, z, BlockAir.STATE, 1);
        }
        if(TRACE706)trace706(eligible706,false,previousFluid||intrinsicWaterPlant||waterlogged||newStateIsLiquid,
                oldLayerOneFluid,intrinsicWaterPlant,hasWaterloggedProperty&&explicitWaterlogged);
    }

    private static boolean isWaterIdentifier''')
for name,v in [('baseline',original),('candidate',s)]:
 p=Path('stage706-src')/name/S.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v)
