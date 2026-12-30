package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.MappedByteBuffer;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.Arrays;

/** Actual WAL write followed by injected force failure and unchecked rollback failure.
 * Verify primary failure, fail-closed readers and complete-frame recovery. */
public final class WalAppendRollbackFailureTest {
    private static final ChunkPos ANCHOR=new ChunkPos(3,-2);
    public static void main(String[] args)throws Exception {
        Path dir=Files.createTempDirectory("wal-rollback-fault");
        run(dir.resolve("runtime.wal"),false);
        run(dir.resolve("error.wal"),true);
        System.out.println("WAL_APPEND_ROLLBACK_FAILURE_PASS unchecked=2 primaryRetained=2 recovered=2");
    }
    private static void run(Path wal,boolean error)throws Exception {
        byte[] retained;
        try(PlacementJournal journal=new PlacementJournal(wal)) {
            var field=PlacementJournal.class.getDeclaredField("channel");field.setAccessible(true);
            var real=(FileChannel)field.get(journal);
            field.set(journal,new FaultChannel(real,error));
            try {
                IOException primary=null;
                try{journal.appendAnchorStarted("rollback-test",ANCHOR);}
                catch(IOException expected){primary=expected;}
                require(primary!=null&&primary.getMessage().equals("injected WAL force failure"),"original force failure lost");
                require(Arrays.stream(primary.getSuppressed()).anyMatch(t->t.getMessage().equals("injected WAL rollback failure")),"rollback failure not retained");
                boolean poisoned=false;
                try{journal.lastSequence();}catch(IllegalStateException expected){poisoned=true;}
                require(poisoned,"uncertain WAL allowed stale reads");
                retained=Files.readAllBytes(wal);
                require(retained.length>12,"expected complete written frame");
            } finally {field.set(journal,real);}
        }
        try(PlacementJournal recovered=new PlacementJournal(wal)) {
            require(recovered.lastSequence()==1&&recovered.isAnchorStarted("rollback-test",ANCHOR),"failed force frame recovery");
            require(Arrays.equals(retained,Files.readAllBytes(wal)),"recovery modified intact frame");
            require(recovered.appendAnchorStarted("rollback-test",ANCHOR)==1,"retry not idempotent");
        }
    }
    private static final class FaultChannel extends FileChannel {
        private final FileChannel delegate;private final boolean error;
        FaultChannel(FileChannel delegate,boolean error){this.delegate=delegate;this.error=error;}
        @Override public int read(ByteBuffer b)throws IOException{return delegate.read(b);}
        @Override public long read(ByteBuffer[] b,int o,int l)throws IOException{return delegate.read(b,o,l);}
        @Override public int write(ByteBuffer b)throws IOException{return delegate.write(b);}
        @Override public long write(ByteBuffer[] b,int o,int l)throws IOException{return delegate.write(b,o,l);}
        @Override public long position()throws IOException{return delegate.position();}
        @Override public FileChannel position(long p)throws IOException{delegate.position(p);return this;}
        @Override public long size()throws IOException{return delegate.size();}
        @Override public FileChannel truncate(long size){if(error)throw new AssertionError("injected WAL rollback failure");throw new IllegalStateException("injected WAL rollback failure");}
        @Override public void force(boolean metadata)throws IOException{throw new IOException("injected WAL force failure");}
        @Override public long transferTo(long p,long c,WritableByteChannel t)throws IOException{return delegate.transferTo(p,c,t);}
        @Override public long transferFrom(ReadableByteChannel s,long p,long c)throws IOException{return delegate.transferFrom(s,p,c);}
        @Override public int read(ByteBuffer b,long p)throws IOException{return delegate.read(b,p);}
        @Override public int write(ByteBuffer b,long p)throws IOException{return delegate.write(b,p);}
        @Override public MappedByteBuffer map(MapMode m,long p,long s)throws IOException{return delegate.map(m,p,s);}
        @Override public FileLock lock(long p,long s,boolean shared)throws IOException{return delegate.lock(p,s,shared);}
        @Override public FileLock tryLock(long p,long s,boolean shared)throws IOException{return delegate.tryLock(p,s,shared);}
        @Override protected void implCloseChannel()throws IOException{delegate.close();}
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
