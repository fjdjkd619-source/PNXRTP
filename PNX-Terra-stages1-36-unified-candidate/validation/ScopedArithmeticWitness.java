import com.dfsek.terra.addons.terrascript.parser.Parser;
import com.dfsek.terra.addons.terrascript.script.builders.UnaryNumberFunctionBuilder;
import java.io.BufferedReader;
import java.io.InputStreamReader;
/** Parses and executes actual nested TerraScript addon, without touching a world. */
public final class ScopedArithmeticWitness {
    public static void main(String[] args) throws Exception {
        var input=new BufferedReader(new InputStreamReader(System.in)); int passed=0;
        for(String row;(row=input.readLine())!=null;){
            String[] col=row.split("\t",-1);
            if(col.length!=3)throw new IllegalArgumentException("three fields required");
            String script="num value="+col[0]+"; if(value < ("+col[1]+")) {fail;} if(value > ("+col[2]+")) {fail;}";
            var executable=new Parser(script).registerFunction("round",new UnaryNumberFunctionBuilder(n->Math.round(n.doubleValue()))).parse();
            if(!executable.execute(null))throw new AssertionError("actual pinned parser result outside envelope: "+row);
            passed++;
        }
        if(passed<1)throw new AssertionError("empty corpus");
        System.out.println("Actual pinned TerraScript parsed/executed "+passed+" numeric interval checks: PASS");
    }
}
