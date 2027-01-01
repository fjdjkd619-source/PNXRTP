"""Only local fixture wiring; pinned Stage706 runner and Stage714 capture source."""
from pathlib import Path
import subprocess
p=Path('recovery-r16/candidates/stage706-native-proto-dry-pair/run.py')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='a97209a7716c073d907522a73ca43414b799df2d'
s=p.read_text()
def once(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b,1)
once('CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"',"CORE=os.environ['PNX_STAGE717_CORE_SHA'];assert re.fullmatch('[0-9a-f]{64}',CORE) and CORE!='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'")
once("'-Dpnxterra.stage706.protoDry='+flag,'-Dpnxterra.stage706.protoDry.trace=true',","'-Dpnxterra.stage706.protoDry='+flag,'-Dpnxterra.stage706.protoDry.trace=true','-Dpnx.stage717.stableBlockEntityOrder='+os.environ['PNX_STAGE717_SORT'],")
Path('stage717-output/run.py').write_text(s)
q=Path('stage714-src/Stage706ProtoBench.java');t=q.read_text()
old='        req(phase.equals("fresh")||phase.equals("cold"),"BE evidence phase");'
new=old+'''
        boolean actual=Class.forName("org.powernukkitx.level.format.leveldb.StableBlockEntityOrder717").getField("ENABLED").getBoolean(null);
        req(actual==Boolean.getBoolean("pnx.stage717.stableBlockEntityOrder"),"actual stable BE sort mode");
        System.out.println("P121_STAGE717_SORT_MODE enabled="+actual);
'''
assert t.count(old)==1;q.write_text(t.replace(old,new,1))
print('P121_STAGE717_FIXTURE exact Stage706 runner and Stage714 capture plus local core pin and reflected sort flag')
