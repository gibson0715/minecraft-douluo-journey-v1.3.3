package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.VertexFormats;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.slf4j.LoggerFactory;
import java.util.*;
import static java.lang.Math.*;
import static com.douluo.ui.client.SpiritSurfaces.Cue;

/** A short cast is anchored to the server aim. A sustained form follows the body.
 * Never move a player's transform to compensate for an artwork's local origin. */
final class CelestialStage {
    private static final String[] FILES=new String[25];
    static{
        for(int w=1;w<FILES.length;w++)
            FILES[w]=String.format(Locale.ROOT,"celestials/%02d.dln",w);
    }
    private static final int[] COLOR={0,0xCE873F,0x2582FF,0xFF541C,0xFFDB88,
        0x79BBFF,0xFFCC50,0x289DFF,0x6AE351,0x9955F2,0xFFC438,0xB43FAC,
        0x694EBD,0x66E7F3,0xFF7CAA,0xFFBA67,0xFF85AF,0x35F6D7,0x159BFF,
        0xB6DDFF,0xFFA14C,0x52B6EE,0xD6AAFF,0xBC80FF,0xB1DEFF};
    private static ShaderProgram shader;
    private static boolean blocked;
    private static int budget,calls;
    private static final HashSet<UUID> shown=new HashSet<>();
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(r->r.register(new Identifier("douluoui","celestial"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT_NORMAL,s->shader=s));
    }
    static void reset(){
        if(!RenderSystem.isOnRenderThread()){RenderSystem.recordRenderCall(CelestialStage::reset);return;}
        FacetArchive.reset();shown.clear();blocked=false;
    }
    static void prepare(int w){
        if(w>0 && w<FILES.length && !blocked)FacetArchive.request(FILES[w]);
    }
    static FacetArchive.Book atlas(int id){
        return id>0 && id<FILES.length && !blocked?FacetArchive.get(FILES[id]):null;
    }
    static boolean shown(UUID who){return shown.contains(who);}
    static int color(int w,int slot){
        if(w==13 && slot>=1 && slot<=6)return switch(slot){
            case 1->0xF25D43;case 2->0xFF9833;case 3->0xF8D24A;
            case 4->0x50DD94;case 5->0x20DEED;default->0x527CFF;
        };
        if(w==15)return switch(slot){
            case 2,6->0x26CA7D;case 3->0xEA4834;case 5->0xBB8AE3;
            case 7,9,10->0x71DAFF;default->COLOR[w];
        };
        if(w==8 && slot==7)return 0xA764EA;
        if(w==16 && slot==6)return 0xFFCE54;
        if(w==14 && slot==6)return 0x529EED;
        if(w==10 && slot==5)return 0xA5E6FF;
        return COLOR[w];
    }
    static double ramp(double a,double b,double v){
        double t=min(1,max(0,(v-a)/(b-a)));
        return t*t*(3-2*t);
    }
    static final class Act {
        private final FacetArchive.Book book;
        private final Matrix4f root,matrix=new Matrix4f();
        Matrix4f socket;
        final int w,slot;
        final double age,wind,t,life,release,weight;
        final int wave;
        final boolean basic,self,first;
        double opacity,facing;
        int tint;
        private int emitted;
        boolean drew(){return emitted>0;}
        private final double fade;
        Act(SceneFrame frame,FacetArchive.Book book,Vec3d at,int w,int slot,double yaw,double age,
            double wind,double life,double scale,double opacity,boolean basic,boolean self,int wave){
            this.book=book;this.w=w;this.slot=slot;this.age=age;this.wind=wind;
            this.life=life;this.basic=basic;this.self=self;this.wave=wave;
            t=max(0,min(1,life));
            release=1-pow(1-t,3);
            weight=max(0,min(1,.01+.99*wind));
            fade=opacity;this.opacity=1;
            tint=basic?COLOR[w]:color(w,slot);
            first=!frame.camera().isThirdPerson();
            Vec3d view=frame.camera().getPos().subtract(at);
            facing=ramp(-.58,.58,(view.x*sin(yaw)+view.z*cos(yaw))/max(.1,view.length()));
            Vec3d rel=at.subtract(frame.camera().getPos());
            root=new Matrix4f(RenderSystem.getModelViewMatrix()).mul(frame.matrixStack().peek().getPositionMatrix())
                    .translate((float)rel.x,(float)rel.y,(float)rel.z).rotateY((float)yaw).scale((float)scale);
            var fb=MinecraftClient.getInstance().getFramebuffer();
            double close=1.-ramp(2.3,5.8,rel.length());
            float mask=first?(self?1f:.94f):(float)(self?.19+.653*close:.21+.36*close);
            if(w==18 && slot==1)mask=0;
            shader.getUniformOrDefault("Canvas").set((float)fb.textureWidth,(float)fb.textureHeight,
                    SpellLens.active()?(FrameBudget.refraction()?1f:.25f):0f,mask);
        }

        private Act(Matrix4f hand,FacetArchive.Book book,double time){
            this.book=book;this.root=hand;w=22;slot=0;wave=0;first=self=true;basic=false;
            age=time;wind=weight=opacity=fade=1.;life=t=.32;release=.68;tint=COLOR[22];
            var fb=MinecraftClient.getInstance().getFramebuffer();
            shader.getUniformOrDefault("Canvas").set((float)fb.textureWidth,(float)fb.textureHeight,0f,.82f);
        }

        void piece(int id,double x,double y,double z,double scale,double pitch,double yaw,double roll){
            place(id,x,y,z,scale,scale,scale,pitch,yaw,roll);
        }
        void place(int id,double x,double y,double z,double sx,double sy,double sz,
                   double pitch,double yaw,double roll){
            if(opacity*fade<.019 || calls<=0 || abs(sx*sy*sz)<.00002)return;
            var mesh=book.get(id);
            if(mesh==null || budget<mesh.faces())return;
            matrix.set(root);
            if(socket!=null)matrix.mul(socket);
            matrix.translate((float)x,(float)y,(float)z)
                    .rotateYXZ((float)yaw,(float)pitch,(float)roll).scale((float)sx,(float)sy,(float)sz);
            shader.getUniformOrDefault("Drama").set((float)age,(float)weight,(float)life,(float)(opacity*fade));
            shader.getUniformOrDefault("Palette").set(((tint>>16)&255)/255f,((tint>>8)&255)/255f,
                    (tint&255)/255f,(float)(w*10+slot));
            mesh.draw(matrix,shader);
            emitted++;calls--;budget-=mesh.faces();
        }
        void body(double x,double y,double z,double scale,double pitch,double yaw,double roll){
            piece(0,x,y,z,scale,pitch,yaw,roll);
            piece(1,x,y,z,scale,pitch,yaw,roll);
        }
    }
    private static void project(SceneFrame ctx,AbstractClientPlayerEntity p,SceneDirector.Form f,boolean self){
        if(f==null || !p.isAlive() || p.isSpectator() || p.isInvisible())return;
        var view=ctx.camera();int w=f.wid();
        double age=SceneDirector.time()+ctx.tickDelta()-f.start();
        if(!view.isThirdPerson() && self && age>24){
            // The wearer can look down freely. Never park an avatar between the eyes and the target.
            shown.add(p.getUuid());return;
        }
        double deployment=ramp(-.6,9,age);
        double fade=ramp(0,12,f.until()-SceneDirector.time()-ctx.tickDelta());
        Vec3d pos=p.getLerpedPos(ctx.tickDelta());
        if(view.getPos().squaredDistanceTo(pos)>34*34)return;
        FacetArchive.Book b=FacetArchive.get(FILES[w]);
        if(b==null)return;
        double yaw=-toRadians(MathHelper.lerpAngleDegrees(ctx.tickDelta(),p.prevBodyYaw,p.bodyYaw));
        double peak=1-ramp(11,28,age);
        double depth=(.78+.53*peak)*(w==2 || w==3?1.48:1);
        double h=2.51+.51*peak+.079*sin(.132*age);
        double size=(.53+.30*deployment+.22*peak)*(w==3 || w==2 || w==6?.96:1.14);
        // A longitudinal dragon or phoenix must not come between the shoulder
        // camera and the target. Bank to one side when looking from behind.
        double behind=ramp(-.28,.6,(sin(yaw)*(pos.x-view.getPos().x)+cos(yaw)*(pos.z-view.getPos().z))
                                     /max(.048,pos.distanceTo(view.getPos())));
        double sidestep=(.39+.58*behind)*(w==3 || w==2?.88:.4);
        if(w==6 || w==12)sidestep=0;
        var origin=pos.add(-sin(yaw)*depth+cos(yaw)*sidestep,h,-cos(yaw)*depth-sin(yaw)*sidestep);
        double near=ramp(.86,2.61,origin.distanceTo(view.getPos()));
        if(w==2 || w==3)yaw+=.94*behind;
        var act=new Act(ctx,b,origin,w,7,yaw,age,deployment,.30,size,
            fade*(self?.989:.871)*(.39+.61*near)*(.91+.09*peak),false,self,0);
        CelestialScore.ascend(act);
        if(act.emitted>0)shown.add(p.getUuid());
    }
    private static void cast(SceneFrame ctx,Cue c){
        if(c.boss!=null){EncounterScore.play(ctx,c);return;}
        int w=c.weapon;
        boolean sample=c.key.equals("status/water");
        if(w==0 && (sample || c.kind==SpiritSurfaces.SEA))w=18;
        if(w<=0 || w>=FILES.length)return;
        Vec3d anchor=c.point(ctx.tickDelta());
        double dist=anchor.distanceTo(ctx.camera().getPos());
        if(dist>44 || !c.hero && dist>30)return;
        int slot=c.slot;
        if(w==18){
            slot=sample?1:c.key.endsWith("_domain") || c.key.endsWith("_shift")?6:
                    c.key.endsWith("_basic")?4:2+Math.floorMod(c.mark,4);
        }
        double age=SceneDirector.time()-c.at+ctx.tickDelta();
        if(age<0 || age>c.duration)return;
        boolean basic=c.key.startsWith("basic/");
        int wave=basic || w==18?0:(c.mark-w*10-slot)/191;
        double wind=c.active==0?1:ramp(-.27,c.active*.91,age);
        double life=c.u(ctx.tickDelta());
        if(life>.96 || basic && life>.78){c.modeled=true;return;}
        var book=FacetArchive.get(FILES[w]);
        if(book==null)return;
        double near=ramp(.39,1.86,dist);
        double scale=c.radius*(basic?.75:slot==7?.85:1.)*(.65+.35*wind);
        double gain=(c.hero?1:.80)*(.69+.31*near)*(wave>0?.81:1);
        if(!basic && !sample)scale=CastFraming.fit(ctx,w,slot,dist,scale,c.hero);
        if(sample){
            wind=ramp(-1.,13.,age);
            scale=c.radius;gain=1;
        }
        var act=new Act(ctx,book,anchor,w,slot,-toRadians(c.yaw),age,wind,life,scale,gain,basic,c.hero,wave);
        CelestialScore.play(act);
        // Once a sculpted cue has loaded, an intentionally quiet beat or
        // a spent frame budget must never flash the legacy fallback into view.
        c.modeled=true;
        if(w==14 && slot==6 && !basic){
            var water=FacetArchive.get(FILES[18]);
            if(water!=null){
                var pool=new Act(ctx,water,anchor.add(0,-.266,0),18,1,-toRadians(c.yaw),age,
                        wind,life,scale,gain,false,c.hero,0);
                double r=.882+1.262*pool.release;
                pool.place(2,0,.046,0,r,.264,r,0,.126*age,0);
            }
        }
    }
    static void firstPerson(Matrix4f hand,AbstractClientPlayerEntity p,PlayerBones pose,int w,int action,int using,float dt){
        if(blocked || shader==null || !MantleStage.wantsHands(p,w))return;
        var book=atlas(22);
        if(book==null)return;
        var old=RenderSystem.getShader();
        int tex=RenderSystem.getShaderTexture(0);
        try(var saved=new FacetArchive.Bindings()){
            RenderSystem.enableDepthTest();RenderSystem.depthMask(true);RenderSystem.disableCull();
            RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            RenderSystem.setShaderTexture(0,0);
            RenderSystem.setShader(()->shader);shader.addSampler("Sampler0",0);
            budget=28000;calls=3;
            var view=new Matrix4f(RenderSystem.getModelViewMatrix()).mul(hand);
            MantleStage.hands(new Act(view,book,SceneDirector.time()+dt),p,pose,w,action,using,dt);
        }catch(RuntimeException e){
            blocked=true;
            LoggerFactory.getLogger("Douluo/Art").warn("Hand material pass suspended until reload.",e);
        }finally{
            RenderSystem.setShaderTexture(0,tex);RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.depthMask(true);
            RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();
        }
    }
    static void render(SceneFrame ctx,List<Cue> cues,Map<UUID,SceneDirector.Form> forms,boolean statuses){
        shown.clear();
        for(var c:cues)c.modeled=c.key.startsWith("status/") && ConditionScore.part(c.mark)>=0;
        if(blocked || shader==null || cues.isEmpty() && forms.isEmpty() && !statuses && !MantleStage.present() && !GraceStage.present() && !ContactSculpt.present())return;
        budget=FrameBudget.critical()?64000:116000+FrameBudget.tier*42000;
        calls=FrameBudget.critical()?13:24+FrameBudget.tier*8;
        MinecraftClient mc=MinecraftClient.getInstance();
        var old=RenderSystem.getShader();
        int tex=RenderSystem.getShaderTexture(0);
        try(var saved=new FacetArchive.Bindings()){
            RenderSystem.enableDepthTest();RenderSystem.depthMask(SpellLens.active());
            RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            int scene=SpellLens.backdrop();
            RenderSystem.setShaderTexture(0,scene);
            RenderSystem.setShader(()->shader);
            shader.addSampler("Sampler0",scene);
            if(MantleStage.present()){
                int sceneBudget=budget,limit=calls;
                // Keep wing pairs intact without consuming the cost reserved for a cast.
                calls=FrameBudget.critical()?7:FrameBudget.full()?22:16;
                budget=FrameBudget.critical()?36500:FrameBudget.full()?151000:106000;
                MantleStage.draw(ctx);
                calls=limit;budget=sceneBudget;
            }
            var effects=statuses?atlas(19):null;
            StatusScene.surfaces(ctx,effects,true);
            for(var c:cues)if(c.hero && c.weapon>0)cast(ctx,c);
            project(ctx,mc.player,forms.get(mc.player.getUuid()),true);
            for(var c:cues)if(c.hero && c.weapon==0)cast(ctx,c);
            if(GraceStage.present() && !FrameBudget.critical() && calls>0 && budget>2000){
                int before=budget,limit=calls;
                budget=min(36000,before);calls=min(9,limit);
                GraceStage.draw(ctx);
                budget+=before-min(36000,before);calls+=limit-min(9,limit);
            }
            StatusScene.surfaces(ctx,effects,false);
            for(var c:cues)if(!c.hero)cast(ctx,c);
            if(forms.size()>shown.size())for(var p:mc.world.getPlayers()){
                if(calls<=0 || budget<29000)break;
                if(p!=mc.player && !p.isInvisibleTo(mc.player))project(ctx,p,forms.get(p.getUuid()),false);
            }
            if(!FrameBudget.critical() && calls>0 && budget>1800 && ContactSculpt.present()){
                var dust=atlas(24);
                if(dust!=null){
                    calls=min(7,calls);budget=min(18000,budget);
                    ContactSculpt.draw(ctx,dust);
                }
            }
        }catch(RuntimeException e){
            blocked=true;
            LoggerFactory.getLogger("Douluo/Art").warn("Unable to draw a surface. Using the fallback until reload.",e);
        }finally{
            RenderSystem.setShaderTexture(0,tex);RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.depthMask(true);RenderSystem.enableDepthTest();
            RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();
        }
    }
    private CelestialStage(){}
}
