import pathlib,zipfile,hashlib,json
P=pathlib.Path.cwd();base=P/'ci-artifact/author-expanded/PNX-Terra-1.0.0.jar';s=P/'technical-runtime';pkg='org/powernukkitx/terra/crosschunk/journal/'
classes=('JournalCheckpoint','JournalShardedIndex','PlacementJournal','JournalPlacementValueCodec')
def selected(path):
 return path.startswith(pkg) and path.endswith('.class') and any(path[len(pkg):]==n+'.class' or path[len(pkg):].startswith(n+'$') for n in classes)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base)=='6c4d6ab43643360ab7150352a100613d3749dce65980b87eb5f9dc662f85c24f'
for name,dirs in [('stage193',[P/'technical-candidate/classes']),('stage194',[P/'technical-candidate/classes',P/'stage194-placement-value/classes'])]:
 replacements={}
 for d in dirs:
  for f in (d/pkg).glob('*.class'):
   n=f.relative_to(d).as_posix()
   if selected(n):replacements[n]=f.read_bytes()
 target=s/(name+'-adapter.jar')
 with zipfile.ZipFile(base) as z,zipfile.ZipFile(target,'x') as q:
  q.comment=z.comment
  for i in z.infolist():
   if selected(i.filename):
    if i.filename in replacements:q.writestr(i,replacements.pop(i.filename))
   else:q.writestr(i,z.read(i.filename))
  for n,b in sorted(replacements.items()):q.writestr(n,b,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(base) as z,zipfile.ZipFile(target) as q:
  assert q.testzip() is None and len(q.namelist())==len(set(q.namelist()));a=set(z.namelist());b=set(q.namelist());diff=(a^b)|{n for n in a&b if z.read(n)!=q.read(n)};assert diff and all(selected(n) for n in diff)
  print(name,sha(target),'changedClasses',len(diff));(s/(name+'-delta.json')).write_text(json.dumps({'base':sha(base),'candidate':sha(target),'exactChangedClasses':sorted(diff)},indent=2))
