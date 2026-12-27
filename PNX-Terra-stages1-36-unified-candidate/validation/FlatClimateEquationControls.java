package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import com.dfsek.paralithic.Expression;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.util.collection.ProbabilityCollection;
import com.dfsek.terra.api.noise.NoiseSampler;
/** Evaluate the actual private YAML selector function bodies in the pinned expression engine. */
public final class FlatClimateEquationControls {
    static Expression expression(String s,String... vars)throws Exception{Scope scope=new Scope();for(String v:vars)scope.addInvocationVariable(v);return new Parser().parse(s,scope);}
    static int slot(double value){var collection=new ProbabilityCollection<Integer>();for(int i=0;i<4;i++)collection.add(i,1);var sampler=new NoiseSampler(){public double noise(long seed,double x,double z){return value;}public double noise(long seed,double x,double y,double z){throw new AssertionError();}};int got=collection.get(sampler,0,0,0);if(got!=MathUtil.normalizeIndex(value,4))throw new AssertionError("slot mismatch");return got;}
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("old+new actual selector, actual hermite, actual clamped interpolation templates");
        var old=expression(Files.readString(Path.of(args[0])).strip(),"elevation","flatness","highlands","lowlands");var fix=expression(Files.readString(Path.of(args[1])).strip(),"elevation","flatness","highlands","lowlands","maximum");
        var hermite=expression(Files.readString(Path.of(args[2])).strip(),"x");var text=Files.readString(Path.of(args[3])).strip();String inner="hermite((t-bt)/(at-bt))";if(text.split(java.util.regex.Pattern.quote(inner),-1).length!=3)throw new IllegalArgumentException("unexpected interpolation body");var clamp=expression(text.replace(inner,"innerValue"),"t","at","a","bt","b","innerValue");
        int checks=0,redFlats=0,greenFlats=0;double threshold=.26,bt=.61,max=.95;
        for(int i=-1000;i<=1000;i++){double t=i/500.0;double h=hermite.evaluate((t-bt)/(threshold-bt));double f=clamp.evaluate(t,threshold,max,bt,0,h);
            if(f<0||f>max||t<=threshold&&f!=max||t>=bt&&f!=0)throw new AssertionError("flatness range "+f);
            for(double e:new double[]{.149,.15,.151,.4,.401}){int before=slot(old.evaluate(e,f,.4,.15)),after=slot(fix.evaluate(e,f,.4,.15,max));int oldExpected=e>.4?3:e>.15?2:1,expected=e>.4?3:e>.15?2:f==max?0:1;
                if(before!=oldExpected||after!=expected)throw new AssertionError("unexpected route "+before+"/"+after);if(before==0)redFlats++;if(after==0)greenFlats++;checks++;}
        }
        for(double f:new double[]{0,.25,.95,1}){if(slot(fix.evaluate(.1,f,.4,.15,0))!=1)throw new AssertionError("disabled flatness");checks++;}
        if(slot(fix.evaluate(.1,Math.nextDown(.95),.4,.15,.95))!=1||slot(fix.evaluate(.1,.95,.4,.15,.95))!=0||slot(fix.evaluate(.1,.5,.4,.15,.5))!=0||slot(fix.evaluate(.1,1,.4,.15,1))!=0)throw new AssertionError("configured plateau");
        if(redFlats!=0||greenFlats<=0)throw new AssertionError("no counterfactual");System.out.println("NATIVE_PARALITHIC_WEIGHTED_ROUTE_PASS checks="+(checks+4)+" oldFlatSlots="+redFlats+" newFlatSlots="+greenFlats+" disabledFactorRemainsLow=true thresholdBoundary=true");
    }
}
