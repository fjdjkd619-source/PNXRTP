package org.powernukkitx.block;
import java.util.List;
import org.powernukkitx.block.property.type.BlockPropertyType;
public interface BlockState{
  String getIdentifier();
  List<? extends BlockPropertyType.BlockPropertyValue<?,?,?>> getBlockPropertyValues();
  <T> T getPropertyValue(BlockPropertyType<T> p);
  <T> BlockState setPropertyValue(BlockProperties b,BlockPropertyType<T> p,T v);
  BlockState setPropertyValue(BlockProperties b,BlockPropertyType.BlockPropertyValue<?,?,?> value);
}
