package org.powernukkitx.level;
import java.util.Map;
import org.powernukkitx.level.generator.*;
public final class DimensionHoistContracts {
 static final class CustomData extends DimensionData{CustomData(){super(0,-64,319);}@Override public int getMaxHeight(){return 123;}}
 static final class CustomGenerator extends Generator{
  int reads; DimensionData current;
  CustomGenerator(DimensionData d){super(d,Map.of());current=d;}
  @Override public String getName(){return "p121-fallback-test";}
  @Override public void stages(GenerateStage.Builder b){b.start(new GenerateStage(){public void apply(ChunkGenerateContext c){}public String name(){return "p121-fallback";}});}
  @Override public DimensionData getDimensionData(){reads++;return current;}
 }
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  DimensionData a=new DimensionData(0,-64,319),b=new DimensionData(0,-64,319),c=new CustomData();
  need(a!=b&&a.equals(b)&&DimensionHoist.exactData(a)&&DimensionHoist.exactData(b)&&!DimensionHoist.exactData(c));
  need(!DimensionHoist.exactData(null)&&!DimensionHoist.exactTarget(CustomGenerator.class));
  CustomGenerator g=new CustomGenerator(a);
  need(DimensionHoist.admit(g)==null&&g.reads==0);
  need(g.getDimensionData()==a);g.current=b;need(g.getDimensionData()==b);
  g.current=c;need(DimensionHoist.admit(g)==null&&g.reads==2&&g.getDimensionData()==c);
  System.out.println("P121_DIMENSION_HOIST_FALLBACK_CONTRACT_PASS enabled="+Boolean.getBoolean("pnxterra.fixture.dimensionHoist"));
 }
}
