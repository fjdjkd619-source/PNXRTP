#!/usr/bin/env python3
"""Stage741: exact Stage735 run with bounded read-only eligibility observer.
Do not change native route, health, raw/ACK, identity, config or strict analyzer.
"""
import hashlib,pathlib,re,shutil
P=pathlib.Path("recovery-r16/candidates/stage735-attempted-route-trail")
B=pathlib.Path("build705")
def gitsha(path):
    b=path.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pinned(path,want):
    assert gitsha(path)==want,(path,gitsha(path),want);return path.read_text()
s=pinned(P/'run.py','72e292510c33f50f7f8a6acc178da0b66497e42d')
cfg=pinned(P/'fixture_config.py','befaa53cb1a9e20c76391e6935b03d6c0f88da69')
pinned(P/'analyze.py','201f90e51cd1820a979a7f44d114c7e075e71485')
def once(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
once("            '-Dpnxterra.stage712.verifyMirror='+str(ARM=='on').lower(),'-Dpnxterra.stage712.verifyTrace=true',",
     """            '-Dpnxterra.stage712.verifyMirror='+str(ARM=='on').lower(),'-Dpnxterra.stage712.verifyTrace=true',
            '-Dpnxterra.fixture.stage740.privateAccessFastReject=true','-Dpnxterra.fixture.stage740.privateAccessTrace=true',""")
once("try:\n    with (E/'server.log').open('wb') as log:",'''# Stage741 request files live only in this exact disposable fixture root.
# No generation, client movement or gate mutation. Timestamp observation is
# diagnostic only; the original strict comparison still runs unmodified.
request_path=ROOT/'.stage741-phase-requests'
request_tmp=ROOT/'.stage741-phase-requests.tmp'
for p in (request_path,request_tmp):
    if p.exists() or p.is_symlink():
        assert COLD and p.is_file() and not p.is_symlink()
        p.unlink()
requests={}
request_errors=[]
labels=('startup','before-motion','walk-start','walk-end','sprint-start','sprint-end','post-motion')
def request(label,boundary=0):
    if label in requests or request_errors:return
    try:
        assert label in labels and len(requests)<len(labels)
        now=time.time_ns()//1_000_000
        assert 0<=boundary<=now
        proposal={**requests,label:(now,boundary)}
        assert not request_path.is_symlink() and not request_tmp.exists() and not request_tmp.is_symlink()
        with request_tmp.open('x') as out:
            out.write(''.join(f'{k} {v[0]} {v[1]}\\n' for k,v in proposal.items()))
        request_tmp.replace(request_path)
        requests.update(proposal)
    except (OSError,AssertionError) as exc:
        request_errors.append(type(exc).__name__+': '+str(exc))
def phase_requests(logs):
    for mode,short in (('survival-walk','walk'),('survival-sprint','sprint')):
        for edge in ('start','end'):
            times=[]
            for name in names:
                if edge=='start':
                    pat=r'^LOCAL_MOTION_PHASE_START mode='+mode+r' coords=\\d+ x=[-\\d.]+ z=[-\\d.]+ startNanos=\\d+ wallMs=(\\d+)$'
                else:
                    pat=r'^LOCAL_MOTION_PHASE_END mode='+mode+r' before=\\d+ after=\\d+ seconds=[\\d.]+ x=[-\\d.]+ z=[-\\d.]+ corrections=\\d+ endNanos=\\d+ wallMs=(\\d+)$'
                rows=re.findall(pat,logs[name],re.M)
                if len(rows)==1:times.append(int(rows[0]))
            if len(times)==len(names):
                request(short+'-'+edge,max(times) if edge=='start' else min(times))
request('startup')
try:
    with (E/'server.log').open('wb') as log:''')
once("            if len(spawn)==len(names) and joint is None:\n                joint=time.monotonic()",
     "            if len(spawn)==len(names) and joint is None:\n                joint=time.monotonic()\n                request('before-motion')")
once("            if all(c.poll() is not None for c in clients.values()):",
     "            if armed:phase_requests(logs)\n            if all(c.poll() is not None for c in clients.values()):")
once("except Exception as exc:error=type(exc).__name__+': '+str(exc)\nfinally:",
     """        if state=='CLIENT_MOTION_COMPLETE' and server.poll() is None:
            phase_requests({n:text(E/(n+'.log')) for n in names})
            ends=[requests[k][1] for k in ('walk-end','sprint-end') if k in requests]
            request('post-motion',max(ends,default=0))
            # Bounded after actual clients exit, never before/during motion;
            # absence is a separate diagnostic red, not silent native failure.
            deadline=time.monotonic()+8
            while not request_errors and server.poll() is None and time.monotonic()<deadline:
                if re.search(r'^P121_STAGE741_ENDPOINT .* label=post-motion ',text(E/'server.log'),re.M):break
                time.sleep(.1)
except Exception as exc:error=type(exc).__name__+': '+str(exc)
finally:""")
once("sample_cgroup()\nassert sha(ADDON)==ADAPTER_SHA",
     "sample_cgroup()\n(E/'stage741-requests.txt').write_bytes(request_path.read_bytes() if request_path.is_file() and not request_path.is_symlink() else b'')\n(E/'stage741-request-errors.json').write_text(json.dumps(request_errors))\nassert sha(ADDON)==ADAPTER_SHA")
(B/'run741.py').write_text(s)
(B/'fixture_config.py').write_text(cfg)
compile(s,str(B/'run741.py'),'exec')
# Derive only two observer additions in the existing exact read-only plugin.
probe=B/'R16NetworkReadinessProbe.java'
p=probe.read_text()
# Its three existing generators are pinned separately in the workflow.
def pone(a,b):
    global p
    assert p.count(a)==1,a;p=p.replace(a,b)
pone(" private void sample(){"," private void sample(){\n  stage741Observe();")
java=r'''
 private static final Set<String> STAGE741_LABELS=Set.of("startup","before-motion","walk-start","walk-end","sprint-start","sprint-end","post-motion");
 private final Set<String> stage741Seen=new HashSet<>();
 private Level stage741Level;
 private boolean stage741Failed;
 private void stage741Observe(){
  if(stage741Failed||stage741Seen.size()==STAGE741_LABELS.size())return;
  try{
   var path=java.nio.file.Path.of(".stage741-phase-requests");
   if(!java.nio.file.Files.exists(path,java.nio.file.LinkOption.NOFOLLOW_LINKS))return;
   if(java.nio.file.Files.isSymbolicLink(path)||!java.nio.file.Files.isRegularFile(path,java.nio.file.LinkOption.NOFOLLOW_LINKS)
      ||java.nio.file.Files.size(path)>1024||!getServer().isPrimaryThread()||getServer().isLevelThreadMode())
     throw new IllegalStateException("Stage741 exact owner/marker refused");
   Level level=getServer().getDefaultLevel();
   if(level==null)return;
   if(!level.getName().equals("world")||level.getClass()!=Level.class)throw new IllegalStateException("Stage741 unexpected level");
   if(stage741Level==null){
    stage741Level=level;
    var cls=Level.class;
    var source=java.nio.file.Path.of(cls.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
    if(!source.equals(java.nio.file.Path.of("engine/powernukkitx.jar").toRealPath()))throw new IllegalStateException("Stage741 wrong actual core code source");
    try(var in=cls.getResourceAsStream("/org/powernukkitx/level/Level.class")){
     if(in==null)throw new IllegalStateException("Stage741 native class missing");
     String hash=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));
     if(!hash.equals("b2be4048fb7bf2ef39494ce82cfbed426dd12ec8567b3652c6993cc5bb3f9559"))throw new IllegalStateException("Stage741 actual native class mismatch");
    }
    Class<?> helper=Class.forName("org.powernukkitx.level.Stage740PrivateAccessFlag",false,cls.getClassLoader());
    if(helper.getClassLoader()!=cls.getClassLoader()||!f(helper,"ENABLED").getBoolean(null)||!f(helper,"TRACE").getBoolean(null)
       ||!Boolean.getBoolean("pnxterra.fixture.stage740.privateAccessFastReject")||!Boolean.getBoolean("pnxterra.fixture.stage740.privateAccessTrace"))
      throw new IllegalStateException("Stage741 actual loaded flags refused");
    System.out.println("P121_STAGE741_ACTUAL_CORE classSHA=b2be4048fb7bf2ef39494ce82cfbed426dd12ec8567b3652c6993cc5bb3f9559 enabled=true trace=true world=world");
   }
   if(level!=stage741Level)throw new IllegalStateException("Stage741 actual Level identity changed");
   var seenRequests=new HashSet<String>();
   var phase=System.getProperty("pnxterra.stage712b.phase","");
   if(!Set.of("fresh","cold").contains(phase))throw new IllegalStateException("Stage741 bad phase");
   for(String line:java.nio.file.Files.readAllLines(path)){
    var a=line.split(" ",-1);
    if(a.length!=3||!STAGE741_LABELS.contains(a[0])||!seenRequests.add(a[0])||!a[1].matches("[0-9]+")||!a[2].matches("[0-9]+"))
      throw new IllegalStateException("Stage741 malformed request");
    if(stage741Seen.contains(a[0]))continue;
    long requestMs=Long.parseLong(a[1]),boundaryMs=Long.parseLong(a[2]),now=System.currentTimeMillis();
    if(boundaryMs>requestMs||requestMs>now)throw new IllegalStateException("Stage741 future endpoint");
    // All four reads are read-only; never enter a private scope, invoke guard,
    // modify a field, acquire a chunk, or touch publication authority.
    boolean initialized=f(Level.class,"stage740PrivateAccessInitialized").getBoolean(level);
    boolean marked=f(Level.class,"stage740EverEnteredPrivateColdScope").getBoolean(level);
    boolean bypass=f(Level.class,"stage740BypassReported").getBoolean(level);
    boolean entry=f(Level.class,"stage740EntryReported").getBoolean(level);
    long connected=fixtures.values().stream().filter(Player::isConnected).count();
    long wrong=fixtures.values().stream().filter(Player::isConnected).filter(x->x.getLevel()!=level).count();
    System.out.println("P121_STAGE741_ENDPOINT phase="+phase+" label="+a[0]+" requestMs="+requestMs+" boundaryMs="+boundaryMs+" atMs="+now+
         " levelIdentity="+System.identityHashCode(level)+" initialized="+initialized+" marked="+marked+" bypass="+bypass+" entry="+entry+
         " connected="+connected+" wrongLevels="+wrong+" owner=true");
    stage741Seen.add(a[0]);
   }
   if(!seenRequests.containsAll(stage741Seen))throw new IllegalStateException("Stage741 request history rewound");
  }catch(Exception failure){
   stage741Failed=true;System.out.println("P121_STAGE741_ENDPOINT_ERROR "+failure.getClass().getName()+": "+failure.getMessage());
  }
 }
'''
pone(" private void sampleLevelCadence(Level level){",java+"\n private void sampleLevelCadence(Level level){")
probe.write_text(p)
print("P121_STAGE741_EXACT_DERIVE only bounded phase observation and trace flags; original strict Stage735 driver/analyzer otherwise retained")
