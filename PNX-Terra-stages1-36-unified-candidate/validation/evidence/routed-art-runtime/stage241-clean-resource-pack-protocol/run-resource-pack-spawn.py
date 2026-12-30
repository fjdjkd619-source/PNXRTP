#!/usr/bin/env python3
"""Fresh localhost PNX 1.26.60 transport diagnostic, never a production server.
Uses the actual shipped NetherNet HTTP client/ICE and pins local server identity.
No real authentication claims; self-signed local fixture tests three generated fixture pack downloads and PLAYER_SPAWN.
"""
import argparse,pathlib,socket,subprocess,time,uuid,struct,zlib,zipfile,json,random,hashlib
HERE=pathlib.Path(__file__).resolve().parent
CONFIG=HERE.parents[1]/'verification/core-textures/chunk-probe/normal-world-config.json'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,jdk,out=(getattr(a,n).resolve() for n in ('core','jdk','output'))
    assert not out.exists() and core.is_file()
    out.mkdir();(out/'worlds/world').mkdir(parents=True)
    (out/'worlds/world/config.json').write_bytes(CONFIG.read_bytes())
    # Generated test-only Bedrock texture archives, never proprietary Pastel or user files.
    packs=out/'resource_packs';packs.mkdir()
    def png(n,seed):
        rnd=random.Random(seed)
        raw=b''.join(b"\x00"+rnd.randbytes(n*3) for _ in range(n))
        def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
        return b"\x89PNG\r\n\x1a\n"+chunk(b'IHDR',struct.pack('>2I5B',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
    for i,block in enumerate(('stone','dirt','sand')):
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'pnxrtp-test-resource-pack-'+str(i)))
        module=str(uuid.uuid5(uuid.NAMESPACE_URL,'pnxrtp-test-resource-module-'+str(i)))
        p=packs/f'fixture-{i}.mcpack'
        manifest={'format_version':2,'header':{'name':f'PNXRTP test pack {i}','description':'Synthetic packet transfer fixture; not user art','uuid':uid,'version':[1,0,0],'min_engine_version':[1,20,0]},'modules':[{'type':'resources','uuid':module,'version':[1,0,0]}]}
        with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json',json.dumps(manifest));z.writestr(f'textures/blocks/{block}.png',png(1024 if i==0 else 16,20261230+i))
        print('FIXTURE_PACK',p.name,p.stat().st_size,hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),flush=True)
    # New isolated loopback only; offline allows local fixture identity, not a live user or auth bypass.
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
        tcp.bind(('127.0.0.1',0));port=tcp.getsockname()[1]
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
        udp.bind(('127.0.0.1',0));media=udp.getsockname()[1]
    (out/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: false\n  xboxAuth: false\n  maxPlayers: 2\ngameplay-settings:\n  forceResources: true\nnetwork-settings:\n  enableQuery: false\n  nethernet:\n    signalingMode: builtin\n    signalingPort: {port}\n    udpPort: {media}\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
    (out/'.pnxterra-local-protocol-fixture').write_text('pnxterra-local-protocol-fixture-v1\n'+str(out)+'\n')
    cl=out/'probe-classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'-proc:none','-cp',str(core),'-d',str(cl),str(HERE/'NativeResourcePackSpawnProbe.java')],check=True)
    with (out/'server.log').open('wb') as l:
        proc=subprocess.Popen([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=3','-Xms256m','-Xmx2304m','-jar',str(core),'--disable-ansi'],cwd=out,stdin=subprocess.PIPE,stdout=l,stderr=subprocess.STDOUT)
        try:
            until=time.monotonic()+80
            while time.monotonic()<until:
                if proc.poll() is not None:raise RuntimeError('server died '+str(proc.returncode))
                if 'Done (' in (out/'server.log').read_text(errors='replace'):break
                time.sleep(.5)
            else:raise RuntimeError('server startup timeout')
            with (out/'client.log').open('wb') as f:
                cp=subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx512m','-cp',f'{cl}:{core}','NativeResourcePackSpawnProbe',str(out),str(port)],cwd=out,stdout=f,stderr=subprocess.STDOUT,timeout=190)
            (out/'client.exit').write_text(str(cp.returncode));print('client_exit',cp.returncode)
        finally:
            if proc.poll() is None:
                proc.stdin.write(b'stop\n');proc.stdin.flush()
                try:proc.wait(timeout=45)
                except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=15)
            (out/'server.exit').write_text(str(proc.returncode));print('server_exit',proc.returncode)
    if cp.returncode!=0:raise SystemExit(cp.returncode)
if __name__=='__main__':main()
