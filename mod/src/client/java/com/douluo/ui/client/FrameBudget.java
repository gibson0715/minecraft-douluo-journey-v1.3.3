package com.douluo.ui.client;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import java.util.Locale;

/** A single allowance for the whole screen, never a full budget per nearby player. */
final class FrameBudget {
    static final int[] LIMIT={1850,3400,5900,9100,13200};
    static int tier=2,high=2;
    static double frame=16,work;
    static int lastUsed;
    private static int systemMiB=-1;
    private static boolean osReading=true;
    private static int commitMiB=-1;
    private static boolean windows=System.getProperty("os.name","").startsWith("Windows");
    private static long nextRead;
    // Minecraft already carries JNA. Keep the Windows type in a lazy class so other platforms need no kernel32.
    private static final class WinMemory {
        static final com.sun.jna.platform.win32.WinBase.MEMORYSTATUSEX status=
                new com.sun.jna.platform.win32.WinBase.MEMORYSTATUSEX();
        static int freeCommit(){
            if(!com.sun.jna.platform.win32.Kernel32.INSTANCE.GlobalMemoryStatusEx(status))return -1;
            return (int)Math.min(Integer.MAX_VALUE,status.ullAvailPageFile.longValue()>>>20);
        }
    }
    static boolean canPrepare(){
        pressure();
        Runtime rt=Runtime.getRuntime();
        return (systemMiB<0 || systemMiB>=1900) && (commitMiB<0 || commitMiB>=4608)
                && rt.maxMemory()-rt.totalMemory()+rt.freeMemory()>208*1024*1024L;
    }
    static boolean pressured(){
        return systemMiB>=0 && systemMiB<1152 || commitMiB>=0 && commitMiB<3328;
    }
    static boolean critical(){
        return systemMiB>=0 && systemMiB<768 || commitMiB>=0 && commitMiB<2048;
    }
    private static void pressure(){
        if(windows){
            try{commitMiB=WinMemory.freeCommit();}
            catch(LinkageError | RuntimeException ignored){commitMiB=-1;windows=false;}
        }
        if(!osReading)return;
        try{
            var os=java.lang.management.ManagementFactory.getOperatingSystemMXBean();
            if(os instanceof com.sun.management.OperatingSystemMXBean bean){
                long free=bean.getFreeMemorySize();
                if(free>=0)systemMiB=(int)Math.min(Integer.MAX_VALUE,free>>20);
            }else osReading=false;
        }catch(LinkageError|RuntimeException ignored){osReading=false;}
    }
    private static long previous,begin;
    private static int good,bad,frames,shaders,longGaps;
    private static java.lang.reflect.Method irisGet,irisOn;
    static void reset(){previous=0;good=bad=longGaps=0;frame=16;work=0;lastUsed=0;tier=2;frames=0;nextRead=0;}
    static boolean iris(){
        if(!FabricLoader.getInstance().isModLoaded("iris"))return false;
        try{
            if(irisGet==null){
                Class<?> c=Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                irisGet=c.getMethod("getInstance");irisOn=c.getMethod("isShaderPackInUse");
            }
            return Boolean.TRUE.equals(irisOn.invoke(irisGet.invoke(null)));
        }catch(ReflectiveOperationException | RuntimeException | LinkageError e){return true;}
    }
    static int start(MinecraftClient client){
        long t=System.nanoTime();
        if(frames%180==0){
            shaders=iris()?1:0;
        }
        frames++;
        if(nextRead==0 || t>=nextRead){
            pressure();
            nextRead=t+350_000_000L;
            if(pressured()){
                MotionClip.trim();
                PhotonLayer.trim();
            }
        }
        double gap=previous==0?0:(t-previous)*1.e-6;
        previous=t;begin=t;
        var o=SceneOptions.current;var w=client.getWindow();
        long pixels=(long)w.getFramebufferWidth()*w.getFramebufferHeight();
        high=(o.quality==0?1:o.quality==1?3:4);
        if(shaders==1 || pixels>3300000)high=Math.min(high,3);
        if(shaders==1 && pixels>3300000)high=Math.min(high,2);
        if(systemMiB>=0){
            int safe=systemMiB<1152?0:systemMiB<1536?1:systemMiB<1940?2:systemMiB<2450?3:4;
            high=Math.min(high,safe);
        }
        if(commitMiB>=0)high=Math.min(high,commitMiB<3328?0:commitMiB<4096?1:commitMiB<5376?2:commitMiB<6656?3:4);
        Runtime rt=Runtime.getRuntime();
        if(rt.maxMemory()-rt.totalMemory()+rt.freeMemory()<144*1024*1024L)high=Math.min(high,1);
        if(client.currentScreen!=null || !client.isWindowFocused())
            high=Math.min(high,1);
        // Exclude the first frame after a pause or focus change, but not repeated stalls in combat.
        boolean playing=client.isWindowFocused() && !client.isPaused() && client.currentScreen==null;
        if(!playing || gap<320)longGaps=0;
        else {
            double stalled=Math.min(2000.,gap);
            if(++longGaps>=2){
                frame=stalled;
                tier=good=bad=0;
            }else{
                frame+=.069*(stalled-frame);
                good=0;
                bad+=5;
            }
        }
        if(gap>1 && gap<320 && !client.isPaused()){
            frame+=.069*(gap-frame);
            if(frame>20.2 || work>3.45 || gap>52){
                good=0;bad+=gap>52?5:1;
                if(bad>=11){tier=Math.max(0,tier-1);bad=0;}
            }else if(frame<18.2 && work<2.05 && gap<25){
                // A frame limiter at 60 Hz regularly produces 17–18 ms frames. Accumulate
                // headroom across that jitter but never bank an upgrade while clamped.
                bad=0;
                if(tier>=high)good=0;
                else if(++good>=150){tier++;good=0;}
            }else{good=Math.max(0,good-2);bad=Math.max(0,bad-1);}
        }
        tier=Math.min(tier,high);
        return cap();
    }
    private static int cap(){return critical()?1100:LIMIT[tier];}
    static void finish(int remaining){
        lastUsed=cap()-remaining;
        double elapsed=(System.nanoTime()-begin)*.000001;
        work+=.103*(Math.min(45,elapsed)-work);
    }
    static boolean refraction(){return tier>=2 && (shaders==0 || tier>=3 || frame<18.8 && work<1.9) && SceneOptions.current.heat;}
    static boolean oneHeroLayer(){
        if(tier!=1 || SceneOptions.current.quality==0 || systemMiB<1750 ||
                commitMiB>=0 && commitMiB<4200 || work>=1.6 || frame>=18.7)return false;
        var client=MinecraftClient.getInstance();
        if(client.currentScreen!=null || !client.isWindowFocused())return false;
        Runtime rt=Runtime.getRuntime();
        return rt.maxMemory()-rt.totalMemory()+rt.freeMemory()>190*1024*1024L;
    }
    static boolean withShaderPack(){return shaders!=0;}
    static boolean full(){return tier>1;}
    static int extras(){return tier==0?1:tier+1;}
    static String status(){return String.format(Locale.ROOT,
            "演出档 %d/%d    粒子 %d/%d    帧 %.1f ms    演出提交 %.2f ms    折射 %s",
            tier+1,high+1,lastUsed,cap(),frame,work,refraction()?"开":"关")+"  内存余量 "+(systemMiB<0?"未知":systemMiB+" MiB")+"  提交余量 "+(commitMiB<0?"—":commitMiB+" MiB")+"  Photon "+PhotonLayer.status()+"  折射帧 "+VeilBatch.copies();}
    private FrameBudget(){}
}
