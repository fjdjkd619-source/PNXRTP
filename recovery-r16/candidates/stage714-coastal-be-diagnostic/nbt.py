"""Strict little-endian NBT compound sequence decoder for archived synthetic BE bytes."""
import struct,json,hashlib
TYPES={0:'End',1:'Byte',2:'Short',3:'Int',4:'Long',5:'Float',6:'Double',7:'ByteArray',8:'String',9:'List',10:'Compound',11:'IntArray',12:'LongArray'}
class Reader:
    def __init__(self,data):
        if len(data)>16777216:raise ValueError('payload too large')
        self.b=data;self.i=0;self.nodes=0
    def take(self,n):
        if n<0 or self.i+n>len(self.b):raise ValueError('truncated/invalid NBT length')
        x=self.b[self.i:self.i+n];self.i+=n;return x
    def unpack(self,f):
        return struct.unpack('<'+f,self.take(struct.calcsize('<'+f)))[0]
    def string(self):return self.take(self.unpack('H')).decode('utf-8','strict')
    def length(self):
        n=self.unpack('i')
        if not 0<=n<=1000000:raise ValueError('negative/excessive NBT list or array length')
        return n
    def payload(self,t,depth=0):
        self.nodes+=1
        if depth>64 or self.nodes>1000000:raise ValueError('NBT depth/node limit')
        if t not in TYPES or t==0:raise ValueError('unknown/unexpected tag type '+str(t))
        if t in (1,2,3,4):v=self.unpack({1:'b',2:'h',3:'i',4:'q'}[t])
        elif t in (5,6):v=self.take(4 if t==5 else 8).hex() # exact IEEE raw bits, no rounding/NaN normalization
        elif t==7:v=self.take(self.length()).hex() # exact byte array preserved, not string interpretation
        elif t==8:v=self.string()
        elif t==9:
            child=self.unpack('B');n=self.length()
            if child not in TYPES or (child==0 and n):raise ValueError('invalid list type')
            v={'elementType':TYPES[child],'items':[self.payload(child,depth+1) for _ in range(n)]}
        elif t==10:
            pairs={};names=set()
            while True:
                k=self.unpack('B')
                if k==0:break
                if k not in TYPES:raise ValueError('unknown compound tag '+str(k))
                name=self.string()
                if name in names:raise ValueError('duplicate compound key '+repr(name))
                names.add(name);pairs[name]=self.payload(k,depth+1)
            v={k:pairs[k] for k in sorted(pairs)}
        elif t in (11,12):v=[self.unpack('i' if t==11 else 'q') for _ in range(self.length())]
        return {'type':TYPES[t],'value':v}
def decode(data,cx,cz):
    r=Reader(data);items=[];seen=set();original=[]
    while r.i<len(data):
        start=r.i
        if r.unpack('B')!=10:raise ValueError('root BE is not compound')
        name=r.string();tag=r.payload(10);v=tag['value']
        coords=[]
        for key in ('x','y','z'):
            n=v.get(key)
            if not isinstance(n,dict) or n['type']!='Int':raise ValueError('missing/ambiguous definite coordinate '+key)
            coords.append(n['value'])
        eid=v.get('id')
        if not eid or eid['type']!='String' or not eid['value']:raise ValueError('missing/untyped BE id')
        x,y,z=coords
        if x>>4!=cx or z>>4!=cz or not -64<=y<=319:raise ValueError('BE coordinate outside exact target column')
        coord=tuple(coords)
        if coord in seen:raise ValueError('duplicate top-level block-entity coordinate')
        seen.add(coord);original.append(list(coord))
        items.append({'coords':list(coord),'rootName':name,'tag':tag,'rawRange':[start,r.i]})
    assert r.i==len(data)
    canonical=[{k:v for k,v in x.items() if k!='rawRange'} for x in sorted(items,key=lambda q:q['coords'])]
    return canonical,original,items
def canonical_bytes(presence,items):
    return json.dumps({'presence':presence,'entities':items},ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('utf-8')
def compare(a,b,path='$'):
    if type(a)!=type(b):return [{'path':path,'off':a,'other':b}]
    if isinstance(a,dict):
        result=[]
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:result.append({'path':path+'/'+k,'offPresent':k in a,'off':a.get(k),'otherPresent':k in b,'other':b.get(k)})
            else:result.extend(compare(a[k],b[k],path+'/'+k))
        return result
    if isinstance(a,list):
        if len(a)!=len(b):return [{'path':path,'off':a,'other':b}]
        return [v for i,(x,y) in enumerate(zip(a,b)) for v in compare(x,y,path+'/'+str(i))]
    return [] if a==b else [{'path':path,'off':a,'other':b}]
