package com.douluo.ui.client;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.gl.Framebuffer;
import org.slf4j.LoggerFactory;

/** Photon 1.1.17 shares the colour attachment between two framebuffers. During a
 * rebuild the old translucent buffer must not free the owner's texture a second
 * time after its GL name has already been reused for the new colour texture.
 * This callback never allocates GL objects or runs on the per-particle path. */
public final class PhotonTargetGuard {
    private static boolean enabled=FabricLoader.getInstance().getModContainer("photon")
            .map(m->"1.1.17".equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    static int detachments;
    private PhotonTargetGuard(){}
    public static void detachBorrowedAttachment(){
        if(!enabled)return;
        try{
            var type=Class.forName("com.lowdragmc.photon.client.postprocessing.BloomEffect");
            var solid=type.getDeclaredField("INPUT");
            var glass=type.getDeclaredField("TRANSLUCENT_INPUT");
            solid.setAccessible(true);glass.setAccessible(true);
            if(solid.get(null) instanceof Framebuffer first && glass.get(null) instanceof Framebuffer next
                    && first!=next && first.getColorAttachment()>0 && first.getColorAttachment()==next.getColorAttachment()){
                // The setter changes only the reference. The other reset method frees it.
                next.getClass().getMethod("setColorTexture",int.class).invoke(next,-1);
                detachments++;
            }
        }catch(ReflectiveOperationException | RuntimeException | LinkageError ex){
            enabled=false;
            LoggerFactory.getLogger("douluoui/photon").warn("跳过当前版本不支持的发光缓冲兼容处理",ex);
        }
    }
}
