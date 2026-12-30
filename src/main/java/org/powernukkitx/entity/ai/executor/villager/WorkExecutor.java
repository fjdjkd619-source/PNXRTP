package org.powernukkitx.entity.ai.executor.villager;


import org.powernukkitx.block.Block;
import org.powernukkitx.block.BlockCrops;
import org.powernukkitx.entity.EntityIntelligent;
import org.powernukkitx.entity.ai.executor.NearbyFlatRandomRoamExecutor;
import org.powernukkitx.entity.ai.memory.CoreMemoryTypes;
import org.powernukkitx.entity.data.profession.Profession;
import org.powernukkitx.entity.passive.EntityVillagerV2;
import org.powernukkitx.item.Item;
import org.powernukkitx.math.Vector2;
import org.powernukkitx.math.Vector3;
import org.jetbrains.annotations.NotNull;

import java.util.Arrays;


public class WorkExecutor extends NearbyFlatRandomRoamExecutor {

    int stayTick = 0;
    int walkTick = 0;

    public WorkExecutor() {
        super(CoreMemoryTypes.SITE_BLOCK, 0.3f, 16, 60);
    }

    @Override
    public boolean execute(@NotNull EntityIntelligent entity) {
        if (entity instanceof EntityVillagerV2 villager) {
            Block site = villager.getMemoryStorage().get(CoreMemoryTypes.SITE_BLOCK);
            if (site == null) {
                removeRouteTarget(villager);
                removeLookTarget(villager);
                return false;
            }
            if (stayTick < 100) {
                if (site.distance(villager) < 1.5f) {
                    setLookTarget(villager, site);
                    stayTick++;
                    if (stayTick == 40 || stayTick == 90) {
                        Profession profession = Profession.getProfession(villager.getProfession());
                        if (profession != null) {
                            villager.getLevel().addSound(villager, profession.getWorkSound());
                        }
                    }
                }
                if (stayTick == 99) removeRouteTarget(villager);
            } else {
                walkTick++;
                switch (villager.getProfession()) {
                    case 1: {
                        if (walkTick % 10 == 0) {
                            villager.setMovementSpeed(0.3f);
                            double minDistance = Float.MAX_VALUE;
                            Block nearest = null;
                            for (Block block : Arrays.stream(villager.getLevel().getCollisionBlocks(villager.getBoundingBox().grow(9, 2, 9), false, true)).filter(block -> block instanceof BlockCrops crops && crops.isFullyGrown()).toList()) {
                                double distance = block.distance(villager);
                                if (distance < minDistance) {
                                    minDistance = distance;
                                    nearest = block;
                                }
                            }
                            if (nearest != null) {
                                if (minDistance < 1.5f) {
                                    villager.getLevel().breakBlock(nearest);
                                    villager.getInventory().addItem(nearest.getDrops(Item.AIR));
                                    villager.getLevel().setBlock(nearest, nearest.getProperties().getDefaultState().toBlock());
                                    removeLookTarget(villager);
                                } else {
                                    if (entity.getMoveTarget() == null) {
                                        Vector3 target = calculateCropTarget(entity, nearest);
                                        setLookTarget(entity, target);
                                        setRouteTarget(entity, target);
                                    }
                                }
                                break;
                            } else super.execute(villager);
                        } else break;
                    }
                    default:
                        super.execute(villager);
                }
            }
            if (walkTick >= 300) {
                setTarget(villager);
                walkTick = 0;
                stayTick = 0;
            }
        }
        return true;
    }

    /**
     * Calculates a one-block approach point for a mature crop without normalizing a zero-length
     * horizontal vector. A vertically separated crop can share the villager's X/Z coordinates.
     */
    static Vector3 calculateCropTarget(Vector3 entityPosition, Vector3 cropPosition) {
        Vector2 horizontal = new Vector2(cropPosition.x - entityPosition.x,
                cropPosition.z - entityPosition.z);
        double distance = horizontal.length();
        if (!Double.isFinite(distance) || distance <= 1.0d) {
            return new Vector3(cropPosition.x, cropPosition.y, cropPosition.z);
        }
        horizontal = horizontal.multiply((distance - 1.0d) / distance);
        return new Vector3(entityPosition.x + horizontal.x, cropPosition.y,
                entityPosition.z + horizontal.y);
    }

    public void setTarget(EntityIntelligent entity) {
        Block site = entity.getMemoryStorage().get(CoreMemoryTypes.SITE_BLOCK);
        if (site == null) {
            removeRouteTarget(entity);
            removeLookTarget(entity);
            return;
        }

        Vector2 horizontal = new Vector2(site.x - entity.x, site.z - entity.z);
        double distance = horizontal.length();
        if (!Double.isFinite(distance) || distance <= 1.0d) {
            removeRouteTarget(entity);
            setLookTarget(entity, site);
            return;
        }

        horizontal = horizontal.multiply((distance - 1.0d) / distance);
        Vector3 target = new Vector3(entity.x + horizontal.x, site.y, entity.z + horizontal.y);
        setLookTarget(entity, target);
        setRouteTarget(entity, target);
    }

    @Override
    public void onStart(EntityIntelligent entity) {
        if (entity instanceof EntityVillagerV2 villager) {
            int shift = getShiftLength(entity.getLevel().getDayTime());
            if (entity.getMemoryStorage().get(CoreMemoryTypes.LAST_REFILL_SHIFT) != shift) {
                this.stayTick = 100;
                this.walkTick = 200;
                villager.getRecipes().forEach(tag -> tag.putInt("uses", 0));
                entity.getMemoryStorage().put(CoreMemoryTypes.LAST_REFILL_SHIFT, shift);
            }
            if (stayTick < 100) setTarget(entity);
        }
        super.onStart(entity);
    }

    public int getShiftLength(int daytime) {
        if (daytime >= 0 && daytime < 8000) return 0;
        if (daytime >= 10000 && daytime < 11000) return 1;
        return -1;
    }
}
