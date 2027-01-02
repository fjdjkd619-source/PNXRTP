#!/usr/bin/env python3
"""Stage790 exact Stage786 source and bounded optional deadline only."""
from pathlib import Path
import hashlib,json,sys,shutil
if len(sys.argv)!=2:raise SystemExit("usage: transform.py PNXRTP")
root=Path(sys.argv[1]);here=Path(__file__).resolve().parent
main=root/'src/main/java/ru/leshaxarisha/pnxrtp'
tests=root/'src/test/java/ru/leshaxarisha/pnxrtp'
def blob(b):return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
p=main/'PNXRTP.java'
before=p.read_bytes()
assert blob(before)=='c0b38664cecee3682bbc407f197f96c6e9407f86'
changes=json.loads(r'''[["    private final NightlyGuard786 stage786Nightly=STAGE786_NIGHTLY?NightlyGuard786.configured():null;","    private final NightlyGuard786 stage786Nightly=STAGE786_NIGHTLY?NightlyGuard786.configured():null;\n    private final NightlyDeadline790 stage790Deadline=STAGE786_NIGHTLY?NightlyDeadline790.configured():null;"],["        if(stage786Nightly!=null)stage786Nightly.close();","        if(stage786Nightly!=null)stage786Nightly.close();\n        if(stage790Deadline!=null)stage790Deadline.stop();"],["            case \"resume\" -> {\n                if (!generating) startGenerator(sender);\n                else { paused = autoPaused = false; failures.reset(); sender.sendMessage(\"§aГенерация продолжена.\"); }\n            }","            case \"resume\" -> {\n                if(stage790Deadline!=null&&stage790Deadline.configuredBudget()){\n                    if(!generating){sender.sendMessage(\"§cНочная новая попытка: /rtpgen start, не resume.\");return;}\n                    String deadline=stage790Deadline.reasonNow();\n                    if(deadline!=null){sender.sendMessage(\"§c\"+deadline+\"; /rtpgen stop, затем явный start для новой попытки.\");return;}\n                }\n                if (!generating) startGenerator(sender);\n                else { paused = autoPaused = false; failures.reset(); sender.sendMessage(\"§aГенерация продолжена.\"); }\n            }"],["        if (generating) {\n            paused = autoPaused = false; failures.reset();","        if(stage790Deadline!=null&&stage790Deadline.invalid()){\n            sender.sendMessage(\"§cnightly-deadline-invalid: maxSeconds должен быть 1..86400.\");return;\n        }\n        if (generating) {\n            if(stage790Deadline!=null&&stage790Deadline.configuredBudget()){\n                String deadline=stage790Deadline.reasonNow();\n                if(deadline!=null){sender.sendMessage(\"§c\"+deadline+\"; /rtpgen stop, затем явный start для новой попытки.\");return;}\n            }\n            paused = autoPaused = false; failures.reset();"],["        if(stage786Nightly!=null)stage786Nightly.reset();\n        generating = true;","        if(stage790Deadline!=null&&stage790Deadline.configuredBudget()&&(!pending.isEmpty()||nativeOutstanding.get()!=0)){\n            sender.sendMessage(\"§cДождись завершения предыдущих запросов до новой ночной попытки.\");return;\n        }\n        if(stage786Nightly!=null)stage786Nightly.reset();\n        // A new manual SPAWN start only; existing start/resume paths do not rearm.\n        if(stage790Deadline!=null)stage790Deadline.arm(System.nanoTime());\n        generating = true;"],["    private void stopGenerator(boolean automatic) {\n        if(stage786Nightly!=null)stage786Nightly.reset();","    private void stopGenerator(boolean automatic) {\n        if(stage790Deadline!=null)stage790Deadline.stop();\n        if(stage786Nightly!=null)stage786Nightly.reset();"],["        try{return stage786Nightly.reason(spawn,getServer().getOnlinePlayers().isEmpty(),System.nanoTime());}\n        catch(RuntimeException ex){return \"nightly-state-error\";}","        try{\n            String reason=stage786Nightly.reason(spawn,getServer().getOnlinePlayers().isEmpty(),System.nanoTime());\n            // Recheck the monotonic deadline at the final shared producer/owner admission.\n            String cutoff=stage790Deadline.configuredBudget()?stage790Deadline.reasonNow():null;\n            return cutoff!=null?cutoff:reason;\n        }catch(RuntimeException ex){return \"nightly-state-error\";}"],["            if(stage786Nightly!=null){\n                // No scanner thread on the ordinary path.","            if(stage786Nightly!=null){\n                // Deadline is a latched refusal, not an automatic stop or rearm.\n                // collectFinished has already run, so accepted native work drains normally.\n                String cutoff=stage790Deadline.configuredBudget()?stage790Deadline.reasonNow():null;\n                if(cutoff!=null){tickets.clear();waitReason=cutoff;return;}\n                // No scanner thread on the ordinary path."],["        if(stage786Nightly!=null)sender.sendMessage(\"§eНочной диск: \"+stage786Nightly.status(System.nanoTime())+\"; \"+stage786Reason(mode==Mode.SPAWN));","        if(stage786Nightly!=null)sender.sendMessage(\"§eНочной диск: \"+stage786Nightly.status(System.nanoTime())+\"; \"+stage786Reason(mode==Mode.SPAWN));\n        if(stage790Deadline!=null)sender.sendMessage(\"§eНочной срок: \"+stage790Deadline.statusNow());"]]''')
s=before.decode()
for a,b in changes:
    assert s.count(a)==1,a
    s=s.replace(a,b)
assert blob(s.encode())=='385e2a0b5175976c8332a2ba6f19b6efd230a238'
inverse=s
for a,b in reversed(changes):
    assert inverse.count(b)==1,a
    inverse=inverse.replace(b,a)
assert inverse.encode()==before
p.write_bytes(s.encode())
p=tests/'PrefetchContracts.java'
before=p.read_bytes()
assert blob(before)=='c0a93576ea554276fcb162e716f3c95a67d149cd'
s=before.decode();a='        Stage786Contracts.verify();';b=a+'\n        Stage790Contracts.verify();'
assert s.count(a)==1
s=s.replace(a,b)
assert blob(s.encode())=='a913c25b095b4a6a23ffff8e57cc7e81d28901c6' and s.replace(b,a).encode()==before
p.write_bytes(s.encode())
for src,dest in [(here/'NightlyDeadline790.java',main/'NightlyDeadline790.java'),(here/'Stage790Contracts.java',tests/'Stage790Contracts.java')]:
    assert not dest.exists()
    shutil.copyfile(src,dest)
print("P121_STAGE790_EXACT_SOURCE Stage786 main/test inverse=true nativeCadenceUnchanged=true")
