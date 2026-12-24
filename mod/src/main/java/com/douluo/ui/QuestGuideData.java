package com.douluo.ui;

import net.minecraft.network.PacketByteBuf;

/**
 * v37 任务指引：服务端生成、客户端左上角小地图下方展示的“当前唯一指引”。
 * 仅包含展示所需字段，状态机见 {@link QuestGuideManager}，渲染见客户端 QuestGuideHud。
 */
public final class QuestGuideData {
    public final String title;
    public final String objective;
    public final String location;
    public final String dimension;
    public final String progress;
    public final int x;
    public final int y;
    public final int z;
    public final boolean hasTarget;
    public final int accent;

    public QuestGuideData(String title, String objective, String location, String dimension, String progress,
                          int x, int y, int z, boolean hasTarget, int accent) {
        this.title = title == null ? "" : title;
        this.objective = objective == null ? "" : objective;
        this.location = location == null ? "" : location;
        this.dimension = dimension == null ? "" : dimension;
        this.progress = progress == null ? "" : progress;
        this.x = x;
        this.y = y;
        this.z = z;
        this.hasTarget = hasTarget;
        this.accent = accent;
    }

    public void write(PacketByteBuf buf) {
        buf.writeString(title, 128);
        buf.writeString(objective, 256);
        buf.writeString(location, 128);
        buf.writeString(dimension, 128);
        buf.writeString(progress, 128);
        buf.writeInt(x);
        buf.writeInt(y);
        buf.writeInt(z);
        buf.writeBoolean(hasTarget);
        buf.writeInt(accent);
    }

    public static QuestGuideData read(PacketByteBuf buf) {
        String title = buf.readString(128);
        String objective = buf.readString(256);
        String location = buf.readString(128);
        String dimension = buf.readString(128);
        String progress = buf.readString(128);
        int x = buf.readInt();
        int y = buf.readInt();
        int z = buf.readInt();
        boolean hasTarget = buf.readBoolean();
        int accent = buf.readInt();
        return new QuestGuideData(title, objective, location, dimension, progress, x, y, z, hasTarget, accent);
    }

    /** 差分缓存签名：任意展示字段或目标变化才重新下发。 */
    public String signature() {
        return title + '\u0001' + objective + '\u0001' + location + '\u0001' + dimension + '\u0001' + progress
                + '\u0001' + x + ',' + y + ',' + z + '\u0001' + hasTarget + '\u0001' + accent;
    }
}