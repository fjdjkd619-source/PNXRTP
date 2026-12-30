package org.powernukkitx.entity.ai.route.data;

import org.powernukkitx.math.Vector3;
import lombok.Getter;
import lombok.Setter;
import org.jetbrains.annotations.NotNull;

import java.util.Objects;

/**
 * pathfinding node
 */


@Getter
@Setter
public final class Node implements Comparable<Node> {

    private Vector3 vector3;
    private Node parent;
    private int G;
    private int H;
    private int F;

    public Node(Vector3 vector3, Node parent, int G, int H) {
        this.vector3 = vector3;
        this.parent = parent;
        this.G = G;
        this.H = H;
        this.F = G + H;
    }

    @Override
    public int compareTo(@NotNull Node o) {
        Objects.requireNonNull(o);
        int byTotalCost = Integer.compare(this.getF(), o.getF());
        if (byTotalCost != 0) {
            return byTotalCost;
        }
        double thisTieBreakCost = this.getG() + (this.getH() * 0.1);
        double otherTieBreakCost = o.getG() + (o.getH() * 0.1);
        return Double.compare(thisTieBreakCost, otherTieBreakCost);
    }

    @Override
    public String toString() {
        return vector3.toString() + "| G:" + this.G + " H:" + this.H + " F" + this.getF() + (this.parent != null ? "\tparent:" + this.parent.getVector3() : "");
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Node node = (Node) o;
        return G == node.G && H == node.H && F == node.F && Objects.equals(vector3, node.vector3) && Objects.equals(parent, node.parent);
    }

    @Override
    public int hashCode() {
        return Objects.hash(vector3, parent, G, H, F);
    }
}
