package com.douluo.ui.client;

import com.douluo.ui.CombatGround;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.block.Block;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.texture.Sprite;
import net.minecraft.screen.PlayerScreenHandler;
import net.minecraft.util.math.*;
import com.mojang.blaze3d.systems.RenderSystem;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import java.util.*;
import static java.lang.Math.*;

/** Reuses the world block atlas. No falling-block entities or changes to client world state. */
final class RuptureStage {
    private record Cell(BlockPos at,int raw,boolean open){}
    private record Wave(int start,int end,Vec3d at,int color,Cell[] cells){}
    private static final Deque<Wave> WAVES=new ArrayDeque<>();
    private static final Vec3d NORTH=new Vec3d(0,0,1);
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(CombatGround.CHANNEL,(c,h,b,r)->{
            var dim=b.readIdentifier();Vec3d anchor=SceneDirector.vec(b);
            int color=b.readInt(),duration=b.readUnsignedByte(),count=b.readUnsignedByte();
            if(count<1 || count>CombatGround.MAX_PATCH || !Double.isFinite(anchor.lengthSquared()))return;
            Cell[] cells=new Cell[count];
            for(int i=0;i<count;i++)cells[i]=new Cell(b.readBlockPos(),b.readVarInt(),b.readBoolean());
            c.execute(()->{
                if(c.world==null || c.player==null || !c.world.getRegistryKey().getValue().equals(dim)
                        || c.player.squaredDistanceTo(anchor)>52*52)return;
                int t=SceneDirector.time();
                while(WAVES.size()>=10)WAVES.removeLast();
                WAVES.addFirst(new Wave(t,t+min(110,max(16,duration)),anchor,color,cells));
            });
        });
    }
    static void clear(){WAVES.clear();}
    static void tick(){WAVES.removeIf(w->w.end<SceneDirector.time());}
    static void render(SceneFrame ctx){
        if(WAVES.isEmpty())return;
        Vec3d eye=ctx.camera().getPos();
        double now=SceneDirector.time()+ctx.tickDelta();
        int budget=FrameBudget.critical()?11:32+FrameBudget.tier*23;
        var old=RenderSystem.getShader();
        int tex=RenderSystem.getShaderTexture(0);
        var mc=MinecraftClient.getInstance();
        var out=Tessellator.getInstance().getBuffer();
        var view=ctx.matrixStack().peek().getPositionMatrix();
        var point=new Vector3f();
        out.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE);
        try{
            blocks:for(var wave:WAVES){
                if(wave.at.squaredDistanceTo(eye)>35*35)continue;
                for(var chip:wave.cells){
                    if(budget<=0)break blocks;
                    var p=chip.at;double dx=p.getX()+.5-wave.at.x,dz=p.getZ()+.5-wave.at.z;
                    double dist=hypot(dx,dz),t=now-wave.start-dist*.39;
                    double seed=fract(p.asLong()*1.19e-7+cos(p.getZ()*12.5+p.getX()*29.6)*63.1);
                    double span=10.5+seed*6;
                    if(t<0 || t>=span)continue;
                    double u=t/span,arch=4*u*(1-u),outward=u*(.38+.51*seed);
                    double y=p.getY()+1.01+(.29+.69*seed)*arch-(chip.open?.88*u:0);
                    double x=p.getX()+.5+dx*outward/max(.85,dist);
                    double z=p.getZ()+.5+dz*outward/max(.85,dist);
                    if(eye.squaredDistanceTo(x,y,z)<.67)continue;
                    var state=Block.getStateFromRawId(chip.raw);
                    Sprite sprite=mc.getBlockRenderManager().getModels().getModel(state).getParticleSprite();
                    int tint=mc.getBlockColors().getColor(state,ctx.world(),p,0);
                    if(tint==-1)tint=0xffffff;
                    float light=.52f+.032f*ctx.world().getLightLevel(p.up());
                    float a=(float)(.26+.48*seed);
                    float fade=(float)(1-BossStage.ease(.57,1,u));
                    var mat=new Matrix4f(view).translate((float)(x-eye.x),(float)(y-eye.y),(float)(z-eye.z))
                            .rotateYXZ((float)(seed*1.7+u*1.11),(float)(u*3.13+seed*.31),(float)(u*(seed-.55)*7))
                            .scale(a*fade,(.13f+.24f*(float)seed)*fade,a*.78f*fade);
                    solid(out,mat,point,sprite,light,tint,seed);
                    budget--;
                }
            }
        }finally{
            var buf=out.endNullable();
            if(buf!=null)try{
                RenderSystem.enableDepthTest();RenderSystem.depthMask(true);
                RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
                RenderSystem.setShaderTexture(0,PlayerScreenHandler.BLOCK_ATLAS_TEXTURE);
                RenderSystem.setShader(GameRenderer::getPositionColorTexProgram);
                BufferRenderer.drawWithGlobalProgram(buf);
            }finally{
                RenderSystem.setShaderTexture(0,tex);RenderSystem.setShader(()->old);
                RenderSystem.enableCull();RenderSystem.disableBlend();
            }
        }
        cracks(ctx,eye,now);
    }

    private static final int[][] FACES={{2,3,7,6},{4,5,1,0},{0,1,3,2},{5,4,6,7},{1,5,7,3},{4,0,2,6}};
    private static final float[] SHADE={1.14f,.52f,.87f,.79f,.66f,.91f};
    private static double fract(double x){return x-floor(x);}
    private static void solid(BufferBuilder b,Matrix4f at,Vector3f v,Sprite tex,float sky,int rgb,double seed){
        float u=tex.getMinU(),w=tex.getMaxU()-u,a=tex.getMinV(),h=tex.getMaxV()-a;
        u+=w*(float)seed*.28f;a+=h*(float)seed*.29f;
        for(int i=0;i<6;i++){
            float f=min(1,SHADE[i]*sky);
            int red=(int)((rgb>>16&255)*f),g=(int)((rgb>>8&255)*f),blue=(int)((rgb&255)*f);
            for(int j=0;j<4;j++){
                int k=FACES[i][j];
                v.set((k&1)-.5f,((k>>1)&1)-.5f,((k>>2)&1)-.5f).mulPosition(at);
                b.vertex(v.x,v.y,v.z).color(red,g,blue,255).texture(u+(j==0||j==3?0:w*.59f),a+(j<2?h*.56f:0)).next();
            }
        }
    }
    private static void cracks(SceneFrame ctx,Vec3d eye,double now){
        int budget=42+25*FrameBudget.tier;
        try(var m=new FacetBatch(ctx,true)){
            for(var w:WAVES){
                if(w.at.squaredDistanceTo(eye)>37*37)continue;
                double fade=BossStage.ease(0,12,w.end-now);
                for(var c:w.cells){
                    if(--budget<0)return;
                    Vec3d p=Vec3d.ofBottomCenter(c.at).add(0,c.open?.015:1.015,0);
                    double t=now-w.start-.39*p.distanceTo(w.at);
                    if(t<0)continue;
                    var beneath=ctx.world().getBlockState(c.open?c.at.down():c.at);
                    if(beneath.isAir())continue;
                    double seed=fract(c.at.getX()*.913+c.at.getZ()*.324);
                    Vec3d away=p.subtract(w.at).multiply(1,0,1).normalize();
                    Matrix4f ground=m.basis(p,away.lengthSquared()<.3?NORTH:away,1);
                    double foot=.075+.077*seed;
                    m.alpha=(int)(fade*203);
                    m.tri(ground,0x150F19,-foot,0,-.04,.6*foot,0,.24,0,0,-.57);
                    m.tri(ground,0x231A21,0,0,.06,-foot,0,-.11,.29,0,.48);
                    m.tri(ground,0x130F19,-foot,0,-.04,.045,0,-.027,-.37,0,.34);
                    m.alpha=(int)(fade*229*(.12+.88*(1-BossStage.ease(1,18,t))));
                    m.tri(ground,w.color,-.048,.014,-.15,.028,.014,.11,.023,.014,-.48);
                    m.tri(ground,w.color,-.023,.014,-.11,.043,.014,.15,.24,.014,.39);
                }
            }
        }
    }
    private RuptureStage(){}
}
