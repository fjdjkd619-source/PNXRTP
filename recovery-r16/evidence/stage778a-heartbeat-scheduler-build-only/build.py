#!/usr/bin/env python3
"""Stage778 build-only. Run with Java25 JDK, no server initialization, no native tests."""
import hashlib,io,zipfile,sys,json,subprocess,tempfile,pathlib,runpy,os,re,copy
P=pathlib.Path
def run(*a,**kw): return subprocess.run([str(x) for x in a],check=True,**kw)
def sha(b):return hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent
proof=here.parent/'stage778-heartbeat-scheduler-attribution-design'/'source-proof.py'
if len(sys.argv)!=3:raise SystemExit('usage: build.py STAGE703_OUTER_ZIP OUTPUT_DIRECTORY')
outer=P(sys.argv[1]).resolve();out=P(sys.argv[2]).resolve()
if out.exists():raise SystemExit('refuse existing output directory')
for command in ['java','javac']:
    v=subprocess.run([command,'-version'],capture_output=True,text=True,check=True)
    assert re.search(r'\b25(?:\.|\s|$)',v.stdout+v.stderr),(command,v.stdout,v.stderr)
# Exact class and method, branches/exception pins checked before compiling anything.
oldargv=sys.argv;sys.argv=[str(proof),str(outer)]
try: parser=runpy.run_path(str(proof))['P']
finally:sys.argv=oldargv
with zipfile.ZipFile(outer) as z, zipfile.ZipFile(io.BytesIO(z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip'))) as kit:
    raw=kit.read('powernukkitx.jar')
    adapter=kit.read('plugins/PNX-Terra-1.0.0.jar')
assert sha(adapter)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
target={'org/powernukkitx/level/Level.class':{'doTick(I)V':('org/powernukkitx/scheduler/ServerScheduler.mainThreadHeartbeat:(I)V','stage778/HeartbeatProbe.ownerHeartbeat:(Lorg/powernukkitx/scheduler/ServerScheduler;ILorg/powernukkitx/level/Level;)V')},
'org/powernukkitx/scheduler/ServerScheduler.class':{'mainThreadHeartbeat(I)V':('org/powernukkitx/scheduler/AsyncTask.collectTask:()V','stage778/HeartbeatProbe.collect:(Lorg/powernukkitx/scheduler/ServerScheduler;)V'),'runTasks(I)V':('org/powernukkitx/scheduler/TaskHandler.run:(I)V','stage778/HeartbeatProbe.sync:(Lorg/powernukkitx/scheduler/TaskHandler;ILorg/powernukkitx/scheduler/ServerScheduler;)V')}}
asm_pins={
    "ClassReader": "efca034cbe7e2cd8e114815f3dcc2bcc7773b3277c68d53f4c226ca1f14321d2",
    "ClassWriter": "2c32998ed4cee90ebe8c89262572f549380e285115f6a2e034550ea40624ac07",
    "Opcodes": "2b6ca4102c0932a7514e1c63775a8f851bf55cd1afad96db738292598459eb8e",
    "ClassVisitor": "e70c222065f1ff3134e25b1739e2559bf9b5e32b6f280580bd3e05e5e9169ba6",
    "MethodVisitor": "d1cc1391b1983d24920876171811f167ecae9eb9fe4071c3ecf1ef89cffac573"
}
asm_proof={}
with zipfile.ZipFile(io.BytesIO(raw)) as asm_archive:
    for name,pin in asm_pins.items():
        entry='org/objectweb/asm/'+name+'.class'
        data=asm_archive.read(entry)
        assert sha(data)==pin and data[:4]==b'\xca\xfe\xba\xbe' and int.from_bytes(data[6:8],'big')==49,name
        asm_proof[entry]={'sha256':pin,'major':49}
def verify_class(original,patched,methods):
    a,b=parser(original).parse(),parser(patched).parse()
    assert a.name==b.name and a.super==b.super and a.fields==b.fields and a.methods.keys()==b.methods.keys()
    for name,x in a.methods.items():
        y=b.methods[name]
        assert x['access']==y['access']
        if name not in methods:
            assert x==y,(a.name,name,'unmodified method mismatch')
            continue
        oldref,newref=methods[name]
        assert sum(r[2]==oldref for r in x['refs'])==1
        assert sum(r[2]==newref for r in y['refs'])==1
        assert [r[2] for r in x['refs']]==[oldref if r[2]==newref else r[2] for r in y['refs']]
        newpc=next(r[0] for r in y['refs'] if r[2]==newref)
        oldpc=next(r[0] for r in x['refs'] if r[2]==oldref)
        yi=y['ins']; xi=x['ins']; index=next(i for i,r in enumerate(yi) if r[0]==newpc)
        assert yi[index-1][1:]==[42,''],(name,yi[index-1])
        reduced=yi[:index-1]+[[newpc,next(r[1] for r in xi if r[0]==oldpc),'']]+yi[index+1:]
        assert len(reduced)==len(xi) and [r[1] for r in reduced]==[r[1] for r in xi]
        # Map actual original instruction PCs to corresponding transformed instruction PCs;
        # original call anchor maps to new extra receiver to preserve branch/handler landing.
        remap={xrow[0]:yrow[0] for xrow,yrow in zip(xi,reduced)}
        remap[oldpc]=yi[index-1][0]; remap[x['codeLen']]=y['codeLen']
        assert [[remap[p],op,remap[t]] for p,op,t in x['branches']]==y['branches']
        assert [[remap[s],remap[e],remap[h],t] for s,e,h,t in x['handlers']]==y['handlers']
        assert [[remap[p],op] for p,op in x['monitors']]==y['monitors']
        # All existing non-branch operands are identical; only wrapper's CP operand changes.
        branchpcs={r[0] for r in x['branches']}
        for xr,yr in zip(xi,reduced):
            if xr[0]!=oldpc and xr[0] not in branchpcs:
                assert xr[2]==yr[2],(name,xr,yr)
        assert x['locals']==y['locals'] and y['stack']==x['stack']+1
with tempfile.TemporaryDirectory() as d:
    d=P(d);core=d/'core.jar';core.write_bytes(raw)
    classes=d/'classes';classes.mkdir();patcher=d/'patcher';patcher.mkdir()
    run('javac','--release','25','-cp',core,'-d',classes,here/'HeartbeatProbe.java')
    run('javac','--release','25','-cp',core,'-d',patcher,here/'Patch.java')
    with zipfile.ZipFile(core) as src:
        names=src.namelist();assert len(names)==len(set(names)); assert src.testzip() is None
        assert not any(re.match(r'META-INF/[^/]+\.(SF|RSA|DSA|EC)$',n,re.I) for n in names),'signed archive not supported'
        originals={n:src.read(n) for n in target};changed={}
        for i,(n,b) in enumerate(originals.items()):
            a=d/('old'+str(i));o=d/('new'+str(i));a.write_bytes(b)
            run('java','-cp',str(patcher)+os.pathsep+str(core),'stage778.Patch',a,o,core)
            changed[n]=o.read_bytes();verify_class(b,changed[n],target[n])
        additions={str(p.relative_to(classes)):p.read_bytes() for p in classes.rglob('*.class')}
        assert set(additions)=={'stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
        assert not set(additions)&set(names)
        patched=d/'patched.jar'
        with zipfile.ZipFile(patched,'w') as dst:
            for info in src.infolist():dst.writestr(copy.copy(info),changed.get(info.filename,src.read(info.filename)))
            for n,b in additions.items():dst.writestr(n,b)
            dst.comment=src.comment
        with zipfile.ZipFile(patched) as dst:
            assert dst.testzip() is None and dst.namelist()==names+list(additions)
            for n in names:assert dst.read(n)==changed.get(n,src.read(n))
            for n in additions:assert dst.read(n)==additions[n]
            # Reverse class and entry transformations and verify exact original payload bytes.
            inverse=d/'inverse.jar'
            with zipfile.ZipFile(inverse,'w') as r:
                for info in dst.infolist():
                    if info.filename not in additions:r.writestr(copy.copy(info),originals.get(info.filename,dst.read(info.filename)))
                r.comment=dst.comment
            with zipfile.ZipFile(inverse) as r:
                assert r.testzip() is None and r.namelist()==names
                assert all(r.read(n)==src.read(n) for n in names)
            assert src.comment==dst.comment
    # Link and verify actual classes without class initialization or process/server startup.
    run('javac','--release','25','-d',d,here/'Verify.java')
    run('java','-Xverify:all','-cp',str(patched)+os.pathsep+str(d),'stage778.Verify')
    # Separate synthetic wrapper contracts: build stubs and probe together, never load native server.
    stub=d/'stubs';stub.mkdir()
    for rel,source in json.loads((here/'contract-sources.json').read_text()).items():
        p=stub/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    contract=d/'contract';contract.mkdir()
    run('javac','--release','25','-d',contract,here/'HeartbeatProbe.java',*sorted(stub.rglob('*.java')))
    for enabled in ['false','true']:
        run('java','-Xverify:all','-Dpnx.stage778.heartbeatProbe='+enabled,'-cp',contract,'stage778.Contract',enabled)
    report={'scope':'build only, no server initialization/native run','originalCoreSHA256':sha(raw),'patchedCoreSHA256':sha(patched.read_bytes()),
            'originalAdapterSHA256':sha(adapter),'asmOrigin':'exact frozen core, org.objectweb.asm','asmClassPins':asm_proof,'asmVisitorAPI':'ASM8','asmV25ClassFileMajor':69,'asmVersionReleaseMetadata':'not present in frozen archive','asmRuntimeOriginGuardPassed':True,'patchedClassSHA256':{n:sha(b) for n,b in changed.items()},
            'addedClasses':{n:sha(b) for n,b in additions.items()},'rawEntryInverseExact':True,
            'inverseArchiveReencodedSHA256':sha(inverse.read_bytes()),'originalArchiveByteExactRollbackSHA256':sha(raw),
            'untouchedEntryPayloadsExact':True,'exactJarMetadataProven':False,'nativeActivationAuthorized':False,'actualBytecodeAnchorAndHandlerProof':True,'actualClassVerification':True,'syntheticContracts':True,
            'nativeRun':False,'releaseSelection':False}
    out.mkdir();(out/'powernukkitx-diagnostic.jar').write_bytes(patched.read_bytes())
    # Byte-for-byte archive rollback retained separately; entry inverse verified independently above.
    (out/'powernukkitx-exact-original.jar').write_bytes(raw)
    for n,b in {**changed,**additions}.items():
        p=out/'candidate-classes'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    (out/'build-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS: Stage778 build-only artifact and exact rollback')
