#!/usr/bin/env python3
"""Fresh local trial/vault prototype. No permission to modify a real world."""
import hashlib,json,pathlib,subprocess,shutil,sys,time
HERE=pathlib.Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    assert len(sys.argv) in (6,7,8)
    options=set(sys.argv[6:]);assert options.issubset({"--full","--roll"})
    full="--full" in options;roll="--roll" in options
    core,adapter,jdk,source,out=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:6])
    assert not out.exists() and not out.is_relative_to(source) and not source.is_relative_to(out)
    assert sha(core)=='fb31257c6754ce837e4f287517490376318cb6bf50102f403b35ce3eca568c6c'
    assert sha(adapter)=='4fd2e6a87526ef53fdfaebb9cef759bd72f7f599a944cc65c52beba39dedb51f'
    assert (source/'worlds/world/config.json').is_file()
    out.mkdir();cl=out/'classes';cl.mkdir()
    (out/'plugins/PNX-Terra/packs').mkdir(parents=True)
    (out/'worlds/world').mkdir(parents=True)
    shutil.copy2(source/'pnx.yml',out/'pnx.yml');shutil.copy2(source/'server.properties',out/'server.properties')
    shutil.copy2(source/'plugins/PNX-Terra/config.yml',out/'plugins/PNX-Terra/config.yml')
    shutil.copytree(source/'plugins/PNX-Terra/packs/OVERWORLD',out/'plugins/PNX-Terra/packs/OVERWORLD')
    shutil.copy2(adapter,out/'plugins/PNX-Terra-1.0.0.jar')
    s=json.loads((source/'worlds/world/config.json').read_text());s['generators']['0']['name']='flat';s['generators']['0']['preset']={}
    (out/'worlds/world/config.json').write_text(json.dumps(s,indent=2))
    (out/'.pnxterra-trial-fixture').write_text('trial-fixture-v1\n'+str(out)+'\n')
    trial=out/'plugins/PNX-Terra/packs/OVERWORLD/structures/fantasy/pnxterra_stormglass_trial_fixture.tesf'
    # Native typed actors: real Breeze trial and real key-locked vault.
    if not full:trial.write_text('''block(0,0,0,"minecraft:trial_spawner{spawn_data:{TypeId:'minecraft:breeze',Weight:1},required_player_range:10,normal_config:{spawn_range:4,ticks_between_spawn:60,target_cooldown_length:36000,total_mobs:6f,total_mobs_added_per_player:2f,simultaneous_mobs:2f,simultaneous_mobs_added_per_player:1f}}",true);
block(4,0,0,"minecraft:vault[facing=north]{config:{loot_table:'loot_tables/chests/trial_chambers/reward.json',activation_range:4f,deactivation_range:4.5f,key_item:{Name:'minecraft:trial_key',Count:1b,Damage:0s}}}",true);
''')
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','--release','21','-proc:none','-cp',f'{core}:{adapter}','-d',str(cl),str(VALID/'ExactGeometryProbe.java'),str(HERE/'NativeTrialVaultFixture.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeTrialVaultFixture\nversion: "1.0.0"\nmain: org.powernukkitx.terra.NativeTrialVaultFixture\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
    subprocess.run([str(jdk/'bin/jar'),'cf',str(out/'plugins/NativeTrialVaultFixture.jar'),'-C',str(cl),'.'],check=True)
    for mode in ('write','restart'):
        log=out/(mode+'.log')
        with log.open('xb') as f:
            p=subprocess.Popen([str(jdk/'bin/java'),'-ea','-XX:ActiveProcessorCount=2','-Xms256m','-Xmx2560m','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-Dpnxterra.trial.write='+str(mode=='write').lower(),'-Dpnxterra.trial.full='+str(full).lower(),'-Dpnxterra.trial.roll='+str(roll).lower(),'-jar',str(core),'--disable-ansi'],cwd=out,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
            try:
                st=time.monotonic()
                while time.monotonic()-st<150:
                    raw=log.read_text(errors='replace')
                    if 'TRIAL_VAULT_FIXTURE_FAILURE' in raw:raise RuntimeError('trial/vault semantic failure '+str(log))
                    if 'NATIVE_TRIAL_VAULT_'+mode.upper()+'_PASS' in raw:break
                    if p.poll() is not None:raise RuntimeError('unexpected process exit')
                    time.sleep(.5)
                else:raise RuntimeError('trial/vault timeout')
                p.stdin.write(b'stop\n');p.stdin.flush();assert p.wait(timeout=45)==0
                print(next(l for l in raw.splitlines() if 'NATIVE_TRIAL_VAULT_'+mode.upper()+'_PASS' in l),flush=True)
            finally:
                if p.poll() is None:p.terminate();p.wait(timeout=30)
if __name__=='__main__':main()
