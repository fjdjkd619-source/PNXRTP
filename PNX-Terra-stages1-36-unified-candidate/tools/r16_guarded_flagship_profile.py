"""Finite source-bound operation proof for the eight previously isolated art guards.

Every lexical block/read call (even both sides of branches and code after a break)
is counted for all enclosing constant loops. Coordinates use interval arithmetic.
Accepted exact hashes deliberately pin sources; no generic exception to the
ordinary scoped proof, no ability to change source silently.
"""
import ast,hashlib,re

PINS={
    'fantasy_prism_engine':'cda5a5b9b972c4124167c176fc6c7e52937f14b2f113b0f19d0be25433baaaee',
    'fantasy_echo_labyrinth':'c110826f40f8f35118d7828e3d8d3c7f57d02ee411c53bee22c57426af6d0b26',
    'fantasy_astral_gate':'2511be7ac091d6c3cad3e2375864c45f2f989021afb9a82e675593ebbfd8bf2b',
    'fantasy_ashen_sky_observatory':'bebf0154e5d55d192c36de66b32840a04f77541dc5f30c8afccc1256f41bdad1',
    'fantasy_worldheart_suspended_forge':'910dd80d6bd3270d261f7c0294bdc8cde91f39f5e5a65a0689d0aebdc3979bd0',
    'fantasy_ancient_city':'2a7df460b65f3575b95a76230781ecbad987494c40aaae236b6d0eafa9a1c521',
    'fantasy_canopy_walk':'77db8a1b629fa0a676b061c2cbb5af9ec3822f5b7923366297db2047ff545589',
    'fantasy_dark_citadel':'6dcc96d266e1834c43e69c459f870b6200fe59da95d71c714f4bf7c90f83ec1c',
    'fantasy_leviathan_cage':'11ec086339249d8bd0b5bd9f6e0c6b69b6e598dc267b61a67a94f5fd463f0841',
    'fantasy_sky_burial':'cd375c9ebf9f9fc02e6389b20307a1a47d91ea16a02758a24a1f862c5529c136',
}
# Exact independently generated private marker-only variants; old pinned
# geometry proof stays unchanged. Never accept arbitrary altered sources.
LOOT_PINS={'fantasy_prism_engine': 'fa546753174bc28466ebe9ab4baac3c1e12f272fbf41003944253fdd4b912ce8', 'fantasy_astral_gate': '2c0b587166cca140a7913f5fb0ab1b7c42d7b27ea09b55ced541ff7ec221cf0e', 'fantasy_canopy_walk':'dd5fb3bc23b07807aa7320cb9f61779b0055bfe051662ce15b8d8b763e56f020'}
# Explicit new Luna source guard, old art pin still accepted.
ART_VARIANT_PINS={'fantasy_canopy_walk':'579c97e32111f006919aadc85736bbe7991db5a3f274a5b100961277a7cd7149'}
# Keep offsets identical when masking comments and all string/SNBT literals.
MASK=re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*')
TOKEN=re.compile(r'\bfor\b|\bwhile\b|\b(?:getBlock|block|structure|structureAt)\s*\(|[{}]')
LOOP=re.compile(r'for\s*\(\s*num\s+([A-Za-z_]\w*)\s*=\s*(-?\d+)\s*;\s*\1\s*<=\s*(-?\d+)\s*;\s*\1\s*=\s*\1\s*\+\s*(\d+)\s*\)\s*\{')
CALL=re.compile(r'(getBlock|block)\s*\(\s*([^,()]+),\s*([^,()]+),\s*([^,()]+?)\s*(?:,|\))')
class ProofError(ValueError):pass

def interval(expr,domains):
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) is int:return (n.value,n.value)
        if isinstance(n,ast.Name) and n.id in domains:return domains[n.id]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
            a,b=visit(n.operand);return -b,-a
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub)):
            a,b=visit(n.left);c,d=visit(n.right)
            return (a+c,b+d) if isinstance(n.op,ast.Add) else (a-d,b-c)
        raise ProofError('unsupported exact guard coordinate '+expr)
    return visit(ast.parse(expr.strip(),mode='eval').body)

def analyze(data,sid):
    digest=hashlib.sha256(data).hexdigest()
    if digest not in (PINS.get(sid),LOOT_PINS.get(sid),ART_VARIANT_PINS.get(sid)):return None
    raw=data.decode('utf-8')
    text=MASK.sub(lambda m:' '*len(m[0]),raw)
    # Leviathan's exact only externally carried coordinate variable is
    # initialized to zero and assigned the enumerated trial 0,4,...,16.
    domains={'lift':(0,16)} if sid=='fantasy_leviathan_cage' else {}
    if domains:
        assert raw.count('num lift=0;')==raw.count('lift=trial;')==1
    # The exact scripts must not mutate iteration variables outside their
    # finite for headers. The sole carried lift has the exact pinned assignment
    # above and is bounded by the enumerated trial loop.
    headers=list(LOOP.finditer(text))
    names={m.group(1) for m in headers}
    without_headers=LOOP.sub(lambda m:' '*len(m[0]),text)
    for name in names:
        if re.search(r'\b'+re.escape(name)+r'\s*=(?!=)',without_headers):
            raise ProofError('loop variable modified outside finite header: '+name)
    stack=[];multiplier=1;offset=0
    bounds={'block':None,'getBlock':None};counts={'block':0,'getBlock':0}
    while m:=TOKEN.search(text,offset):
        word=m[0].strip();offset=m.end()
        if word=='for':
            loop=LOOP.match(text,m.start())
            if loop is None:raise ProofError('nonconstant loop at '+str(m.start()))
            name,lo,hi,step=loop.groups();lo,hi,step=int(lo),int(hi),int(step)
            if name in domains or not (-256<=lo<=hi<=256 and 1<=step<=256):raise ProofError('invalid loop domain')
            n=(hi-lo)//step+1
            domains[name]=(lo,lo+(n-1)*step)
            stack.append((name,multiplier));multiplier*=n;offset=loop.end()
        elif word=='{':stack.append(None)
        elif word=='}':
            if not stack:raise ProofError('unbalanced source braces')
            frame=stack.pop()
            if frame is not None:name,multiplier=frame;del domains[name]
        elif word.startswith(('getBlock','block')):
            call=CALL.match(text,m.start())
            if call is None:raise ProofError('invalid exact guard call at '+str(m.start()))
            kind,*args=call.groups();box=[interval(expr,domains) for expr in args]
            counts[kind]+=multiplier
            old=bounds[kind]
            bounds[kind]=box if old is None else [(min(a,c),max(b,d)) for (a,b),(c,d) in zip(old,box)]
        else:raise ProofError('unsupported control/structure call '+word)
    if stack or any(v is None for v in bounds.values()):raise ProofError('unbalanced/empty exact guard')
    return bounds,counts

def profile(data,sid,generator):
    try:r=analyze(data,sid)
    except (ProofError,SyntaxError,AssertionError) as e:raise generator.AnalysisError(str(e)) from e
    if r is None:return None
    b,c=r
    writes=c['block'];reads=c['getBlock']+writes
    if max(writes,reads)>generator.MAX_OPERATIONS:raise generator.AnalysisError('exact guarded flagship operation cap exceeded')
    w=b['block'];r=[(min(a,c),max(b,d)) for (a,b),(c,d) in zip(w,b['getBlock'])]
    def shape(box):return generator.Bounds(*(generator.Interval(a,b) for a,b in box))
    return generator.Profile(sid,shape(w),shape(r),writes,reads,0,{sid},
        f'{generator.PACK_SOURCE}; Terra 016961c19; exact guarded flagship lexical finite loops sha256={hashlib.sha256(data).hexdigest()}; all branches and forced-write reads counted')
