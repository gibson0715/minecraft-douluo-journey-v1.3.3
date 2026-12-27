package com.douluo.ui.client;

import net.minecraft.client.model.ModelPart;
import net.minecraft.client.render.item.ItemRenderer;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.*;
import net.minecraft.client.render.entity.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.item.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import java.util.*;

/** Standard 64px skin islands split at real elbow, wrist, knee and ankle pivots. +Z faces the target. */
final class PlayerBones {
    static final int HIP=0,CHEST=1,HEAD=2,RARM=3,RELBOW=4,RHAND=5,LARM=6,LELBOW=7,LHAND=8,
            RLEG=9,RKNEE=10,RFOOT=11,LLEG=12,LKNEE=13,LFOOT=14,WEAPON=15,OFF=16;
    static final float UNIT=1f/16, DEG=(float)(Math.PI/180);
    int ornaments;
    float wingSpread,wingBeat,bank;
    final Matrix4f[] bind=new Matrix4f[17];
    private final Matrix3f normal=new Matrix3f();
    private record Part(int joint,ModelPart.Cuboid box,PlayerModelPart toggle){}
    private static final class Mesh {
        static final Set<Direction> ALL=EnumSet.allOf(Direction.class);
        static final List<Part> BROAD=skin(false),SLIM=skin(true);
        static final Map<EquipmentSlot,List<Part>> ARMOR=armor();
    }
    private static final Map<String,Identifier> ARMOR_TEX=new HashMap<>();
    private static final Map<String,Integer> SOCKET=Map.ofEntries(
            Map.entry("chest",CHEST),Map.entry("belly",HIP),Map.entry("crest",HEAD),
            Map.entry("palmR",RHAND),Map.entry("palmL",LHAND),Map.entry("weapon",WEAPON),Map.entry("off",OFF),
            Map.entry("armR",RARM),Map.entry("armL",LARM),Map.entry("wristR",RELBOW),Map.entry("wristL",LELBOW),
            Map.entry("shoeR",RFOOT),Map.entry("shoeL",LFOOT),Map.entry("shinR",RKNEE),Map.entry("shinL",LKNEE));
    static int socket(String name){return SOCKET.getOrDefault(name,-1);}
    PlayerBones(){Arrays.setAll(bind,i->new Matrix4f());}
    private static Part box(int n,int u,int v,int width,int height,int depth,float y,float pad,boolean mirror,PlayerModelPart part,int h) {
        return new Part(n,new ModelPart.Cuboid(u,v,-width*.5f,y,-depth*.5f,width,height,depth,pad,pad,pad,mirror,64,h,Mesh.ALL),part);
    }
    private static List<Part> skin(boolean slim){
        var all=new ArrayList<Part>();
        for(int layer=0;layer<=1;layer++){
            boolean top=layer!=0;
            float pad=top?.23f:0;
            all.add(box(HEAD,top?32:0,0,8,8,8,-8,top?.45f:0,false,top?PlayerModelPart.HAT:null,64));
            all.add(box(CHEST,16,16+16*layer,8,12,4,-12,pad,false,top?PlayerModelPart.JACKET:null,64));
            for(int side=0;side<2;side++){
                boolean left=side==1;
                int u=left?(top?48:32):40,v=left?48:(top?32:16);
                int joint=left?LARM:RARM;
                PlayerModelPart a=top?(left?PlayerModelPart.LEFT_SLEEVE:PlayerModelPart.RIGHT_SLEEVE):null;
                int w=slim?3:4;
                all.add(box(joint,u,v,w,6,4,-1,pad,false,a,64));
                all.add(box(joint+1,u,v+6,w,4,4,0,pad+.035f,false,a,64));
                all.add(box(joint+2,u,v+10,w,2,4,0,pad+.045f,false,a,64));
                u=left?(top?0:16):0;
                joint=left?LLEG:RLEG;
                PlayerModelPart l=top?(left?PlayerModelPart.LEFT_PANTS_LEG:PlayerModelPart.RIGHT_PANTS_LEG):null;
                all.add(box(joint,u,v,4,6,4,0,pad,false,l,64));
                all.add(box(joint+1,u,v+6,4,4,4,0,pad+.035f,false,l,64));
                all.add(box(joint+2,u,v+10,4,2,4,0,pad+.045f,false,l,64));
            }
        }
        return List.copyOf(all);
    }
    private static Map<EquipmentSlot,List<Part>> armor(){
        var layers=new EnumMap<EquipmentSlot,List<Part>>(EquipmentSlot.class);
        layers.put(EquipmentSlot.HEAD,List.of(box(HEAD,0,0,8,8,8,-8,1,false,null,32)));
        var arms=new ArrayList<Part>();var legs=new ArrayList<Part>();var boots=new ArrayList<Part>();
        arms.add(box(CHEST,16,16,8,12,4,-12,1,false,null,32));
        legs.add(box(CHEST,16,16,8,12,4,-12,.51f,false,null,32));
        for(int i=0;i<2;i++){
            boolean l=i==1;
            int j=l?LARM:RARM;
            arms.add(box(j,40,16,4,6,4,-1,1,l,null,32));
            arms.add(box(j+1,40,22,4,4,4,0,1,l,null,32));
            arms.add(box(j+2,40,26,4,2,4,0,1,l,null,32));
            j=l?LLEG:RLEG;
            legs.add(box(j,0,16,4,6,4,0,.5f,l,null,32));
            legs.add(box(j+1,0,22,4,4,4,0,.5f,l,null,32));
            legs.add(box(j+2,0,26,4,2,4,0,.5f,l,null,32));
            boots.add(box(j+1,0,22,4,4,4,0,1,l,null,32));
            boots.add(box(j+2,0,26,4,2,4,0,1,l,null,32));
        }
        layers.put(EquipmentSlot.CHEST,arms);layers.put(EquipmentSlot.LEGS,legs);layers.put(EquipmentSlot.FEET,boots);
        return layers;
    }
    private Matrix4f joint(int slot,int parent,float x,float y,float z,float pitch,float yaw,float roll){
        return bind[slot].set(bind[parent]).translate(x*UNIT,y*UNIT,z*UNIT).rotateYXZ(yaw*DEG,pitch*DEG,roll*DEG);
    }
    void solve(float[] v,boolean slim,float pitch,float look,float duck,boolean first){
        float dip=first?0:duck;
        bind[HIP].translation(v[21]*.01f,.756f+v[22]*.01f-dip*.18f,v[23]*.01f)
                .rotateYXZ(v[19]*DEG,v[18]*DEG,v[20]*DEG);
        joint(CHEST,HIP,0,0,0,v[3]+dip*21+pitch*.23f,v[4],v[5]);
        joint(HEAD,CHEST,0,12,0,v[0]+pitch*.77f-dip*16,v[1]-look,v[2]);
        for(int side=0;side<2;side++){
            int a=side==0?RARM:LARM,leg=side==0?RLEG:LLEG,k=6+side*3;
            int sign=side==0?-1:1;
            joint(a,CHEST,sign*(slim?5.45f:5.93f),11,0,v[k]+pitch*.29f,v[k+1],v[k+2]);
            joint(a+1,a,0,-5,0,-v[24+side],0,0);
            joint(a+2,a+1,0,-4,0,0,v[28+side],0);
            k=12+side*3;
            joint(leg,HIP,sign*1.95f,0,0,v[k]-dip*36,v[k+1],v[k+2]);
            joint(leg+1,leg,0,-6,0,v[26+side]+dip*52,0,0);
            joint(leg+2,leg+1,0,-4,0,v[36+side]-dip*15,0,0);
            k=30+side*3;
            joint(side==0?WEAPON:OFF,a+2,0,-1,0,v[k]+90,v[k+1],v[k+2]);
        }
    }
    // Grounding is evaluated after all animation layers, using the bottom of the
    // rotated boot box. Only positive authored jumps are allowed to leave the floor.
    private float sole(int foot){
        var m=bind[foot];
        return m.m31()-UNIT*2*(Math.max(0,m.m11())+Math.abs(m.m01())+Math.abs(m.m21()));
    }
    void plant(float height,float weight){
        float adjust=MathHelper.clamp(height-Math.min(sole(RFOOT),sole(LFOOT)),-.42f,.42f)*weight;
        for(var m:bind)m.m31(m.m31()+adjust);
    }
    /** A tucked roll rotates about the pelvis. Lift the entire chain together
     * if the crown, glove or elbow would cross the floor during inversion. */
    void clearRoll(){
        Matrix4f head=bind[HEAD];
        float min=head.m31()+.5f*Math.min(0,head.m11())-.25f*(Math.abs(head.m01())+Math.abs(head.m21()));
        for(int i=RARM;i<=LHAND;i++){
            Matrix4f m=bind[i];
            min=Math.min(min,m.m31()-.125f);
        }
        if(min<0)for(var m:bind)m.m31(m.m31()-min);
    }
    private void link(int part,float size,float x,float y,float z,float a,float b,float c){
        float dx=a-x,dy=b-y,dz=c-z;
        float length=(float)Math.sqrt(dx*dx+dy*dy+dz*dz);
        bind[part].translation(x,y,z).rotate(new org.joml.Quaternionf().rotationTo(0,-1,0,dx/length,dy/length,dz/length))
                .scale(1,length/(size*UNIT),1);
    }
    /** Seat the pelvis, open both knees, then tuck one ankle over the other.
     *  The open right palm at (-.144,.66,.454) is also the destination for the soul ring. */
    void meditate(boolean narrow,float u,float time){
        float breath=(float)Math.sin(time*.095f)*.015f*u;
        float y=.756f-.535f*u+breath;
        bind[HIP].translation(0,y,0);
        joint(CHEST,HIP,0,0,0,(2+breath*64)*u,0,0);
        joint(HEAD,CHEST,0,12,0,(14+breath*99)*u,2*u,0);
        for(int s=0;s<2;s++){
            int a=s==0?RARM:LARM,leg=s==0?RLEG:LLEG;
            float sign=s==0?-1:1;
            float sx=sign*(narrow?.34f:.37f),sy=y+.6875f;
            float ex=sx+sign*.05f*u,ey=sy-.3125f+.024f*u,ez=.099f*u;
            float wx=MathHelper.lerp(u,sx,sign*.223f),wy=ey-.25f+(s==0?.268f:.120f)*u,wz=.345f*u;
            float hx=MathHelper.lerp(u,sx,sign*.129f),hy=wy-.125f+(s==0?.166f:.135f)*u,hz=.454f*u;
            link(a,5,sx,sy,.019f*u,ex,ey,ez);
            link(a+1,4,ex,ey,ez,wx,wy,wz);
            link(a+2,2,wx,wy,wz,hx,hy,hz);
            float x=sign*.122f;
            float kx=x+.235f*u*sign,ky=MathHelper.lerp(u,.381f,.194f),kz=.263f*u;
            float ax=x-sign*.029f*u,ay=MathHelper.lerp(u,.131f,s==0?.146f:.257f),az=.386f*u;
            float fx=x-sign*.179f*u,fy=MathHelper.lerp(u,.006f,s==0?.132f:.243f),fz=.429f*u;
            link(leg,6,x,y,0,kx,ky,kz);
            link(leg+1,4,kx,ky,kz,ax,ay,az);
            link(leg+2,2,ax,ay,az,fx,fy,fz);
        }
    }
    static boolean slim(AbstractClientPlayerEntity p){return "slim".equals(p.getModel());}
    private void drawSkin(List<Part> parts,AbstractClientPlayerEntity p,MatrixStack matrices,VertexConsumer out,int light,int overlay,
                          float r,float g,float b,boolean first){
        for(Part shape:parts){
            if(first && (shape.joint<RARM || shape.joint>LHAND))continue;
            if(shape.toggle!=null && !p.isPartVisible(shape.toggle))continue;
            matrices.push();
            var en=matrices.peek();
            en.getPositionMatrix().mul(bind[shape.joint]).rotateX((float)Math.PI);
            en.getNormalMatrix().mul(normal.set(bind[shape.joint])).rotateX((float)Math.PI);
            shape.box.renderCuboid(en,out,light,overlay,r,g,b,1);
            matrices.pop();
        }
    }
    private static net.minecraft.client.render.entity.model.ElytraEntityModel<AbstractClientPlayerEntity> elytra;
    private static final Identifier GLIDER=new Identifier("minecraft","textures/entity/elytra.png");
    static void reload(){elytra=null;ARMOR_TEX.clear();}
    private void glider(AbstractClientPlayerEntity p,MatrixStack stack,VertexConsumerProvider buffers,int light){
        if(elytra==null)elytra=new net.minecraft.client.render.entity.model.ElytraEntityModel<>(
                net.minecraft.client.MinecraftClient.getInstance().getEntityModelLoader().getModelPart(
                        net.minecraft.client.render.entity.model.EntityModelLayers.ELYTRA));
        var texture=p.getElytraTexture();
        if(texture==null && p.isPartVisible(PlayerModelPart.CAPE))texture=p.getCapeTexture();
        if(texture==null)texture=GLIDER;
        stack.push();
        var en=stack.peek();
        en.getPositionMatrix().mul(bind[CHEST]).translate(0,.75f,-.13f).rotateX((float)Math.PI);
        en.getNormalMatrix().mul(normal.set(bind[CHEST])).rotateX((float)Math.PI);
        elytra.setAngles(p,0,0,p.age,0,0);
        elytra.render(stack,ItemRenderer.getArmorGlintConsumer(buffers,RenderLayer.getArmorCutoutNoCull(texture),
                false,p.getEquippedStack(EquipmentSlot.CHEST).hasGlint()),light,OverlayTexture.DEFAULT_UV,1,1,1,1);
        stack.pop();
    }
    private static final Set<String> VANILLA_ARMOR=Set.of("leather","chainmail","gold","iron","diamond","netherite","turtle","seagod");
    void paint(AbstractClientPlayerEntity p,MatrixStack stack,VertexConsumerProvider buffers,int light,boolean first){
        paint(p,stack,buffers,light,first,false);
    }
    void paint(AbstractClientPlayerEntity p,MatrixStack stack,VertexConsumerProvider buffers,int light,boolean first,boolean hideGear){
        paint(p,stack,buffers,light,first,hideGear,false);
    }
    /** skipFirstArms=true 时第一人称不再绘制原版皮肤手臂，只保留兽武魂利爪（避免“只看见原版的手”）。 */
    void paint(AbstractClientPlayerEntity p,MatrixStack stack,VertexConsumerProvider buffers,int light,boolean first,boolean hideGear,boolean skipFirstArms){
        int overlay=LivingEntityRenderer.getOverlay(p,0);
        var out=buffers.getBuffer(RenderLayer.getEntityCutoutNoCull(p.getSkinTexture()));
        if(!(first && skipFirstArms))
            drawSkin(slim(p)?Mesh.SLIM:Mesh.BROAD,p,stack,out,light,overlay,1,1,1,first);
        if(!first && p.getEquippedStack(EquipmentSlot.CHEST).isOf(Items.ELYTRA) && (p.isFallFlying() || !hideGear))
            glider(p,stack,buffers,light);
        if(hideGear || first && skipFirstArms)return;
        for(var e:Mesh.ARMOR.entrySet()){
            if(first && e.getKey()!=EquipmentSlot.CHEST)continue;
            ItemStack item=p.getEquippedStack(e.getKey());
            if(!(item.getItem() instanceof ArmorItem piece))continue;
            String m=piece.getMaterial().getName();
            if(m.isEmpty() || !VANILLA_ARMOR.contains(m))continue;
            String path=m+"_layer_"+(e.getKey()==EquipmentSlot.LEGS?2:1);
            boolean dyed=piece instanceof DyeableArmorItem;
            for(int i=0;i<=(dyed?1:0);i++){
                Identifier tex=ARMOR_TEX.computeIfAbsent(path+(i==1?"_overlay":""),k->new Identifier("minecraft","textures/models/armor/"+k+".png"));
                var vertex=ItemRenderer.getArmorGlintConsumer(buffers,RenderLayer.getArmorCutoutNoCull(tex),false,item.hasGlint());
                int tone=i==0 && piece instanceof DyeableArmorItem dye?dye.getColor(item):0xffffff;
                drawSkin(e.getValue(),p,stack,vertex,light,OverlayTexture.DEFAULT_UV,((tone>>16)&255)/255f,((tone>>8)&255)/255f,(tone&255)/255f,first);
            }
        }
    }
}
