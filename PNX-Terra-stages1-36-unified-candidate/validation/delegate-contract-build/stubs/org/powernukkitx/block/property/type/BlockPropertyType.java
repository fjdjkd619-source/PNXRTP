package org.powernukkitx.block.property.type;
import java.util.List;
public interface BlockPropertyType<T>{
  String getName(); T getDefaultValue(); List<T> getValidValues(); Type getType();
  BlockPropertyValue<T,? extends BlockPropertyType<T>,?> tryCreateValue(Object value);
  enum Type { BOOLEAN, INT, ENUM }
  abstract class BlockPropertyValue<T,P extends BlockPropertyType<T>,S>{
    private final P propertyType; private final T value;
    protected BlockPropertyValue(P propertyType,T value){this.propertyType=propertyType;this.value=value;}
    public P getPropertyType(){return propertyType;} public T getValue(){return value;}
    public abstract S getSerializedValue();
  }
}
