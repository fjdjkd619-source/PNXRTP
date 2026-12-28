package org.powernukkitx.level.format;
public enum ChunkState { NEW, STARTED, GENERATED, POPULATED, FINISHED; public boolean canSend(){return this==FINISHED;} }
