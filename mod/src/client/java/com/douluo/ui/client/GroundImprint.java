package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.block.Blocks;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.*;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;
import org.joml.Matrix4f;
import java.util.*;
import static com.douluo.ui.client.SpiritSurfaces.*;
import static java.lang.Math.*;

/** Cast once at impact, not on every rendered frame. Tiles follow exposed surfaces
 * and never place fire, break blocks or summon short-lived entities. */
final class GroundImprint {
    private static final int STEAM=13;
    private static ShaderProgram shader;
    private static final Deque<Trace> TRACES=new ArrayDeque<>();
    private record Tile(BlockPos block,double y,double minX,double minZ,double maxX,double maxZ,int kind){}
    private record Trace(Vec3d p,double size,int at,int lifetime,int color,double heading,
                         int seed,int kind,boolean owner,List<Tile> tiles){}
    private static int last,count;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(e->e.register(new Identifier("douluoui","imprint"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT, s->shader=s));
    }
    static void clear(){TRACES.clear();count=0;}
    static void tick(){
        if(TRACES.isEmpty())return;
        int t=SceneDirector.time();
        TRACES.removeIf(tr->t-tr.at>=tr.lifetime);
    }
    private static Tile top(MinecraftClient mc,int x,int z,double ox,double oy,double oz,int kind){
        Vec3d from=new Vec3d(ox,oy+.24,oz);
        var w=mc.world;
        var hit=w.raycast(new RaycastContext(from,from.add(0,-3.14,0),
                RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.ANY,mc.player));
        if(hit.getType()==HitResult.Type.MISS || hit.getSide()!=Direction.UP || hit.isInsideBlock())return null;
        BlockPos bp=hit.getBlockPos();
        if(bp.getX()!=x || bp.getZ()!=z)return null;
        var block=w.getBlockState(bp);
        var fluid=block.getFluidState();
        double y=hit.getPos().y+.017;
        boolean water=fluid.isIn(FluidTags.WATER) || block.isOf(Blocks.ICE) || block.isOf(Blocks.PACKED_ICE) ||
                block.isOf(Blocks.SNOW) || block.isOf(Blocks.SNOW_BLOCK);
        boolean wet=!fluid.isEmpty();
        if(kind==FIRE && water)kind=STEAM;
        else if(fluid.isIn(FluidTags.LAVA))kind=(kind==SEA || kind==FROST)?STEAM:FIRE;
        else if(wet && kind!=FROST && kind!=STORM)kind=SEA;
        if(wet)return new Tile(bp,y,x,z,x+1,z+1,kind);
        var shape=block.getCollisionShape(w,bp);
        if(shape.isEmpty())return null;
        // Clip to a single exposed box. Avoid drawing over fences, stairs' missing halves or tiny decorations.
        Box box=shape.getBoundingBox();
        if(abs(y-.017-bp.getY()-box.maxY)>.03 || box.getXLength()<.49 || box.getZLength()<.49)return null;
        if(!shape.equals(net.minecraft.util.shape.VoxelShapes.fullCube())){
            int faces=0;
            for(var part:shape.getBoundingBoxes()){
                if(abs(y-.017-bp.getY()-part.maxY)>.02)continue;
                if(++faces>1)return null;
                box=part;
            }
            if(faces!=1)return null;
        }
        return new Tile(bp,y,x+box.minX,z+box.minZ,x+box.maxX,z+box.maxZ,kind);
    }
    static void touch(Cue c){
        var mc=MinecraftClient.getInstance();
        if(mc.world==null || mc.player==null || FrameBudget.critical() || c.kind==HAZE)return;
        if(c.key.startsWith("status/") && c.kind!=FIRE && c.kind!=FROST && !c.key.equals("status/water"))return;
        int now=SceneDirector.time();
        if(last!=now){last=now;count=0;}
        if(count>=(FrameBudget.tier>1?3:1))return;
        Vec3d q=c.end;
        if(mc.player.squaredDistanceTo(q)>28*28 || !Double.isFinite(q.lengthSquared()))return;
        if(!c.hero && FrameBudget.tier<=1)return;
        for(Trace tr:TRACES)if(now-tr.at<6 && tr.p.squaredDistanceTo(q)<.62 && tr.kind==c.kind)return;
        int bx=MathHelper.floor(q.x),bz=MathHelper.floor(q.z);
        Tile hub=top(mc,bx,bz,q.x,q.y,q.z,c.kind);
        if(hub==null)return;
        count++;
        boolean basic=c.key.startsWith("basic/");
        double size=min(FrameBudget.tier>=2?2.44:1.51,c.radius*(basic?.88:1.34));
        int ticks=basic?12:switch(hub.kind){case FROST->51;case FIRE->44;case EARTH->37;case SEA,STEAM->32;default->23;};
        ArrayList<Tile> tiles=new ArrayList<>();
        tiles.add(hub);
        for(int x=MathHelper.floor(q.x-size);x<=MathHelper.floor(q.x+size);x++){
            for(int z=MathHelper.floor(q.z-size);z<=MathHelper.floor(q.z+size);z++){
                if(x==bx && z==bz)continue;
                double dx=max(0,abs(x+.5-q.x)-.5),dz=max(0,abs(z+.5-q.z)-.5);
                if(dx*dx+dz*dz>size*size)continue;
                var tile=top(mc,x,z,x+.5,q.y,z+.5,c.kind);
                if(tile!=null && abs(tile.y-hub.y)<=.69)tiles.add(tile);
            }
        }
        TRACES.addFirst(new Trace(new Vec3d(q.x,hub.y,q.z),size,now,ticks,c.rgb,toRadians(c.yaw),c.mark,
                hub.kind,c.hero,tiles));
        while(TRACES.size()>8)TRACES.removeLast();
    }
    static void draw(SceneFrame ctx){
        if(shader==null || TRACES.isEmpty() || FrameBudget.critical())return;
        var eye=ctx.camera().getPos();
        var m=ctx.matrixStack().peek().getPositionMatrix();
        var buffer=Tessellator.getInstance().getBuffer();
        buffer.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE_LIGHT);
        int remaining=2+FrameBudget.tier;
        for(var tr:TRACES){
            if(remaining<=0)break;
            if(eye.squaredDistanceTo(tr.p)>34*34 || eye.y<tr.p.y)continue;
            double age=SceneDirector.time()+ctx.tickDelta()-tr.at;
            int life=(int)round(16384*min(1,age/tr.lifetime));
            double c=cos(tr.heading)/tr.size,s=sin(tr.heading)/tr.size;
            int alpha=tr.owner?211:132;
            for(Tile f:tr.tiles){
                if(ctx.world().getBlockState(f.block).isAir())continue;
                for(int i=0;i<4;i++){
                    double x=i==1||i==2?f.maxX:f.minX,z=i<2?f.minZ:f.maxZ;
                    double u=x-tr.p.x,v=z-tr.p.z;
                    buffer.vertex(m,(float)(x-eye.x),(float)(f.y-eye.y),(float)(z-eye.z))
                            .color(tr.color>>16&255,tr.color>>8&255,tr.color&255,alpha)
                            .texture((float)(c*u+s*v),(float)(c*v-s*u)).light(f.kind,life).next();
                }
            }
            remaining--;
        }
        var built=buffer.endNullable();if(built==null)return;
        var prev=RenderSystem.getShader();
        try{
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            RenderSystem.setShader(()->shader);
            BufferRenderer.drawWithGlobalProgram(built);
        }finally{
            RenderSystem.setShader(()->prev);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();RenderSystem.depthMask(true);
        }
    }
    static void sparks(LightBatch fx,float dt){
        if(TRACES.isEmpty() || FrameBudget.tier<=0 || fx.left()<40)return;
        int left=min(168,fx.left()/3);
        for(var tr:TRACES){
            if(left<4)break;
            if(fx.camera.squaredDistanceTo(tr.p)>24*24)continue;
            double age=SceneDirector.time()+dt-tr.at,u=age/tr.lifetime;
            double gain=sin(PI*sqrt(min(1,u)))*(tr.owner?.68:.4);
            int n=FrameBudget.tier>1?24:12;
            for(int i=0;i<n && left>=2;i++){
                double a=tr.seed+i*2.39996,r=tr.size*(.16+.72*((i*.7341)%1));
                double x=tr.p.x+cos(a)*r,z=tr.p.z+sin(a)*r;
                Tile ground=null;
                for(var v:tr.tiles)if(x>=v.minX && x<=v.maxX && z>=v.minZ && z<=v.maxZ){ground=v;break;}
                if(ground==null)continue;
                double y=ground.y;
                double q=(i*.618+age*.047)%1;
                switch(ground.kind){
                    case FIRE -> {
                        double h=q*q*.56;
                        fx.ray(x,y+h,z,x+.045*sin(a+age*.27),y+h+.072,z,.026,0xff6218,gain*(1-q));
                        fx.dot(x,y+h,z,.041,0xffce52,gain*(1-q));
                    }
                    case STEAM -> {
                        double h=q*.89;
                        fx.dot(x+.09*cos(a+q*3),y+h,z+.08*sin(a+q*3),.126+.22*q,0xaed8ea,gain*.4*sin(PI*q));
                    }
                    case SEA,EARTH -> {
                        double h=(.68+.41*sin(17*i))*u*(1-u)*2.7;
                        fx.ray(x,y+h,z,x+.02*cos(a),y+h+.084*(1-u),z+.02*sin(a),.042,
                                ground.kind==SEA?0xA0EEFF:0xDFA958,gain*.78);
                    }
                    case FROST -> {
                        double h=gain*(.24+.104*cos(i*3.12));
                        fx.ray(x,y,z,x+.043*cos(a),y+h,z+.043*sin(a),.055,0x78d6ff,gain);
                        fx.dot(x+.043*cos(a),y+h,z+.043*sin(a),.044,0xdff8ff,gain);
                    }
                    case STORM -> {
                        if(i%3!=0)continue;
                        fx.ray(x,y,z,x+.14*cos(a+floor(age)),y+.12,z+.12*sin(a+floor(age)),.022,0x67CFFF,gain);
                    }
                    default -> {continue;}
                }
                left-=2;
            }
        }
    }
    private GroundImprint(){}
}
