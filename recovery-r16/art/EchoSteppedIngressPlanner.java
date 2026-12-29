package org.powernukkitx.terra;

import java.util.*;

/** Deterministic, bounded read-only proposal for a secret dungeon access passage.
 * No server hooks or writes. A production integration would need immutable base
 * terrain, placement reservation, all preflight and WAL ownership checks. */
final class EchoSteppedIngressPlanner {
    enum Material { AIR, SOLID_EXCAVATABLE, FLUID, OTHER }
    interface Terrain { Material at(Pos pos); }
    record Pos(int x,int y,int z) {
        Pos plus(int dx,int dy,int dz){return new Pos(x+dx,y+dy,z+dz);}
    }
    record Plan(List<Pos> route,Set<Pos> excavation,int naturalWalkable,int visited,int score) {}
    record Node(Pos position,int cost) {}
    static final Pos GATE=new Pos(0,1,-59);
    private static final int MAX_VISITED=50_000, MAX_STEPS=80, POCKET_MIN=32;
    private static final int[][] HORIZONTAL={{0,-1},{-1,0},{1,0},{0,1}};
    private static final int[][] ADJACENT={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
    private static final Comparator<Pos> POSITION=Comparator.comparingInt(Pos::z).thenComparingInt(Pos::x).thenComparingInt(Pos::y);
    private final Terrain actual;
    private final Map<Pos,Material> memo=new HashMap<>();
    private EchoSteppedIngressPlanner(Terrain actual){this.actual=Objects.requireNonNull(actual);}
    static Optional<Plan> plan(Terrain actual){return new EchoSteppedIngressPlanner(actual).find();}
    private Material at(Pos p){return memo.computeIfAbsent(p,actual::at);}
    private static boolean inside(Pos p){
        return p.x>=-16&&p.x<=16&&p.y>=-15&&p.y<=17&&p.z>=-107&&p.z<=-60;
    }
    private boolean clearable(Pos p){
        if(p.equals(GATE)||p.equals(GATE.plus(0,1,0))||p.equals(GATE.plus(0,2,0)))return true;
        // The extra two headroom blocks are within the fixed search envelope.
        if(p.x < -16||p.x>16||p.z< -107||p.z> -60||p.y< -15||p.y>19)return false;
        var mat=at(p);if(mat!=Material.AIR&&mat!=Material.SOLID_EXCAVATABLE)return false;
        for(var d:ADJACENT){
            var n=p.plus(d[0],d[1],d[2]);
            // Near the existing authored gate use its known air. All other
            // adjacent cells are checked against actual untouched terrain.
            if(n.z==-59&&Math.abs(n.x)<=3&&n.y>=1&&n.y<=5)continue;
            if(at(n)==Material.FLUID)return false;
        }
        return true;
    }
    private boolean supported(Pos p){
        return p.equals(GATE)||at(p.plus(0,-1,0))==Material.SOLID_EXCAVATABLE;
    }
    private boolean node(Pos p){return inside(p)&&supported(p)&&clearable(p)&&clearable(p.plus(0,1,0));}
    private Pos extraHead(Pos a,Pos b){
        return a.y==b.y?null:(a.y<b.y?a:b).plus(0,2,0);
    }
    private boolean step(Pos a,Pos b){
        if(Math.abs(a.x-b.x)+Math.abs(a.z-b.z)!=1||Math.abs(a.y-b.y)>1)return false;
        Pos extra=extraHead(a,b);
        return node(b)&&(extra==null||clearable(extra));
    }
    private int cost(Pos a,Pos b){
        int cost=1+(a.y==b.y?0:2);
        for(Pos p:List.of(b,b.plus(0,1,0)))if(at(p)==Material.SOLID_EXCAVATABLE)cost+=4;
        Pos extra=extraHead(a,b);
        if(extra!=null&&!extra.equals(GATE.plus(0,2,0))&&at(extra)==Material.SOLID_EXCAVATABLE)cost+=4;
        return cost;
    }
    private boolean natural(Pos p){
        return inside(p)&&supported(p)&&at(p)==Material.AIR&&at(p.plus(0,1,0))==Material.AIR
                &&clearable(p)&&clearable(p.plus(0,1,0));
    }
    private int pocket(Pos start){
        if(!natural(start))return 0;
        Set<Pos> seen=new HashSet<>();Set<Long> columns=new HashSet<>();ArrayDeque<Pos> queue=new ArrayDeque<>();
        seen.add(start);queue.add(start);
        while(!queue.isEmpty()&&columns.size()<POCKET_MIN){
            Pos p=queue.removeFirst();columns.add(((long)p.x<<32)^(p.z&0xffffffffL));
            for(var d:HORIZONTAL)for(int dy:new int[]{0,-1,1}){
                Pos q=p.plus(d[0],dy,d[1]);if(seen.contains(q)||!natural(q))continue;
                Pos extra=extraHead(p,q);if(extra!=null&&at(extra)!=Material.AIR)continue;
                seen.add(q);queue.add(q);
            }
            if(seen.size()>2048)break; // bounded natural component probe
        }
        return columns.size();
    }
    private Optional<Plan> finish(Pos end,Map<Pos,Pos> parent,int visits,int cost,int natural){
        List<Pos> route=new ArrayList<>();Set<Pos> supports=new HashSet<>(),clear=new TreeSet<>(POSITION);
        for(Pos p=end;p!=null;p=parent.get(p)){
            route.add(p);if(route.size()>MAX_STEPS)return Optional.empty();
        }
        Collections.reverse(route);
        if(!route.getFirst().equals(GATE)||route.size()<2)return Optional.empty();
        for(int i=1;i<route.size();i++){
            Pos p=route.get(i),prev=route.get(i-1);if(!step(prev,p))return Optional.empty();
            supports.add(p.plus(0,-1,0));clear.add(p);clear.add(p.plus(0,1,0));
            Pos extra=extraHead(prev,p);
            if(extra!=null&&!extra.equals(GATE.plus(0,2,0)))clear.add(extra);
        }
        // Never excavate a support for a later step or create a vertical
        // shortcut through the route's floor. Test exact plan, not local scores.
        if(!Collections.disjoint(clear,supports))return Optional.empty();
        Set<Pos> carve=new TreeSet<>(POSITION);
        for(Pos p:clear)if(at(p)==Material.SOLID_EXCAVATABLE)carve.add(p);
        if(carve.isEmpty()&&route.size()<2)return Optional.empty();
        for(Pos support:supports)if(at(support)!=Material.SOLID_EXCAVATABLE)return Optional.empty();
        return Optional.of(new Plan(List.copyOf(route),Collections.unmodifiableSet(carve),natural,visits,cost));
    }
    private Optional<Plan> find(){
        Map<Pos,Integer> distance=new HashMap<>();Map<Pos,Pos> parent=new HashMap<>();
        PriorityQueue<Node> queue=new PriorityQueue<>(Comparator.comparingInt(Node::cost).thenComparing(Node::position,POSITION));
        distance.put(GATE,0);queue.add(new Node(GATE,0));int visits=0;
        while(!queue.isEmpty()){
            Node n=queue.remove();Pos p=n.position;
            if(n.cost!=distance.get(p))continue;
            if(++visits>MAX_VISITED)return Optional.empty();
            if(p.z<=-64&&natural(p)){
                int natural=pocket(p);
                if(natural>=POCKET_MIN){
                    var plan=finish(p,parent,visits,n.cost,natural);
                    if(plan.isPresent())return plan;
                }
            }
            for(var d:HORIZONTAL){
                // Only advance outward or laterally; no loops returning into
                // the owned structure and no arbitrary vertical shafts.
                if(d[1]>0||p.equals(GATE)&&d[1]!=-1)continue;
                for(int dy:new int[]{0,-1,1}){
                    Pos q=p.plus(d[0],dy,d[1]);if(!step(p,q))continue;
                    int next=n.cost+cost(p,q);
                    if(next>=distance.getOrDefault(q,Integer.MAX_VALUE))continue;
                    distance.put(q,next);parent.put(q,p);queue.add(new Node(q,next));
                }
            }
        }
        return Optional.empty();
    }
}
