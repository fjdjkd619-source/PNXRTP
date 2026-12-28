from pathlib import Path
source = Path(__file__).with_name("run_radius_v2.py").read_text()
source = source.replace("srv152history2", "srv152history3").replace("history-v2", "history-v3")
exec(compile(source, __file__, "exec"))
