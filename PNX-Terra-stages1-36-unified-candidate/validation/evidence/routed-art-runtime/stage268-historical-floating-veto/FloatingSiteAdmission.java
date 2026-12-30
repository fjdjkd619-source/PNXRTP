package org.powernukkitx.terra.delegate;
import java.util.Set;
/** Root-local deliberate unsuitable-site refusal for the three exact historical floating island IDs.
 * Calls are thread-confined to one anchor placement. Refusal is sticky, never a successful partial root. */
final class FloatingSiteAdmission {
 private static final Set<String> HISTORICAL_ROOTS=Set.of("fantasy_floating_island","fantasy_floating_island_small","fantasy_floating_island_giant");
 private final boolean active;
 private boolean refused;
 FloatingSiteAdmission(boolean immutableBound,String root){active=immutableBound&&HISTORICAL_ROOTS.contains(root);}
 boolean active(){return active;}
 boolean refused(){return refused;}
 boolean allowsWrite(boolean alreadyOwnStaged,String previousBase,String previousLayer1){
   if(!active)return true;
   if(refused)return false;
   if(alreadyOwnStaged)return true;
   if(!"minecraft:air".equals(previousBase)||!"minecraft:air".equals(previousLayer1)){refused=true;return false;}
   return true;
 }
}
