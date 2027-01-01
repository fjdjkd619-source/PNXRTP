"""Exact retained v9 persistent raw + independent palette/NBT cell decoder, native sidecar cross-check.
Never treats raw-byte parity as satisfied by canonical equality."""
import collections,gzip,hashlib,io,json,pathlib,re,struct

def sha(b):return hashlib.sha256(b).hexdigest()
def field_hash(b):return sha(struct.pack('>ii',0,-1 if b is None else len(b))+(b or b''))
class Reader:
    def __init__(self,data):self.data=data;self.pos=0
    def take(self,n):
        if not (0<=n<=len(self.data)-self.pos):raise ValueError('truncated/invalid bounded field')
        b=self.data[self.pos:self.pos+n];self.pos+=n;return b
    def unpack(self,f):
        v=struct.unpack(f,self.take(struct.calcsize(f)));return v[0] if len(v)==1 else v
    def done(self):return self.pos==len(self.data)
    def blob(self,nullable=True,cap=64*1024*1024):
        n=self.unpack('>i')
        if nullable and n==-1:return None
        if not 0<=n<=cap:raise ValueError('invalid diagnostic blob length')
        return self.take(n)
    def utf(self,endian='<'):
        n=self.unpack(endian+'H')
        return self.take(n).decode('utf-8','strict')
def canonical(payload):
    r=Reader(payload)
    if r.unpack('>B')!=1:raise ValueError('unsupported canonical state codec')
    name=r.utf('>');n=r.unpack('>H')
    if n>256:raise ValueError('unsupported property count')
    props=[]
    for _ in range(n):
        k=r.utf('>');t=r.unpack('>B');v=r.utf('>')
        if t==0 and v not in ('true','false'):raise ValueError('invalid canonical boolean')
        if t==1 and not re.fullmatch(r'-?(0|[1-9]\d*)',v):raise ValueError('invalid canonical integer')
        if t not in (0,1,2):raise ValueError('unsupported canonical property type')
        props.append((k,t,v))
    if not r.done() or props!=sorted(props) or len({p[0] for p in props})!=len(props):raise ValueError('noncanonical native codec payload')
    if not name or ':' not in name:raise ValueError('invalid state identifier')
    return name,tuple(props)
AIR=('minecraft:air',())
# Source-proven pairs only. Native PnxBlockStateCodec uses String.valueOf(getValue());
# EnumPropertyType serializes value.name().toLowerCase(Locale.ENGLISH). These two
# block/property pairs are actual registered enum types, not arbitrary NBT strings.
ENUM_NATIVE_NAMES={
    ('minecraft:seagrass','sea_grass_type'):{'default':'DEFAULT','double_bot':'DOUBLE_BOT','double_top':'DOUBLE_TOP'},
    ('minecraft:wildflowers','minecraft:cardinal_direction'):{'south':'SOUTH','west':'WEST','north':'NORTH','east':'EAST'},
}
def native_enum_value(name,key,v):
    mapping=ENUM_NATIVE_NAMES.get((name,key))
    if mapping is None:return v
    if v not in mapping:raise ValueError('unsupported proven enum persistent value '+name+':'+key+':'+v)
    return mapping[v]
# Strict little-endian persistent (not network/varint NBT), native v9.
def nbt_payload(r,tag,depth):
    if depth>64:raise ValueError('NBT depth cap')
    if tag in (1,2,3,4,5,6):return r.unpack({1:'<b',2:'<h',3:'<i',4:'<q',5:'<f',6:'<d'}[tag])
    if tag==8:return r.utf('<')
    if tag in (7,11,12):
        n=r.unpack('<i');width={7:1,11:4,12:8}[tag]
        if not 0<=n<=4*1024*1024 or n*width>len(r.data)-r.pos:raise ValueError('NBT array cap')
        return r.take(n*width)
    if tag==9:
        item=r.unpack('<B');n=r.unpack('<i')
        if not 0<=n<=65536 or item>12 or item==0 and n:raise ValueError('invalid NBT list')
        return (item,tuple(nbt_payload(r,item,depth+1) for _ in range(n)))
    if tag==10:
        obj={}
        while True:
            child=r.unpack('<B')
            if child==0:return obj
            if child>12:raise ValueError('unsupported NBT tag')
            name=r.utf('<')
            if name in obj or len(obj)>=65536:raise ValueError('duplicate/oversized NBT compound')
            obj[name]=(child,nbt_payload(r,child,depth+1))
    raise ValueError('unsupported NBT payload tag '+str(tag))
def palette_entry(r):
    begin=r.pos
    if r.unpack('<B')!=10:raise ValueError('persistent palette NBT root not compound')
    root=r.utf('<');obj=nbt_payload(r,10,0)
    if 'name' not in obj or obj['name'][0]!=8 or 'states' not in obj or obj['states'][0]!=10:raise ValueError('missing native palette state')
    name=obj['name'][1];props=[]
    if not name or ':' not in name:raise ValueError('invalid persistent state identifier')
    for k,(tag,v) in obj['states'][1].items():
        if tag==1 and v in (0,1):kind,value=0,'true' if v else 'false'
        elif tag==3:kind,value=1,str(v)
        elif tag==8:kind,value=2,native_enum_value(name,k,v)
        else:raise ValueError('unsupported persistent property encoding '+k+':'+str(tag))
        props.append((k,kind,value))
    meta={k:{'tag':t,'value':str(v)[:512]} for k,(t,v) in obj.items() if k not in ('name','states')}
    return (name,tuple(sorted(props))),{'rootName':root,'metadata':meta,'nbtSha256':sha(r.data[begin:r.pos])}
def raw_section(data,sy):
    if data is None:return (None,[[AIR]*4096,[AIR]*4096])
    r=Reader(data);version,layers,y=r.unpack('<BBb')
    if version!=9 or layers not in (1,2) or y!=sy:raise ValueError('unsupported raw v9 section header '+str((version,layers,y,sy)))
    meta={'version':version,'layers':layers,'storedY':y,'storage':[]};allcells=[]
    for _ in range(layers):
        header=r.unpack('<B');bits=header>>1
        if header&1 or bits not in (0,1,2,3,4,5,6,8,16):raise ValueError('unsupported persistent bit width/header '+str(header))
        if bits==0:packed=b'';indexes=[0]*4096;count=1
        else:
            per=32//bits;words=(4096+per-1)//per;packed=r.take(words*4)
            ints=struct.unpack('<'+'I'*words,packed);mask=(1<<bits)-1
            indexes=[(ints[i//per]>>((i%per)*bits))&mask for i in range(4096)]
            count=r.unpack('<i')
            if not 1<=count<=min(1<<bits,65536) or max(indexes)>=count:raise ValueError('invalid persistent palette index/count')
        ordered=[];entry_meta=[]
        for i in range(count):
            state,extra=palette_entry(r);ordered.append(state);entry_meta.append(extra)
        allcells.append([ordered[i] for i in indexes])
        meta['storage'].append({'header':header,'bits':bits,'palette':ordered,'entryMeta':entry_meta,'packedSha256':sha(packed),'packedBytes':len(packed)})
    if not r.done():raise ValueError('trailing raw section bytes')
    if layers==1:allcells.append([AIR]*4096)
    return meta,allcells
def read_dump(path,digest,expected,coord):
    zipped=path.read_bytes()
    if not 0<len(zipped)<=64*1024*1024 or len(zipped)!=digest['bytes'] or sha(zipped)!=digest['sha256']:raise ValueError('native dump archive size/SHA mismatch')
    # Bound decompression even on malformed fixture evidence.
    with gzip.GzipFile(fileobj=io.BytesIO(zipped)) as f:
        data=f.read(96*1024*1024+1)
    if len(data)>96*1024*1024:raise ValueError('dump decompressed cap')
    r=Reader(data)
    if r.unpack('>ii')!=(0x53373135,1):raise ValueError('unsupported fixture dump schema')
    x,z,low,high=r.unpack('>iiii')
    if f'{x},{z}'!=coord or (low,high)!=(-4,19):raise ValueError('fixture target/dimension mismatch')
    full=hashlib.sha256();sections={};nonempty=0;native_raw_mismatches=[]
    for sy in range(low,high+1):
        if r.unpack('>i')!=sy:raise ValueError('fixture section order mismatch')
        raw=r.blob(cap=16*1024*1024)
        full.update(struct.pack('>ii',sy,-1 if raw is None else len(raw)))
        if raw is not None:full.update(raw);nonempty+=1
        count=r.unpack('>i')
        if not 1<=count<=8192:raise ValueError('native sidecar palette count')
        nativepalette=[canonical(r.blob(nullable=False,cap=65536)) for _ in range(count)]
        if r.unpack('>i')!=8192:raise ValueError('native sidecar cell count')
        slots=struct.unpack('>8192H',r.take(8192*2))
        if max(slots)>=len(nativepalette):raise ValueError('native sidecar palette index')
        native=[nativepalette[i] for i in slots]
        # Independent decode every stored raw section, including absent/missing second layer.
        meta,ind=raw_section(raw,sy)
        first=None;diff=0
        for idx in range(4096):
            for layer in (0,1):
                k=idx*2+layer
                if native[k]!=ind[layer][idx]:
                    diff+=1
                    if first is None:first={'x':x*16+(idx>>8),'y':sy*16+(idx&15),'z':z*16+((idx>>4)&15),'layer':layer,'native':native[k],'independent':ind[layer][idx]}
        if diff:native_raw_mismatches.append({'sectionY':sy,'count':diff,'first':first})
        if r.unpack('>i')!=4096:raise ValueError('native live light/biome cell count')
        live=r.take(4096*6)
        for i in range(4096):
            if live[i*6+4]>15 or live[i*6+5]>15:raise ValueError('native light outside nibble range')
        sections[sy]={'raw':raw,'canonicalAll':native,'independentAll':ind,'meta':meta,'live':live}
    biome=r.blob();be=r.blob();extra=r.blob()
    if not r.done():raise ValueError('trailing native dump bytes')
    evidence=[str(nonempty),full.hexdigest(),field_hash(biome),field_hash(be),field_hash(extra)]
    if evidence!=expected:raise ValueError('raw dump differs from independently recorded native proof')
    return sections,{'biome':biome,'blockEntities':be,'extra':extra},native_raw_mismatches
def first_coord(coord,sy,index,layer=None):
    x,z=map(int,coord.split(','))
    out={'x':x*16+(index>>8),'y':sy*16+(index&15),'z':z*16+((index>>4)&15)}
    if layer is not None:out['layer']=layer
    return out
def section_delta(coord,sy,a,b):
    raw_equal=a['raw']==b['raw'];n=0;first=None;ind_n=0;ind_first=None
    for layer in (0,1):
        for i,(p,q) in enumerate(zip(a['independentAll'][layer],b['independentAll'][layer])):
            if p!=q:
                ind_n+=1
                if ind_first is None:ind_first={**first_coord(coord,sy,i,layer),'cold':p,'control':q}
    live_counts=[0,0,0];live_first=[None,None,None]
    for k,(p,q) in enumerate(zip(a['canonicalAll'],b['canonicalAll'])):
        if p!=q:
            n+=1
            if first is None:first={**first_coord(coord,sy,k//2,k%2),'cold':p,'control':q}
    for i in range(4096):
        x=a['live'][i*6:i*6+6];y=b['live'][i*6:i*6+6]
        for j,(aa,bb) in enumerate(zip((x[:4],x[4],x[5]),(y[:4],y[4],y[5]))):
            if aa!=bb:
                live_counts[j]+=1
                if live_first[j] is None:live_first[j]={**first_coord(coord,sy,i),'cold':aa if isinstance(aa,int) else int.from_bytes(aa,'big',signed=True),'control':bb if isinstance(bb,int) else int.from_bytes(bb,'big',signed=True)}
    if raw_equal and n==0 and ind_n==0 and not any(live_counts):return None
    am,bm=a['meta'],b['meta'];palette=[]
    if am is not None and bm is not None:
        for i in range(max(len(am['storage']),len(bm['storage']))):
            ams=am['storage'][i] if i<len(am['storage']) else None;bms=bm['storage'][i] if i<len(bm['storage']) else None
            if ams is None or bms is None:palette.append({'layer':i,'storageMissingCold':ams is None,'storageMissingControl':bms is None});continue
            pp,qq=ams['palette'],bms['palette']
            palette.append({'layer':i,'coldHeader':ams['header'],'controlHeader':bms['header'],'coldBits':ams['bits'],'controlBits':bms['bits'],'coldCount':len(pp),'controlCount':len(qq),
              'orderedSemanticEqual':pp==qq,'semanticMultisetEqual':collections.Counter(pp)==collections.Counter(qq),
              'packedWordsEqual':ams['packedSha256']==bms['packedSha256'],'entryNbtMetadataOrderedEqual':ams['entryMeta']==bms['entryMeta'],
              'coldPaletteOrdered':pp,'controlPaletteOrdered':qq,
              'coldOnlyPaletteEntries': [{'state':s,'count':c,'coldCellOccurrences':a['independentAll'][i].count(s),'controlCellOccurrences':b['independentAll'][i].count(s)} for s,c in (collections.Counter(pp)-collections.Counter(qq)).items()],
              'controlOnlyPaletteEntries':[{'state':s,'count':c,'coldCellOccurrences':a['independentAll'][i].count(s),'controlCellOccurrences':b['independentAll'][i].count(s)} for s,c in (collections.Counter(qq)-collections.Counter(pp)).items()],'coldEntryNbtMetadata':ams['entryMeta'],'controlEntryNbtMetadata':bms['entryMeta']})
    return {'sectionY':sy,'rawEqual':raw_equal,'coldRawPresent':a['raw'] is not None,'controlRawPresent':b['raw'] is not None,
            'coldRawSha256':None if a['raw'] is None else sha(a['raw']),'controlRawSha256':None if b['raw'] is None else sha(b['raw']),
            'coldHeader':None if am is None else {k:am[k] for k in ('version','layers','storedY')},
            'controlHeader':None if bm is None else {k:bm[k] for k in ('version','layers','storedY')},
            'canonicalCellDifferences':n,'firstCanonicalDifference':first,
            'independentPersistedCellDifferences':ind_n,'firstIndependentPersistedDifference':ind_first,'palette':palette,
            'liveCellDifferences':dict(zip(('biome','blockLight','skyLight'),live_counts)),
            'firstLiveDifference':dict(zip(('biome','blockLight','skyLight'),live_first))}
def be_records(data):
    if data is None:return None
    r=Reader(data);records={}
    while not r.done():
        start=r.pos
        if r.unpack('<B')!=10:raise ValueError('block entity root not compound')
        root=r.utf();obj=nbt_payload(r,10,0)
        if any(k not in obj or obj[k][0]!=3 for k in ('x','y','z')):raise ValueError('block entity missing typed xyz')
        key=','.join(str(obj[k][1]) for k in ('x','y','z'))
        if key in records:raise ValueError('duplicate block entity absolute coordinates')
        records[key]={'root':root,'nbt':obj,'sha256':sha(data[start:r.pos]),'bytes':r.pos-start}
    return records
def compare(base,drivers,reports,target):
    result={'targets':{},'issues':[],'rawSectionByteDifferenceTargets':[],'canonicalAllCellDifferenceTargets':[],'independentPersistedCellDifferenceTargets':[],'blockEntityEntryDifferenceTargets':[],'liveBiomeDifferenceTargets':[],'liveBlockLightDifferenceTargets':[],'liveSkyLightDifferenceTargets':[],'metadataDifferenceTargets':[]}
    inventories={};markers={}
    for phase in ('cold','control'):
        d=drivers[phase];folder=base/phase/'raw-v9'
        assert not d.get('rawDumpArchiveError'),d.get('rawDumpArchiveError')
        inv=d['rawDumpInventory'];expected={k.replace(',','_')+'.bin.gz' for k in target};assert set(inv)==expected and {x.name for x in folder.iterdir()}==expected
        log=(base/phase/'server.log').read_text(errors='replace');m={}
        for k,n,h in re.findall(r'P121_STAGE715 DUMP phase='+phase+r' id=(-?\d+,-?\d+) bytes=(\d+) sha256=([a-f0-9]{64}) sections=24 canonicalCells=196608 liveBiomeLight=98304',log):
            assert k not in m;m[k]={'bytes':int(n),'sha256':h}
        assert set(m)==set(target) and all(m[k]==inv[k.replace(',','_')+'.bin.gz'] for k in target),'native dump marker inventory mismatch'
        inventories[phase]=(folder,inv)
    for k in sorted(target):
        try:
            a,b=tuple(read_dump(inventories[p][0]/(k.replace(',','_')+'.bin.gz'),inventories[p][1][k.replace(',','_')+'.bin.gz'],reports[p]['proof'][k]['raw'],k) for p in ('cold','control'))
            if a[2] or b[2]:
                result['issues'].append(k+': independent persistent raw vs native canonical sidecar mismatch')
            changes=[v for sy in range(-4,20) if (v:=section_delta(k,sy,a[0][sy],b[0][sy])) is not None]
            md={n:{'equal':a[1][n]==b[1][n],'coldSha256':field_hash(a[1][n]),'controlSha256':field_hash(b[1][n])} for n in a[1]}
            if any(not v['rawEqual'] for v in changes):result['rawSectionByteDifferenceTargets'].append(k)
            if any(v['canonicalCellDifferences'] for v in changes):result['canonicalAllCellDifferenceTargets'].append(k)
            if any(v['independentPersistedCellDifferences'] for v in changes):result['independentPersistedCellDifferenceTargets'].append(k)
            for x0,j in [('liveBiome','biome'),('liveBlockLight','blockLight'),('liveSkyLight','skyLight')]:
                if any(v['liveCellDifferences'][j] for v in changes):result[x0+'DifferenceTargets'].append(k)
            if not md['blockEntities']['equal']:
                c0,c1=be_records(a[1]['blockEntities']),be_records(b[1]['blockEntities'])
                md['blockEntities'].update({'exactCompoundParityByAbsoluteCoordinates':c0==c1,'coldRecords':c0,'controlRecords':c1})
                if c0!=c1:result['blockEntityEntryDifferenceTargets'].append(k)
            if any(not v['equal'] for v in md.values()):result['metadataDifferenceTargets'].append(k)
            result['targets'][k]={'fullNativeCanonicalCount':196608,'independentNativeSidecarDifferencesCold':a[2],'independentNativeSidecarDifferencesControl':b[2],'sectionDifferences':changes,'rawMetadata':md}
        except Exception as exc:
            result['issues'].append(k+': '+type(exc).__name__+': '+str(exc));result['targets'][k]={'error':type(exc).__name__+': '+str(exc)}
    result['independentDecodeAllTargetsPass']=len(result['targets'])==len(target) and not result['issues']
    result['independentPersistedCellParityPass']=result['independentDecodeAllTargetsPass'] and not result['independentPersistedCellDifferenceTargets']
    result['rawByteParityPass']=result['independentDecodeAllTargetsPass'] and not result['rawSectionByteDifferenceTargets'] and not result['metadataDifferenceTargets']
    return result
