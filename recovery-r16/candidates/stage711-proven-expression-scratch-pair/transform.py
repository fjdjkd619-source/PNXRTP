from pathlib import Path
import subprocess
P=Path('recovery-r16/candidates/stage711-proven-expression-scratch-pair')
sources={'ExpressionFunction.java':('08212025de6729f274258e536fb452ecebf9f314','com/dfsek/terra/addons/noise/samplers/noise'),
         'DynamicClassLoader.java':('4a514f134a40575987ed0a337d293f9c94a43aa1','com/dfsek/paralithic/util')}
def repl(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
for name,(pin,pkg) in sources.items():
 p=P/'upstream'/name
 assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()==pin
 old=p.read_text();new=old
 if name=='ExpressionFunction.java':
    new=repl(new,'import com.dfsek.paralithic.Expression;','import com.dfsek.paralithic.Expression;\nimport com.dfsek.paralithic.util.ExpressionScratch711;')
    new=repl(new,'    private final Expression expression;','    private final Expression expression;\n    private final ExpressionScratch711.Ticket scratch711;')
    new=repl(new,'        expression = p.parse(eq, scope);\n        frequency = 1;','        expression = p.parse(eq, scope);\n        scratch711 = ExpressionScratch711.active() ? ExpressionScratch711.claim(expression.getClass()) : null;\n        frequency = 1;')
    new=repl(new,'        return expression.evaluate(new SeedContext(seed), x, 0, y);','''        if (ExpressionScratch711.enabled())
            return ExpressionScratch711.evaluate(scratch711, expression, new SeedContext(seed), x, 0, y);
        if (ExpressionScratch711.trace()) ExpressionScratch711.noteLegacy(scratch711);
        return expression.evaluate(new SeedContext(seed), x, 0, y);''')
    new=repl(new,'        return expression.evaluate(new SeedContext(seed), x, y, z);','''        if (ExpressionScratch711.enabled())
            return ExpressionScratch711.evaluate(scratch711, expression, new SeedContext(seed), x, y, z);
        if (ExpressionScratch711.trace()) ExpressionScratch711.noteLegacy(scratch711);
        return expression.evaluate(new SeedContext(seed), x, y, z);''')
 else:
    new=repl(new,'        return defineClass(name, data, 0, data.length);','''        if(!ExpressionScratch711.shouldVerify(name,data))return defineClass(name,data,0,data.length);
        // Same private byte snapshot for native defineClass and subsequent verifier.
        byte[] exact=data.clone();
        Class<?> defined=defineClass(name,exact,0,exact.length);
        ExpressionScratch711.observeDefined(defined,exact,this);
        return defined;''')
 for arm,value in (('baseline',old),('candidate',new)):
    out=Path('stage711-src')/arm/pkg/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(value)
