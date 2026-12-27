#!/usr/bin/env python3
"""Private LOCAL offline PNX server backup and non-overwriting restore (Linux, Python 3.10+).
Never starts/stops a server, deletes a world, transfers a backup, or edits a source file."""
import argparse,contextlib,fcntl,hashlib,json,os,shutil,stat,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
CHUNK=1024**2;MAX_ENTRIES=200000;MAX_INDEX=32*CHUNK;MAX_DATA=32*1024**3;FORMAT='pnxrtp-private-stopped-snapshot-v1'
LOCK='server.lock';INCOMPLETE='.pnxrtp-restore-incomplete';READY='.pnxrtp-restore-verified'
def fail(msg):raise ValueError(msg)
def safe(name):
    if not isinstance(name,str) or not name or len(name.encode())>4096 or '\\' in name or ':' in name or any(ord(x)<32 for x in name) or '/'.join(PurePosixPath(name).parts)!=name or PurePosixPath(name).is_absolute() or any(x in ('.','..','') for x in name.split('/')):fail('invalid relative member path')
    if name.split('/')[0] in (LOCK,INCOMPLETE,READY):fail('reserved snapshot control file')
    return name
def regular(f):return stat.S_ISREG(f.st_mode)
def open_regular(path):
    # O_NONBLOCK matters even for the short window between inventory and open: a FIFO
    # would have blocked before fstat. Only regular files can reach any read operation.
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        if not regular(os.fstat(fd)):fail('regular file required: '+Path(path).name)
    except BaseException:os.close(fd);raise
    return fd
@contextlib.contextmanager
def source_file(root,n,before):
    # Descend relative to already-open directories. Recheck each parent identity
    # against the captured directory inventory; never follow intervening symlinks.
    fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        rel=[]
        for part in n.split('/')[:-1]:
            rel.append(part);child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd);fd=child
            if signature(os.fstat(fd))!=before['/'.join(rel)][1]:fail('source directory changed during capture')
        item=os.open(n.split('/')[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        with os.fdopen(item,'rb') as f:
            if not regular(os.fstat(item)) or signature(os.fstat(item))!=before[n][1]:fail('source changed before read: '+n)
            yield f
    finally:os.close(fd)

def signature(st):return st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns
def checkspace(where,size,reserve):
    if not 0<=reserve<=1024**4 or shutil.disk_usage(where).free<size+reserve:fail('insufficient local free space for this snapshot plus requested reserve')
def directorysync(d):
    fd=os.open(d,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
@contextlib.contextmanager
def stopped(root):
    # Matches the pinned Core FileChannel.tryLock (exclusive POSIX record lock). Do not
    # open/close a second descriptor on server.lock: POSIX would drop this process's lock.
    fd=open_regular(root/LOCK)
    try:
        if not regular(os.fstat(fd)):fail('server.lock must be a regular file')
        fcntl.lockf(fd,fcntl.LOCK_SH|fcntl.LOCK_NB)
        yield
        if signature(os.stat(root/LOCK,follow_symlinks=False))[:2]!=signature(os.fstat(fd))[:2]:fail('server.lock inode changed')
    finally:os.close(fd)
def inventory(root):
    data={};queue=[root];folded=set()
    while queue:
        parent=queue.pop()
        for f in parent.iterdir():
            n=f.relative_to(root).as_posix()
            if n==LOCK:continue
            if n==READY:continue # receipt of prior restore, not source content
            if n==INCOMPLETE:fail('source is an incomplete restore')
            safe(n)
            st=f.lstat()
            # A local test console pipe is IPC rather than data; any other nonregular entry refuses backup.
            if n=='console.in' and stat.S_ISFIFO(st.st_mode):continue
            if n.casefold() in folded or len(data)>=MAX_ENTRIES:fail('colliding names or too many entries')
            folded.add(n.casefold());typ='d' if stat.S_ISDIR(st.st_mode) else 'f' if regular(st) else None
            if not typ:fail('unsupported entry; make a trusted offline ordinary-file copy: '+n)
            data[n]=(typ,signature(st))
            if typ=='d':queue.append(f)
    if data.get('worlds',(None,))[0]!='d':fail('not a server data root: worlds/ missing')
    return data
def copyhash(a,b=None,expected=None):
    h=hashlib.sha256();n=0
    while block:=a.read(CHUNK):
        n+=len(block)
        if expected is not None and n>expected:fail('member grew beyond declared length')
        h.update(block)
        if b is not None:b.write(block)
    if expected is not None and n!=expected:fail('declared length changed')
    return n,h.hexdigest()
def compare_index(z):
    members=z.infolist()
    if not 1<=len(members)<=MAX_ENTRIES+1 or len({i.filename for i in members})!=len(members):fail('missing, duplicate or excessive ZIP members')
    meta=z.getinfo('snapshot.json')
    if meta.file_size>MAX_INDEX:fail('oversize manifest')
    m=json.loads(z.read(meta))
    if m.get('format')!=FORMAT or not isinstance(m.get('entries'),list) or not 1<=len(m['entries'])<=MAX_ENTRIES:fail('invalid manifest')
    rows={};fold=set();files=set()
    for rec in m['entries']:
        if not isinstance(rec,list) or len(rec)!=5:fail('invalid manifest row')
        n,t,size,digest,exe=rec;safe(n)
        if n.casefold() in fold or t not in ('f','d') or type(size) is not int or size<0 or type(exe) is not bool:fail('invalid or duplicate row')
        fold.add(n.casefold());rows[n]=rec
        if t=='d':
            if size or digest is not None or exe:fail('invalid directory row')
        else:
            if not isinstance(digest,str) or len(digest)!=64 or any(c not in 'abcdef0123456789' for c in digest):fail('invalid digest')
            i=z.getinfo('data/'+n)
            if i.file_size!=size or i.flag_bits&1 or i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):fail('wrong member metadata')
            files.add(i.filename)
    if sum(rec[2] for rec in rows.values())>MAX_DATA:fail('snapshot exceeds 32 GiB data budget for this host profile')
    if 'worlds' not in rows or rows['worlds'][1]!='d' or files|{'snapshot.json'}!={i.filename for i in members}:fail('manifest/ZIP members differ')
    for n in rows:
        parent=n.rpartition('/')[0]
        if parent and (parent not in rows or rows[parent][1]!='d'):fail('file ancestor absent or not a directory')
    return m,rows
def verify(archive):
    if isinstance(archive,(str,os.PathLike)):
        with os.fdopen(open_regular(archive),'rb') as stream:return verify(stream)
    with zipfile.ZipFile(archive) as z:
        m,rows=compare_index(z)
        for n,t,size,digest,_ in rows.values():
            if t=='f':
                with z.open('data/'+n) as f:
                    if copyhash(f,expected=size)[1]!=digest:fail('content digest mismatch: '+n)
        return len(rows),sum(x[2] for x in rows.values())
def backup(src,dst,reserve):
    src=Path(src).resolve(strict=True);dst=Path(dst).absolute();parent=dst.parent.resolve(strict=True);dst=parent/dst.name
    if dst.is_relative_to(src) or dst.exists() or dst.is_symlink():fail('backup must be new and outside source')
    tmp=None
    try:
        with stopped(src):
            before=inventory(src);total=sum(sig[3] for t,sig in before.values() if t=='f')
            if total>MAX_DATA:fail('source exceeds 32 GiB data budget for this host profile')
            checkspace(parent,total+sum(2*len(n.encode())+250 for n in before)+MAX_INDEX,reserve)
            fd,name=tempfile.mkstemp(prefix='.pnxrtp-staging-',dir=parent);tmp=Path(name);os.close(fd);rows=[]
            with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
                for n,(t,sig) in sorted(before.items()):
                    if t=='d':rows.append([n,'d',0,None,False]);continue
                    f=src/n
                    with source_file(src,n,before) as a,z.open('data/'+n,'w',force_zip64=True) as b:
                        if signature(os.fstat(a.fileno()))!=sig:fail('source changed before read: '+n)
                        length,h=copyhash(a,b,sig[3])
                        if signature(os.fstat(a.fileno()))!=sig:fail('source changed during read: '+n)
                    rows.append([n,'f',length,h,bool(sig[2]&0o100)])
                meta=json.dumps({'format':FORMAT,'entries':rows},ensure_ascii=False,separators=(',',':')).encode()
                if len(meta)>MAX_INDEX:fail('manifest quota')
                z.writestr('snapshot.json',meta)
            if inventory(src)!=before:fail('source tree changed during capture')
        result=verify(tmp)
        with tmp.open('rb') as f:os.fsync(f.fileno())
        os.link(tmp,dst);directorysync(parent);return result
    finally:
        if tmp is not None:tmp.unlink(missing_ok=True)
def restore(archive,dest,reserve):
    a=Path(archive).absolute();d=Path(dest).absolute();parent=d.parent.resolve(strict=True);d=parent/d.name
    if d.exists() or d.is_symlink():fail('restore will never overwrite a directory or file')
    if any((v/LOCK).exists() or (v/INCOMPLETE).exists() or ((v/'worlds').is_dir() and (v/'plugins').is_dir()) for v in (parent,*parent.parents)):fail('restore destination must not be inside an existing server root')
    # Bind both verification and restore to one open file (not two path lookups).
    fd=open_regular(a)
    with os.fdopen(fd,'rb') as f:
        ident=signature(os.fstat(fd));result=verify(f);f.seek(0);checkspace(parent,result[1]+result[0]*8192,reserve)
        with zipfile.ZipFile(f) as z:
            m,rows=compare_index(z);d.mkdir(mode=0o700);(d/INCOMPLETE).write_text('Do not start this directory until fully verified.\n')
            for n,t,size,digest,exe in sorted(rows.values(),key=lambda x:(x[0].count('/'),x[0])):
                target=d/n
                if t=='d':target.mkdir(mode=0o700);continue
                with os.fdopen(os.open(target,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o700 if exe else 0o600),'wb') as b,z.open('data/'+n) as src:
                    if copyhash(src,b,size)[1]!=digest:fail('restore content mismatch: '+n)
                    b.flush();os.fsync(b.fileno())
            if signature(os.fstat(fd))!=ident:fail('archive changed during restore')
            # Validate the actual restored filesystem. Hashing the ZIP stream alone is not readback.
            for n,t,size,digest,_ in rows.values():
                if t=='f':
                    with (d/n).open('rb') as check:
                        if copyhash(check,expected=size)[1]!=digest:fail('restored file differs: '+n)
            for n,rec in sorted(rows.items(),key=lambda i:-i[0].count('/')):
                if rec[1]=='d':directorysync(d/n)
            with (d/READY).open('x') as q:q.write(f'{FORMAT} entries={result[0]} bytes={result[1]}\n');q.flush();os.fsync(q.fileno())
            (d/INCOMPLETE).unlink();directorysync(d);directorysync(parent);return result
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    b=sub.add_parser('backup');b.add_argument('stopped_server');b.add_argument('new_zip')
    r=sub.add_parser('restore');r.add_argument('archive');r.add_argument('new_directory')
    for p in (b,r):p.add_argument('--reserve-mib',type=int,default=1024)
    v=sub.add_parser('verify');v.add_argument('archive')
    a=parser.parse_args()
    if a.cmd=='backup':result=backup(a.stopped_server,a.new_zip,a.reserve_mib*CHUNK)
    elif a.cmd=='restore':result=restore(a.archive,a.new_directory,a.reserve_mib*CHUNK)
    else:result=verify(a.archive)
    print(f'{a.cmd}: verified entries={result[0]} file_bytes={result[1]}')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as e:sys.exit('REFUSED: '+str(e))
