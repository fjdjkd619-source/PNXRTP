from pathlib import Path
source = Path(__file__).with_name("extend_probe_journal.py").read_text().replace("history-v2", "history-v3")
exec(compile(source, __file__, "exec"))
