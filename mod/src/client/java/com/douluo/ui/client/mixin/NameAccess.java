package com.douluo.ui.client.mixin;

import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.text.Text;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(EntityRenderer.class)
public interface NameAccess {
    @Invoker("hasLabel") boolean douluo$canName(Entity e);
    @Invoker("renderLabelIfPresent") void douluo$label(Entity e,Text name,MatrixStack stack,VertexConsumerProvider buffers,int light);
}
