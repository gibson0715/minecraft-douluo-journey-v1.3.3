package com.douluo.ui.client;

import net.minecraft.client.render.Camera;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.client.world.ClientWorld;

/** Values shared by the native world pass and the post-composite pass for shader packs. */
record SceneFrame(ClientWorld world,MatrixStack matrixStack,Camera camera,float tickDelta) {}
