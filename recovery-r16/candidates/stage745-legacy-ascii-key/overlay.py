"""Exact Stage703b decoder-only adapter overlay; no real server/deploy."""
import copy,hashlib,json,pathlib,zipfile
P=pathlib.Path('stage745-base/plugins/PNX-Terra-1.0.0.jar')
OUT=pathlib.Path('stage745-output/PNX-Terra-Stage745-TEST.jar')
BASE='org/powernukkitx/terra/crosschunk/journal/'
C=BASE+'JournalShardedIndex.class';H=BASE+'LegacyAsciiKey745.class'
O='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
OLD='680f03e2e32e1b4eb371ac4c2018031258427eb07038df99f611d27fe0f11357'
NEW='7011a7159d0d96ef2f36dbd727aecc44827b5b4be4b0b4fd3f690607d65c380e'
HELPER='d30aa3311f3adaa99b0c265fe3864228d9c5433ccd6a4881366ec6270fcc5645'
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def parse_class(b):
    def u2(p):return int.from_bytes(b[p:p+2],'big')
    def u4(p):return int.from_bytes(b[p:p+4],'big')
    assert b[:4]==b'\xca\xfe\xba\xbe'
    p=10;n=u2(8);cp={};i=1
    while i<n:
        t=b[p];p+=1
        if t==1:
            k=u2(p);p+=2;cp[i]=(t,b[p:p+k]);p+=k
        elif t in (3,4):cp[i]=(t,b[p:p+4]);p+=4
        elif t in (5,6):cp[i]=(t,b[p:p+8]);p+=8;i+=1
        elif t in (7,8,16,19,20):cp[i]=(t,u2(p));p+=2
        elif t in (9,10,11,12,17,18):cp[i]=(t,u2(p),u2(p+2));p+=4
        elif t==15:cp[i]=(t,b[p],u2(p+1));p+=3
        else:raise AssertionError(t)
        i+=1
    def name(i):
        q=cp[i]
        return q[1].decode() if q[0]==1 else '/'.join(name(x) for x in q[1:] if isinstance(x,int))
    p+=6;p+=2+2*u2(p);fields={};methods={}
    for out in (fields,methods):
        n=u2(p);p+=2
        for j in range(n):
            start=p;a=u2(p);nm=name(u2(p+2));d=name(u2(p+4));nattrs=u2(p+6);p+=8;attrs={}
            for k in range(nattrs):
                an=name(u2(p));al=u4(p+2);p+=6
                assert an not in attrs
                attrs[an]=b[p:p+al];p+=al
            assert nm+d not in out
            out[nm+d]=(a,b[start:p],attrs)
    attrs={};cnt=u2(p);p+=2
    for x in range(cnt):
        n=name(u2(p));l=u4(p+2);p+=6;assert n not in attrs
        attrs[n]=b[p:p+l];p+=l
    assert p==len(b)
    return cp,fields,methods,attrs,name
def body(attrs):
    x=attrs['Code'];ln=int.from_bytes(x[4:8],'big');code=x[8:8+ln]
    count=int.from_bytes(x[8+ln:10+ln],'big');return code,count,x[10+ln:10+ln+8*count]
def inverse(a,b):
    ca,fa,ma,aa,na=parse_class(a);cb,fb,mb,ab,nb=parse_class(b)
    assert all(cb.get(i)==v for i,v in ca.items())
    # Class attribute ordering may be normalized by ASM; every attribute's
    # bytes and every unrelated original field/method_info remain exact.
    assert fa==fb and aa==ab and ma.keys()==mb.keys()
    key='decodeKey([B)Ljava/lang/String;'
    assert [k for k in ma if ma[k]!=mb[k]]==[key] and len(ma)-1==44
    assert ma[key][0]==mb[key][0]==10
    assert {k:v for k,v in ma[key][2].items() if k!='Code'}=={k:v for k,v in mb[key][2].items() if k!='Code'}
    old,n,e=body(ma[key][2]);new,m,f=body(mb[key][2])
    assert sha(old)=='50c000e9ed439040012b125da7e0fb5c248c26fcec9c31566bdd2ede7537fe4f'
    assert n==m==1 and e.hex()=='0000001c001d032c' and f.hex()=='0010002c0030032c'
    assert len(old)==42 and len(new)==61 and new[:16].hex()=='b203f199000d2ab803f459c60004b057'
    assert new[16:44]==old[:28] and new[44:47].hex()=='b803f7' and new[47:]==old[28:]
    assert new[16:44]+new[47:]==old
    assert nb(1009)==BASE+'LegacyAsciiKey745/ENABLED/Z'
    assert nb(1012)==BASE+'LegacyAsciiKey745/tryAscii/([B)Ljava/lang/String;'
    assert nb(1015)==BASE+'LegacyAsciiKey745/legacySuccess/()V'
    return {'unrelatedMethodsRawExact':44,'classAttrsByNameRawExact':sorted(aa),'oldCodeSha':sha(old),'inverseExact':True,'oldException':e.hex(),'newException':f.hex()}
def main():
    assert file_sha(P)==O and not OUT.exists()
    d=pathlib.Path('stage745-classes/candidate')
    entries={p.relative_to(d).as_posix():p.read_bytes() for p in d.rglob('*.class')}
    assert set(entries)=={C,H}
    assert sha(entries[C])==NEW and sha(entries[H])==HELPER
    with zipfile.ZipFile(P) as a:
        assert len(a.namelist())==len(set(a.namelist())) and a.testzip() is None and C in a.namelist() and H not in a.namelist()
        old=a.read(C);assert sha(old)==OLD
        proof=inverse(old,entries[C])
        with zipfile.ZipFile(OUT,'x') as out:
            for i in a.infolist():out.writestr(copy.copy(i),entries[C] if i.filename==C else a.read(i.filename))
            i=zipfile.ZipInfo(H,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;out.writestr(i,entries[H])
    with zipfile.ZipFile(P) as a,zipfile.ZipFile(OUT) as b:
        x,y=set(a.namelist()),set(b.namelist())
        assert len(y)==len(b.namelist()) and y-x=={H} and x<=y and b.testzip() is None
        assert {n for n in x if a.read(n)!=b.read(n)}=={C}
        assert all(b.read(n)==v for n,v in entries.items())
    proof.update(oldAdapter=O,adapter=file_sha(OUT),oldClassSHA=OLD,newClassSHA=NEW,helperSHA=HELPER,unchangedJarEntries=len(x)-1,productionAcceptance=False)
    pathlib.Path('stage745-output/core-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('P121_STAGE745_EXACT_OVERLAY',json.dumps(proof,sort_keys=True))
if __name__=='__main__':main()
