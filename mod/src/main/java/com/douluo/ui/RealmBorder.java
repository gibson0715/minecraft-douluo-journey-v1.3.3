package com.douluo.ui;

import net.minecraft.world.border.WorldBorder;

/**
 * An instance belongs to just one Douluo world. Minecraft installs a
 * WorldBorderSyncer before it reads the overworld's saved properties.
 * The arena coordinates are authored in this independent coordinate space.
 * Keep its full vanilla size and centre through initial load, later lerps
 * and client border packets. Do not share world listeners across sessions.
 */
public final class RealmBorder extends WorldBorder {
    public RealmBorder(){
        super.setCenter(0,0);
        super.setSize(59_999_968.0);
        super.setDamagePerBlock(0);
        super.setWarningBlocks(0);
        super.setWarningTime(0);
    }
    @Override public void setCenter(double x,double z){}
    @Override public void setSize(double size){}
    @Override public void interpolateSize(double from,double to,long millis){}
    @Override public void setDamagePerBlock(double damage){}
    @Override public void setWarningBlocks(int blocks){}
    @Override public void setWarningTime(int seconds){}
    @Override public void setSafeZone(double blocks){}
    @Override public void setMaxRadius(int radius){}
}
