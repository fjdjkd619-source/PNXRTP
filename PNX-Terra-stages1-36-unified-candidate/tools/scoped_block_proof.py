"""Optional proof for a CLOSED, pure-arithmetic subset of private architectural Terra scripts.
Parses every token; no sampling/eval(), no externally callable operations except literal block().
Local assignments merge both conditional outcomes; loop-carried assignments and side effects refuse.
"""
import math, re
TOK=re.compile(r'\s*(?:"(?:[^"\\]|\\.)*"|[A-Za-z_]\w*|(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?|<=|>=|==|!=|&&|\|\||[(){};,=+*/%<>!-])')
NAME=re.compile(r'[A-Za-z_]\w*\Z')
PURE={'sin','cos','round','abs','min','max','floor','ceil','sqrt'}
ARITH={'+','-','*','/'}
COMPARE={'<','<=','>','>=','==','!='}
BOOLEAN={'&&','||'}
OPS=ARITH|COMPARE|BOOLEAN
BOOL=object()
def scoped_expression(tokens,env,g,predicate=False):
 """Exactly the grouping of pinned Parser.parseBinaryOperation on a deliberately smaller language.
 In particular 10-2*3+4 = 10-((2*3)+4), NOT (10-(2*3))+4. Groups/args recurse separately.
 Numeric interval hulls for round/trig are conservative rather than emulated point results.
 """
 def reject(why):raise g.AnalysisError('closed scoped expression: '+why)
 if not tokens or len(tokens)>192:reject('expression quota')
 # Pinned Terra rotationDegrees() is a read of the immutable structure
 # orientation. Allow only an exact quarter-turn predicate, never a
 # coordinate expression or argument. Both branches remain counted:
 # this does not rely on mutual exclusivity to reduce the operation bound.
 if predicate and len(tokens)==5 and tokens[:4]==['rotationDegrees','(',')','=='] and tokens[4] in ('0','90','180','270'):
  return BOOL
 pos=0
 def peek():return tokens[pos] if pos<len(tokens) else ''
 def pop():
  nonlocal pos
  if not peek():reject('unexpected end')
  val=tokens[pos];pos+=1;return val
 def need(text):
  if pop()!=text:reject('expected '+text)
 def number(v):
  if v is BOOL:reject('boolean used as number')
  if max(abs(v.low),abs(v.high))>10_000_000:reject('intermediate outside numeric domain')
  return v
 def apply(op,a,b):
  if op in BOOLEAN:
   if a is not BOOL or b is not BOOL:reject('boolean operands required')
   return BOOL
  if op in ('==','!=') and a is BOOL and b is BOOL:return BOOL
  a=number(a);b=number(b)
  if op in COMPARE:return BOOL
  if op=='+':return number(a+b)
  if op=='-':return number(a-b)
  if op=='*':return number(a*b)
  if op=='/':return number(a/b)
  reject('unknown operator')
 def higher(first,second):
  return (first in ('+','-') and second in ('*','/')) or (first in COMPARE and second in ARITH) or (first in BOOLEAN and second in ARITH|COMPARE)
 def atom():
  prefix=pop() if peek() in ('!','-') else None
  t=pop()
  if t=='(':
   v=expression();need(')')
  elif t in ('true','false'):v=BOOL
  elif re.fullmatch(r'[0-9]+(?:[.][0-9]+)?',t):
   v=number(g.Interval.point(float(t)))
  elif t in PURE:
   need('(');args=[number(expression())]
   while peek()==',':pop();args.append(number(expression()))
   need(')');n=2 if t in ('min','max') else 1
   if len(args)!=n:reject(t+' arity')
   u=args[0];L,H=u.low,u.high
   if t in ('sin','cos'):v=g.Interval(-1,1)
   elif t=='round':v=g.Interval(math.floor(L),math.ceil(H))
   elif t=='abs':v=g.Interval(0 if L<=0<=H else min(abs(L),abs(H)),max(abs(L),abs(H)))
   elif t in ('floor','ceil'):
    fn=getattr(math,t);v=g.Interval(fn(L),fn(H))
   elif t=='sqrt':
    if L<0:reject('sqrt domain')
    # Enclose Java Math.sqrt within one representable endpoint ulp.
    v=g.Interval(max(0,math.nextafter(math.sqrt(L),-math.inf)),math.nextafter(math.sqrt(H),math.inf))
   else:
    vv=args[1];fn=min if t=='min' else max;v=g.Interval(fn(L,vv.low),fn(H,vv.high))
  elif t in env:v=number(env[t][0])
  else:reject('unknown/effectful atom '+t)
  if prefix=='!':
   if v is not BOOL:reject('numeric negation with !')
  elif prefix=='-':
   a=number(v);v=g.Interval(-a.high,-a.low)
  return v if v is BOOL else number(v)
 def binary(left):
  op=pop();right=atom()
  if higher(op,peek()):return apply(op,left,binary(right))
  combined=apply(op,left,right)
  return binary(combined) if peek() in OPS else combined
 def expression():
  first=atom()
  return binary(first) if peek() in OPS else first
 result=expression()
 if pos!=len(tokens) or (result is BOOL)!=predicate:reject('unconsumed or incorrect return type')
 return result
def analyze(text,sid,g):
 def reject(why):raise g.AnalysisError('closed scoped proof: '+why)
 src=g.strip_comments(text).strip();ts=[];i=0
 while i<len(src):
  m=TOK.match(src,i)
  if not m:reject('unrecognized token near '+src[i:i+35])
  ts.append(m.group(0).strip());i=m.end()
 if not ts or len(ts)>400000:reject('empty/excessive token stream')
 i=0;writes=g.Bounds();count=0;work=0
 def pop(t=None):
  nonlocal i
  if i>=len(ts) or (t is not None and ts[i]!=t):reject('expected '+str(t))
  a=ts[i];i+=1;return a
 def until(stop):
  out=[];depth=0
  while i<len(ts):
   if ts[i]==stop and depth==0:break
   c=pop()
   if c=='(':depth+=1
   if c==')':
    depth-=1
    if depth<0:reject('unbalanced expression')
   if c in '{};':reject('unclosed or compound expression')
   out.append(c)
  if depth or not out:reject('empty or unbalanced expression')
  pop(stop);return out
 def expression(tokens,env,predicate=False):
  return scoped_expression(tokens,env,g,predicate)
 def sub(env,loop,mult,depth):
  pop('{');a=dict(env);stmts(a,loop,mult,depth+1,True);return a
 def stmts(env,loop,mult,depth,braced):
  nonlocal i,count,work
  if depth>40:reject('nested block quota')
  while i<len(ts) and ts[i]!='}':
   work+=mult
   if work>20_000_000:reject('cumulative statement/iteration ceiling')
   name=pop()
   if name=='for':
    pop('(');pop('num');idx=pop()
    if not NAME.fullmatch(idx) or idx in env:reject('counter shadowing')
    pop('=');lo=expression(until(';'),env);pop(idx);cmp=pop()
    if cmp not in ('<','<=','>','>='):reject('nonmonotone test')
    hi=expression(until(';'),env);pop(idx);pop('=');pop(idx);op=pop();step=pop();pop(')')
    if not step.isdigit() or not 1<=int(step)<=1000000 or (op,cmp) not in (('+','<'),('+','<='),('-','>'),('-','>=')):reject('nonmonotone update')
    # Include both endpoint hulls even when an endpoint is exclusive or an iteration is unreachable.
    it=lo.union(hi);bound=math.ceil((it.high-it.low)/int(step))+2
    newmult=bound*mult
    work+=newmult # tests and increments even for an empty body
    if max(work,newmult)>20_000_000:reject('loop iteration ceiling')
    inner=dict(env);inner[idx]=(it,-1);sub(inner,loop+1,newmult,depth)
   elif name=='if':
    pop('(');expression(until(')'),env,True);yes=sub(env,loop,mult,depth);no=dict(env)
    if i<len(ts) and ts[i]=='else':pop('else');no=sub(env,loop,mult,depth)
    for k in env:env[k]=(yes[k][0].union(no[k][0]),env[k][1])
   elif name=='num':
    var=pop()
    if not NAME.fullmatch(var) or var in env:reject('numeric shadowing')
    pop('=');env[var]=(expression(until(';'),env),loop)
   elif name in env:
    if env[name][1]!=loop:reject('loop-carried mutation or counter write')
    pop('=');env[name]=(expression(until(';'),env),loop)
   elif name=='block':
    pop('(');x=expression(until(','),env);y=expression(until(','),env);z=expression(until(','),env)
    material=pop()
    if not re.fullmatch(r'"[a-zA-Z0-9_:./,=\[\]-]+"',material):reject('nonliteral block state')
    if ts[i]==',':pop(',');flag=pop()
    else:flag='true'
    if flag not in ('true','false'):reject('nonliteral overwrite')
    pop(')');pop(';');writes.include(g.Bounds(x,y,z));count+=mult
    if count>g.MAX_OPERATIONS:reject('conservative effect ceiling exceeds runtime budget')
   else:reject('unsupported statement '+name)
  if braced:pop('}')
 stmts({},0,1,0,False)
 if i!=len(ts) or not writes.complete() or count<1:reject('unconsumed program or no effects')
 return g.Profile(sid,writes,writes,count,count,0,{sid},g.PACK_SOURCE+'; closed scoped pure-block interval proof incl both conditional outcomes')
