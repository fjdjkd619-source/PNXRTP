"""Stage731b correction only: original Stage731's wrong multi-line fixture splice."""
from pathlib import Path
import subprocess
source=Path('recovery-r16/candidates/stage731-checked-placement-id/fixture.py')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='9070e087be4752cc6fb10c3e97c9f12e86354a61'
s=source.read_text()
old="start=b.index('            var cfg=getServer().getSettings();');end=b.index('\\n',b.index('            out(\"ARMED\",',start))+1\na=once(a,'            out(\"ARMED\",\"phase=\"+phase+\" cpus=\"+Runtime.getRuntime().availableProcessors()+\" heap=\"+Runtime.getRuntime().maxMemory());\\n',b[start:end])\n"
new="# Exactly two native network lines from Stage706, never its onEnable body.\nnetwork_line=next(line for line in b.splitlines(keepends=True) if line.startswith('            var cfg=getServer().getSettings();'))\narmed_line=next(line for line in b.splitlines(keepends=True) if line.startswith('            out(\"ARMED\",'))\noriginal_loopback='            req(Files.readAllLines(root.resolve(\"server.properties\")).contains(\"server-ip=127.0.0.1\"),\"loopback server only\");\\n'\na=once(a,original_loopback,original_loopback+network_line)\na=once(a,'            out(\"ARMED\",\"phase=\"+phase+\" cpus=\"+Runtime.getRuntime().availableProcessors()+\" heap=\"+Runtime.getRuntime().maxMemory());\\n',armed_line)\n# Preserve original Stage685 one normal fixed12 target set and one bind task.\nassert 'pnxterra.stage706.seed' not in a and '7664610908521684819L' not in a\nassert a.count('pnxterra.stage685.seed')==1\nassert a.count('for(int x=4;x<4+COLUMNS;x++)for(int z=11;z<11+WIDTH;z++)targets.add(new Target(x,z));')==1\nassert a.count('getServer().getScheduler().scheduleRepeatingTask(this,this::bind,10);')==1\nassert a.count('req(Runtime.getRuntime().availableProcessors()==3,\"3 CPU profile\");')==1\nassert a.count('actual native local-only network')==1\n"
assert s.count(old)==1
s=s.replace(old,new,1)
exec(compile(s,str(source),'exec'),{'__name__':'stage731b_fixture'})
print('P121_STAGE731B_ONLY_TWO_NETWORK_LINES original Stage685 seed and one bind scheduler')
