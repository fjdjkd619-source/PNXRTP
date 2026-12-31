package com.dfsek.terra.addons.noise.samplers.noise;
/** Exact 3D CellValue-only mathematical specialization. Used only in an
 * isolated native bytecode experiment. NaN means fall back to untouched original. */
public final class P121CellValueMath {
 public static final boolean SHADOW=Boolean.getBoolean("pnxterra.cellvalue.native.shadow");
 private static final class Lattice {
  boolean valid,primed;int seed,x,y,z;long jitter;double[] vectors;
  final int[] h=new int[27],xs=new int[27],ys=new int[27],zs=new int[27];
  final double[] dx=new double[27],dy=new double[27],dz=new double[27];
 }
 private static final class State {
  final Lattice[] slots=new Lattice[8];long calls,hits,cold,skipped;int missStreak,skip;
  State(){for(int i=0;i<slots.length;i++)slots[i]=new Lattice();}
 }
 private static final ThreadLocal<State> state=ThreadLocal.withInitial(State::new);
 public static double fast(int seed,double px,double py,double pz,double jitter,int distance,double[] vectors){
  if(!Double.isFinite(px)||!Double.isFinite(py)||!Double.isFinite(pz)||!Double.isFinite(jitter)||Math.abs(jitter)>2
     ||Math.abs(px)>Integer.MAX_VALUE-4d||Math.abs(py)>Integer.MAX_VALUE-4d||Math.abs(pz)>Integer.MAX_VALUE-4d
     ||distance<0||distance>3||vectors.length!=1024)return Double.NaN;
  State st=state.get();st.calls++;if(st.skip>0){st.skip--;st.skipped++;return Double.NaN;}
  int cx=(int)Math.round(px),cy=(int)Math.round(py),cz=(int)Math.round(pz);
  long bits=Double.doubleToRawLongBits(jitter);
  int h=seed^(cx*501125321)^(cy*1136930381)^(cz*1720413743)^(int)bits^(int)(bits>>>32);h^=h>>>16;
  Lattice l=st.slots[h&7];
  if(!l.valid||l.seed!=seed||l.x!=cx||l.y!=cy||l.z!=cz||l.jitter!=bits||l.vectors!=vectors){
   l.valid=true;l.primed=false;l.seed=seed;l.x=cx;l.y=cy;l.z=cz;l.jitter=bits;l.vectors=vectors;
   st.cold++;if(++st.missStreak==32){st.skip=64;st.missStreak=0;}
   return Double.NaN; // untouched original on first cell visit
  }
  st.missStreak=0;
  if(!l.primed){l.primed=true;
   int k=0;
   for(int a=cx-1;a<=cx+1;a++)for(int b=cy-1;b<=cy+1;b++)for(int c=cz-1;c<=cz+1;c++){
    int hash=(seed^(a*501125321)^(b*1136930381)^(c*1720413743))*668265261,i=hash&1020;
    l.h[k]=hash;l.xs[k]=a;l.ys[k]=b;l.zs[k]=c;l.dx[k]=vectors[i]*jitter;l.dy[k]=vectors[i|1]*jitter;l.dz[k]=vectors[i|2]*jitter;k++;
   }
  }else st.hits++;
  double best=Double.MAX_VALUE;int nearest=0;
  if(distance<=1){
   for(int i=0;i<27;i++){
    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i],xy=dx*dx+dy*dy;if(xy>=best)continue;
    double dz=l.zs[i]-pz+l.dz[i],d=xy+dz*dz;if(d<best){best=d;nearest=l.h[i];}
   }
  }else if(distance==2){
   for(int i=0;i<27;i++){
    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i],xy=Math.abs(dx)+Math.abs(dy);if(xy>=best)continue;
    double dz=l.zs[i]-pz+l.dz[i],d=xy+Math.abs(dz);if(d<best){best=d;nearest=l.h[i];}
   }
  }else{
   for(int i=0;i<27;i++){
    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i],dz=l.zs[i]-pz+l.dz[i];
    double d=(Math.abs(dx)+Math.abs(dy)+Math.abs(dz))+(dx*dx+dy*dy+dz*dz);if(d<best){best=d;nearest=l.h[i];}
   }
  }
  return nearest*4.656612873077393E-10d;
 }
 public static double check(double result,double original){
  if(Double.doubleToRawLongBits(result)!=Double.doubleToRawLongBits(original))throw new IllegalStateException("P121 native CellValue exact bit mismatch");
  return result;
 }
 public static String stats(){State s=state.get();return "calls="+s.calls+" hits="+s.hits+" cold="+s.cold+" skipped="+s.skipped;}
}
