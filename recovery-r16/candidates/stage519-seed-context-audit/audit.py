from pathlib import Path
import zipfile,hashlib,subprocess
root=Path("ready")
name="com/dfsek/terra/addons/noise/paralithic/noise/SeedContext"
needle=name.encode()
jars=[root/"powernukkitx.jar",root/"plugins/PNX-Terra-1.0.0.jar"]+sorted((root/"plugins/PNX-Terra/addons").glob("*.jar"))
count=0;contexts=[]
for jar in jars:
 with zipfile.ZipFile(jar) as z:
  for n in z.namelist():
   if not n.endswith(".class"):continue
   b=z.read(n)
   if needle not in b:continue
   count+=1
   sha=hashlib.sha256(b).hexdigest()
   print("SEED_CONTEXT_REFERENCE",jar.name,n,sha,flush=True)
   if n==name+".class":contexts.append((jar,sha))
   # Print consumers' precise bytecode, including methods through which context
   # escapes to external interfaces. No class is changed or initialized.
   if n.startswith("com/dfsek/terra/addons/noise/") or n.startswith("com/dfsek/paralithic/"):
    dis=subprocess.run(["javap","-p","-c","-s","-classpath",str(jar),n[:-6].replace("/",".")],capture_output=True,text=True,check=True)
    print(dis.stdout,flush=True)
assert contexts,"SeedContext missing"
print("SEED_CONTEXT_AUDIT_PASS references=",count,"definitions=",len(contexts),"unique_definition_hashes=",len(set(h for _,h in contexts)),flush=True)
