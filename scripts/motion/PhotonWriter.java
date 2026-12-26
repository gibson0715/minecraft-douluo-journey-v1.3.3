package com.douluo.ui.workshop;

import com.google.gson.Gson;
import com.lowdragmc.photon.client.fx.FX;
import com.lowdragmc.photon.client.gameobject.emitter.data.*;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.Constant;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.RandomConstant;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.NumberFunction3;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.color.Color;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.curve.*;
import com.lowdragmc.photon.client.gameobject.emitter.data.shape.*;
import com.lowdragmc.photon.client.gameobject.emitter.data.material.CustomShaderMaterial;
import com.lowdragmc.photon.client.gameobject.emitter.particle.*;
import com.lowdragmc.photon.gui.editor.FXProject;
import net.minecraft.nbt.*;
import net.minecraft.util.Identifier;
import java.util.*;
import java.nio.file.*;
import java.io.IOException;

/** Authoring build only. Call from a running Creative development client after resource reload. */
public final class PhotonWriter {
    public record Layer(String label,String material,String shape,String facing,int delay,int life,int count,
                        float spread,float speed,float size,float stretch,float spin,float turn,
                        float lift,float roll,int color,float x,float y,float z,String envelope){}
    public record Recipe(String key,String label,List<Layer> layers){}
    private static List<Recipe> entries;
    private static int count,emitters;
    private static FXProject prototype;
    private static final Map<String,CustomShaderMaterial> shaders=new HashMap<>();

    private static Curve envelope(String style){
        var curve=new Curve();
        curve.setMin(0);curve.setMax(1);curve.setLower(0);curve.setUpper(1);
        var seq=switch(style){
            case "swell" -> new ECBCurves(0,.03f,.11f,.04f,.48f,1,.74f,.97f, .74f,.97f,.9f,1,1,.01f,1,0);
            case "ring" -> new ECBCurves(0,.05f,.12f,.68f,.33f,.76f,1,.98f);
            case "pulse" -> new ECBCurves(0,.04f,.02f,1,.07f,1,.17f,1, .17f,1,.26f,.85f,.68f,0,1,0);
            case "crack" -> new ECBCurves(0,1,.13f,.29f,.64f,.44f,1,0);
            default -> new ECBCurves(0,.92f,.29f,1,.64f,.025f,1,0);
        };
        curve.setCurves(seq);return curve;
    }
    private static CustomShaderMaterial material(String name) {
        return shaders.computeIfAbsent(name,key->{
            var result=new CustomShaderMaterial(new Identifier("photon","douluo/ph_"+key));
            if(result.isCompiledError())throw new IllegalStateException("Shader unavailable "+key);
            return result;
        });
    }
    private static ParticleEmitter layer(Layer s){
        var e=new ParticleEmitter(); e.setName(s.label);
        ParticleConfig a=e.config;
        a.setDuration(2);a.setLooping(false);a.setStartDelay(new Constant(s.delay));
        a.setMaxParticles(s.count);a.setSimulationSpace(ParticleConfig.Space.Local);
        a.setParallelUpdate(false);a.setParallelRendering(false);
        a.setStartLifetime(new Constant(s.life));
        a.setStartSpeed(new Constant(s.speed));
        a.setStartColor(new Color(s.color));
        a.setStartSize(new NumberFunction3(s.size*s.stretch,s.size,s.size));
        a.setStartRotation(new NumberFunction3(new Constant(0),new Constant(0),s.count==1?
                new Constant(s.roll):new RandomConstant(s.roll-65,s.roll+65,true)));
        a.emission.setEmissionRate(new Constant(0));
        var burst=new EmissionSetting.Burst();
        burst.time=0;burst.interval=1;burst.probability=1;burst.cycles=1;burst.setCount(new Constant(s.count));
        a.emission.setBursts(new ArrayList<>(List.of(burst)));
        if(s.shape.equals("sphere")){
            Sphere sphere=new Sphere();sphere.setRadius(s.spread);sphere.setRadiusThickness(.13f);sphere.setArc(360);
            a.shape.setShape(sphere);
        }else if(s.shape.equals("circle")){
            Circle circle=new Circle();circle.setRadius(s.spread);circle.setRadiusThickness(.02f);circle.setArc(360);
            a.shape.setShape(circle);
        }else a.shape.setShape(new Dot());
        a.shape.setPosition(new NumberFunction3(s.x,s.y,s.z));
        a.shape.setScale(new NumberFunction3(1f,1f,1f));
        a.velocityOverLifetime.setEnable(s.turn!=0 || s.lift!=0);
        a.velocityOverLifetime.setLinear(new NumberFunction3(0,s.lift,0));
        a.velocityOverLifetime.setOrbitalMode(VelocityOverLifetimeSetting.OrbitalMode.AngularVelocity);
        a.velocityOverLifetime.setOrbital(new NumberFunction3(0,s.turn,0));
        a.rotationOverLifetime.setEnable(s.spin!=0);a.rotationOverLifetime.setRoll(new Constant(s.spin));
        Curve curve=envelope(s.envelope);
        a.sizeOverLifetime.setEnable(true);a.sizeOverLifetime.setSize(new NumberFunction3(curve,curve,curve));
        a.renderer.setRenderMode(switch(s.facing){
            case "ground"->RendererSetting.Particle.Mode.Horizontal;
            case "wall"->RendererSetting.Particle.Mode.Vertical;
            default->RendererSetting.Particle.Mode.Billboard;
        });
        a.material.setCull(false);a.material.setDepthTest(true);a.material.setDepthMask(false);
        a.material.setMaterial(material(s.material).copy());
        return e;
    }
    private static void export(Recipe def,Path directory)throws Exception{
        var project=prototype.newEmptyProject();
        var list=project.getFx().getMainFX().objects();
        for(var item:def.layers)list.add(layer(item));
        String suffix=project.getSuffix();
        Path src=directory.resolve("author").resolve(def.key+(suffix.startsWith(".")?suffix:"."+suffix));
        Path out=directory.resolve("fx").resolve(def.key+".fx");
        Files.createDirectories(src.getParent()); Files.createDirectories(out.getParent());
        project.saveProject(src.toFile());
        var restored=prototype.loadProject(src.toFile());
        if(!(restored instanceof FXProject p) || p.getFx().getMainFX().objects().size()!=def.layers.size())
            throw new IOException(def.key+" project round trip");
        var tag=new NbtCompound();
        tag.put("fx",p.getFx().serializeNBT());
        tag.putInt("_version",FXProject.VERSION);
        NbtIo.writeCompressed(tag,out.toFile());
        FX verified=new FX();
        verified.deserializeNBT(NbtIo.readCompressed(out.toFile()).getCompound("fx"));
        if(verified.getMainFX().objects().size()!=def.layers.size())throw new IOException(def.key+" exported count");
        int n=0;
        for(var node:verified.getMainFX().objects()){
            var control=def.layers.get(n++);
            if(!(node instanceof ParticleEmitter emitter) || !node.getName().equals(control.label) ||
                emitter.config.getMaxParticles()!=control.count || emitter.config.isLooping() ||
                !(emitter.config.material.getMaterial() instanceof CustomShaderMaterial cm) ||
                !cm.shader.equals(new Identifier("photon","douluo/ph_"+control.material)))
                throw new IOException(def.key+" emitter round trip "+control.label+" -> "+node.getName());
        }
        count++;emitters+=list.size();
        if(count==1 || count%50==0)log(count+" "+src+" mats="+shaders.size()+" emitters="+emitters);
    }
    private static void log(String message){System.out.println("PHOTON-QA "+message);}
    /** Yield after a small batch so editing, input and the render loop stay responsive. */
    public static boolean pulse()throws Exception{
        Path directory=Path.of("photon-export");
        if(entries==null){
            prototype=new FXProject();
            entries=List.of(new Gson().fromJson(Files.readString(directory.resolve("layers.json")),Recipe[].class));
            log("prepare "+entries.size()+" projects, extension="+prototype.getSuffix());
        }
        long t=System.nanoTime();
        do{
            if(count>=entries.size()){
                log("COMPLETE "+count+" projects "+emitters+" emitters "+shaders.size()+" materials");
                return true;
            }
            export(entries.get(count),directory);
        }while(System.nanoTime()-t<14500000);
        return false;
    }
    private PhotonWriter(){}
}