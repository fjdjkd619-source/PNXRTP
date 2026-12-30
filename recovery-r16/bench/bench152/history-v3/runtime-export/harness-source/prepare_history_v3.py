from pathlib import Path
import os
os.environ["BENCH_VARIANT"] = "history-v3"
source = Path(__file__).with_name("prepare152.py").read_text()
source = source.replace('"history-fixed"', '"history-v3"').replace('"srv152history"', '"srv152history3"')
exec(compile(source, __file__, "exec"))
