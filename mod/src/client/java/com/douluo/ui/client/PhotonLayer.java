package com.douluo.ui.client;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.slf4j.LoggerFactory;

import java.lang.reflect.*;
import java.util.*;

/** Photon 1.x optional additive layer. Uses FXRuntime with a position anchor, never an entity or block. */
final class PhotonLayer {
    private static final boolean PRESENT=FabricLoader.getInstance().isModLoaded("photon");
    private static final class Api {
        static final String PATH="com.lowdragmc.photon.client.";
        final Class<?> fx=Class.forName(PATH+"fx.FX");
        final Class<?> run=Class.forName(PATH+"fx.FXRuntime");
        final Class<?> obj=Class.forName(PATH+"gameobject.IFXObject");
        final Class<?> context=Class.forName(PATH+"fx.IEffect");
        final Constructor<?> create=fx.getConstructor();
        final Method decode=fx.getMethod("deserializeNBT",NbtCompound.class);
        final Method path=fx.getMethod("setFxLocation",Identifier.class);
        final Method runtime=fx.getMethod("createRuntime");
        final Method root=run.getMethod("getRoot");
        final Method emit=run.getMethod("emmit",context);
        final Method kill=run.getMethod("destroy",boolean.class);
        final Method translate=obj.getMethod("updatePos",Vector3f.class);
        final Method orient=obj.getMethod("updateRotation",Quaternionf.class);
        final Method scale=obj.getMethod("updateScale",Vector3f.class);
        final Object holder;
        Api()throws ReflectiveOperationException {
            holder=Proxy.newProxyInstance(getClass().getClassLoader(),new Class<?>[]{context},(o,m,a)->switch(m.getName()){
                case "getLevel"->MinecraftClient.getInstance().world;
                case "toString"->"DouluoWorldAnchor";
                case "hashCode"->System.identityHashCode(o);
                case "equals"->a!=null && a.length==1 && a[0]==o;
                default->null;
            });
        }
    }
    private static final Map<String,Object> CACHE=new LinkedHashMap<>(24,.75f,true){
        protected boolean removeEldestEntry(Map.Entry<String,Object> e){return size()>18;}
    };
    private static final List<Probe> ACTIVE=new ArrayList<>();
    private record Probe(Object runtime,int expires){}
    private static Api api;
    private static int loaded;
    private static boolean incompatible;
    private PhotonLayer(){}
    static String status(){
        return !PRESENT?"未加载":incompatible?"不兼容":!SceneOptions.current.photon?"关":
                "开启  当前 "+ACTIVE.size()+"  已播 "+loaded;
    }
    // Prepare the public Photon codecs and the ten shared programs before the first
    // exchange. Do not emit an invisible "test" particle or modify a world for this.
    private static final String[] MATERIALS={"pearl","wave","foil","lance","flake","ember","halo","petal","arc","star"};
    private static int step;
    private static boolean resetPending=true;
    static void afterReload(){step=0;resetPending=true;}
    static void prepare(MinecraftClient client){
        if(!PRESENT || incompatible || !SceneOptions.current.photon || SceneOptions.current.quality==0)return;
        if(!resetPending || client.getOverlay()!=null || client.world!=null && SceneDirector.time()>22)return;
        if(step==0 && !FrameBudget.canPrepare()){resetPending=false;return;}
        try{
            // Work on the render thread, one material per tick while entering the game.
            if(step==0){
                get("status/water");
            }else{
                var m=Class.forName(Api.PATH+"gameobject.emitter.data.material.CustomShaderMaterial");
                var material=m.getConstructor(Identifier.class).newInstance(new Identifier("photon","douluo/ph_"+MATERIALS[step-1]));
                m.getMethod("getShader").invoke(material);
            }
            if(++step>MATERIALS.length){step=0;resetPending=false;}
        }catch(Exception | LinkageError ex){
            LoggerFactory.getLogger("douluoui/photon").debug("跳过光效预热，改为首次使用时加载",ex);
            resetPending=false;step=0;
        }
    }
    static void trim(){
        if(CACHE.size()>2)CACHE.clear();
    }
    static void tick(){
        if(api==null || ACTIVE.isEmpty())return;
        var it=ACTIVE.iterator();
        while(it.hasNext()){
            Probe instance=it.next();
            if(instance.expires<=SceneDirector.time() || !SceneOptions.current.photon || SceneOptions.current.quality==0 || FrameBudget.tier==0){
                try{api.kill.invoke(instance.runtime,true);}catch(ReflectiveOperationException | LinkageError ignored){}
                it.remove();
            }
        }
    }
    static void clear(){
        if(api!=null)for(var x:ACTIVE){
            try{api.kill.invoke(x.runtime,true);}catch(ReflectiveOperationException|LinkageError ignored){}
        }
        ACTIVE.clear();CACHE.clear();incompatible=false;loaded=0;
    }
    private static Object get(String key)throws Exception{
        if(CACHE.containsKey(key))return CACHE.get(key);
        if(api==null)api=new Api();
        Object value=api.create.newInstance();
        try(var in=MinecraftClient.getInstance().getResourceManager().open(new Identifier("douluoui","fx/"+key+".fx"))){
            NbtCompound meta=NbtIo.readCompressed(in);
            if(meta.getInt("_version")!=1)throw new java.io.IOException("Photon 1.x asset expected");
            api.decode.invoke(value,meta.getCompound("fx"));
            api.path.invoke(value,new Identifier("douluoui",key));
        }catch(java.io.FileNotFoundException ex){
            LoggerFactory.getLogger("douluoui/photon").warn("无扩展光效 {}",key);
            value=null;
        }
        CACHE.put(key,value);return value;
    }
    static void emit(String key,Vec3d point,float yaw,float size,boolean important){
        if(!PRESENT || incompatible || !SceneOptions.current.photon || SceneOptions.current.quality==0 || FrameBudget.pressured())return;
        if(important ? FrameBudget.tier<2 && !FrameBudget.oneHeroLayer() : FrameBudget.tier<3)return;
        int cap=Math.max(1,FrameBudget.tier);
        if(ACTIVE.size()>=(important?cap:cap-1))return;
        var mc=MinecraftClient.getInstance();
        if(mc.world==null || mc.player==null || !Double.isFinite(point.lengthSquared()) ||
                point.squaredDistanceTo(mc.player.getPos())>28*28 || !Float.isFinite(yaw))return;
        try{
            Object effect=get(key);
            if(effect==null)return;
            Object value=api.runtime.invoke(effect);
            Object root=api.root.invoke(value);
            api.translate.invoke(root,new Vector3f((float)point.x,(float)point.y,(float)point.z));
            api.orient.invoke(root,new Quaternionf().rotateY(-yaw*(float)(Math.PI/180)));
            api.scale.invoke(root,new Vector3f(size));
            api.emit.invoke(value,api.holder);
            ACTIVE.add(new Probe(value,SceneDirector.time()+(key.equals("status/water")?37:key.endsWith("_intro")?28:24)));
            loaded++;
        }catch(Exception | LinkageError ex){
            incompatible=true;
            LoggerFactory.getLogger("douluoui/photon").warn("Photon 扩展不可用，保留内置粒子和预警",ex);
        }
    }
}
