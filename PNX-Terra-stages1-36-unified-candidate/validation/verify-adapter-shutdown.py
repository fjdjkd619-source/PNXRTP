#!/usr/bin/env python3
"""Check that the actual shipped entrypoint measures final count after close, with javap inspecting its bytecode."""
from pathlib import Path
import argparse, re, subprocess, zipfile
def verify(adapter):
    name='org.powernukkitx.terra.TerraPlugin'
    with zipfile.ZipFile(adapter) as z:
        entry=name.replace('.','/')+'.class'
        if z.namelist().count(entry)!=1:raise ValueError('missing or duplicate TerraPlugin')
        # The literal prefix belongs to the invokedynamic string-concat recipe.
        if b'Structure placement total count=' not in z.read(entry):raise ValueError('actual entrypoint lacks shutdown total marker')
    text=subprocess.run(['javap','-c','-p','-classpath',str(adapter),name],capture_output=True,check=True,text=True).stdout
    verbose=subprocess.run(['javap','-v','-p','-classpath',str(adapter),name],capture_output=True,check=True,text=True).stdout
    if not re.search(r'REF_invokeStatic org/powernukkitx/terra/crosschunk/runtime/TerraCrossChunkRuntime.closeAll:\(\)V',verbose):
        raise ValueError('Closeable bootstrap is not bound to journal runtime closeAll')
    methods=re.split(r'(?m)^  (?=(?:public|private|protected) )',text)
    scope=next((m for m in methods if m.startswith('public void onDisable();')),None)
    if scope is None:raise ValueError('missing public onDisable')
    # TWR compiled form performs Closeable.close after seasonal reset, before the counter.
    stop=scope.find('SeasonalClimateController.resetOnlinePlayers:');close=scope.find('java/io/Closeable.close:');cnt=scope.find('PNXServerWorld.committedPlacementCount:');msg=scope.find('PluginLogger.info:',cnt)
    if not 0<=stop<close<cnt<msg:raise ValueError('missing ordered season/close/placement-counter/log calls in actual onDisable')
    print('PASS actual TerraPlugin.onDisable installs season cleanup, journal close and post-close placement total')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('adapter',type=Path);a=p.parse_args()
    try:verify(a.adapter)
    except (ValueError,subprocess.CalledProcessError,zipfile.BadZipFile) as e:p.exit(1,f'Invalid shutdown entrypoint: {e}\n')
