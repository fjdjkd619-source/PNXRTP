#!/usr/bin/env python3
"""Archive actual original and candidate raw class images plus full javap, no runtime."""
import pathlib,subprocess,sys,hashlib,zipfile,json
old,new,oldprobe,newprobe,out=map(pathlib.Path,sys.argv[1:])
h=lambda x:hashlib.sha256(x).hexdigest()
p='org/powernukkitx/network/process/handler/'
report={}
for label,jar,probe in [('old',old,oldprobe),('new',new,newprobe)]:
    folder=out/label;folder.mkdir(parents=True,exist_ok=False)
    images={}
    with zipfile.ZipFile(jar) as z:
        assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
        for n in z.namelist():
            if n.startswith((p+'LoginHandler',p+'Stage771PrearmTrace')) and n.endswith('.class'):
                images[n]=z.read(n)
    for f in sorted(probe.glob('NativeTerraOfflineSpawnProbe*.class')):
        assert f.is_file() and not f.is_symlink();images[f.name]=f.read_bytes()
    assert p+'LoginHandler.class' in images and 'NativeTerraOfflineSpawnProbe.class' in images
    for n,b in sorted(images.items()):
        assert b[:4]==b'\xca\xfe\xba\xbe' and b[6:8]==b'\x00E',n
        dest=folder/'classes'/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
        name=n[:-6].replace('/','.')
        cp=str(jar)+':'+str(probe)
        txt=subprocess.check_output(['javap','-p','-s','-c','-v','-classpath',cp,name])
        q=folder/'javap'/(n+'.txt');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(txt)
        report[label+'/'+n]={'classSHA':h(b),'size':len(b),'javapSHA':h(txt)}
    report[label+'JarSHA']=hashlib.file_digest(jar.open('rb'),'sha256').hexdigest()
(out/'capture.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('P121_STAGE773B_RAW_CAPTURE',json.dumps({'oldClassCount':sum(k.startswith('old/') for k in report),'newClassCount':sum(k.startswith('new/') for k in report),'nativeRun':False,'equivalenceProven':False},sort_keys=True))
