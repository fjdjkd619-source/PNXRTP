package com.dfsek.terra.api.block.state.properties; import java.util.Collection; public interface Property<T>{String getID();Class<T> getType();Collection<T> values();}
