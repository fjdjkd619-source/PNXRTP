#!/usr/bin/env python3
import os,sys
jdk='/workspace/scratch/b80cb01a06ab/jdk25/bin/java'
args=sys.argv[1:]
if "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":args=["-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true"]+args
if "-jar" in args and args[args.index("-jar")+1]=="engine/powernukkitx.jar":
 from pathlib import Path
 out=Path(__file__).resolve().parent
 name="cold" if (out/"fresh.jfr").exists() else "fresh"
 args=["-XX:StartFlightRecording=filename="+str(out/(name+".jfr"))+",settings=profile,dumponexit=false,duration="+("180s" if name=="fresh" else "45s")+",maxsize=100m"]+args
os.execv(jdk,[jdk]+args)
