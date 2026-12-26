package com.douluo.ui.client;

/*
 * ACT-03 / 无贴图三维点阵的 Java 17 运行时。每个模型只读入一次。
 * 数据只负责表现。服务端伤害、模型挂点和画面提交由调用者处理。
 */
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Objects;
import static java.lang.Math.*;

public final class SoulPoints {
    public static final int LOW=4096, MEDIUM=8192, HIGH=16384;
    public final int id, count, sourceCount;
    private final float[] points;
    float attribute(int index,int field){return points[index*11+field];}
    private static double wave(double t) { return sin(t); }
    private static double clamp(double a) { return min(1, max(0, a)); }

    @FunctionalInterface
    public interface Sink {
        // 位置使用模型局部坐标。颜色为 0..1，energy 可超过 1，size 为点径系数。
        void point(float x, float y, float z, float red, float green, float blue,
                   float energy, float size, int group);
    }
    public static SoulPoints read(Path file) throws IOException {
        try (InputStream stream=Files.newInputStream(file)) { return read(stream); }
    }
    public static SoulPoints read(InputStream stream) throws IOException {
        return new SoulPoints(stream.readNBytes(17+16*HIGH));
    }
    private SoulPoints(byte[] bytes) throws IOException {
        ByteBuffer in=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);
        if (bytes.length<16 || in.getInt()!=0x31504453) throw new IOException("Expected SDP1");
        id=in.getShort()&65535;
        int stride=in.getShort()&65535;
        count=in.getInt();
        sourceCount=in.getInt();
        if (id<1 || id>20 || stride!=16 || count<1 || count>HIGH || sourceCount<count
             || in.remaining()!=stride*count) throw new IOException("Invalid SDP header or length");
        points=new float[count*11];
        for (int i=0; i<points.length; i+=11) {
            for (int c=0;c<3;c++) points[i+c]=in.getShort()/4096f;
            for (int c=3;c<6;c++) points[i+c]=(in.get()&255)/255f;
            points[i+8]=in.get()&255;
            points[i+6]=(in.getShort()&65535)/4096f;
            points[i+7]=(in.getShort()&65535)/4096f;
            points[i+9]=(in.get()&255)/255f;
            points[i+10]=(in.get()&255)/255f;
        }
    }

    // 真身持续时钟和入退场进度分开。入场 summon 从 0 到 1，退场 fade 从 0 到 1。
    // ticks 允许带渲染插值。limit 由本帧剩余点数和玩家档位共同确定。
    public int draw(double ticks, double summon, double fade, int limit, Sink out) {
        Objects.requireNonNull(out);
        if (!Double.isFinite(ticks)||!Double.isFinite(summon)||!Double.isFinite(fade))
            throw new IllegalArgumentException("Non-finite clock");
        fade=clamp(fade);
        summon=clamp(summon);
        final int total=max(0,min(limit,count));
        if (total==0||fade>=1||summon<=0) return 0;
        final double t=ticks*.131, hide=max(1-summon,fade);
        final double gain=clamp(summon*1.5)*(1-fade)*min(2.45,sqrt((double)sourceCount/total));
        for (int i=0;i<total*11;i+=11) {
            double x=points[i],y=points[i+1],z=points[i+2],b=points[i+6];
            int bone=(int)points[i+8];
            double r=points[i+9],tw=points[i+10],f=tw*8.87+r*13.72,life=wave(t*(1+tw)+f);
            if (bone!=0) {
                if (id==5) {
                    if (bone<=7) {
                        b*=.35;
                        x+=.048*wave(t+bone); y+=.094*wave(t+bone*.81); z+=.13*wave(t+bone*.4);
                    } else {
                        y+=.12*wave(t+x*1.6+bone*.29); z+=.163*wave(1.21*t+x*1.63+bone*.61);
                    }
                }
                // 翅膀、蛇尾、花瓣、塔檐与其余附肢的运动取自演武录。
                if (id == 1) {
                    x += .09*wave(.8*t+y+bone*.94);
                    z += .26*wave(t+bone*.12+y*.89);
                }
                if (id == 3 || id == 17) {
                    if (bone<3) {
                        y += .119*abs(x)*wave(.91*t+.54*abs(x));
                        z += .124*x*wave(t+.46*abs(x));
                    } else if (bone<10) {
                        x += .21*wave(.88*t+bone+y);
                        z += .16*wave(t+x*.62+bone);
                    } else {
                        y += .051*wave(t+bone*.86);
                        x += y*.046*wave(t*.71+bone*.88);
                    }
                }
                if (id == 6 && bone <= 6) {
                    double tier=(bone-1)%3;
                    y += .101*abs(x)*wave(t+.77*tier+.4*abs(x));
                    z += .148*abs(x)*wave(.77*t+.98*tier);
                }
                if (id == 2 || id == 8) {
                    double g=wave(.69*t+x*.93+y*1.1);
                    y += .081*g;
                    x += .063*wave(.76*t+y);
                    z += .138*g;
                    if (bone >= 4 && bone<10)b *= .66+.45*wave(t*4.35+bone*.53);
                    if (bone >= 10)y += .098*wave(t+bone*Math.PI*.42);
                }
                if (id == 4 || id == 9 || id == 16 || id == 19) {
                    if (bone == 1) {
                        double delay=max(0,-x-1.31);
                        y += delay*.147*wave(t-.34*delay);
                        z += delay*.224*wave(t*.9-.37*delay);
                    }
                    if (bone >= 2 && bone<6) {
                        double step=wave(t+bone*Math.PI*.927);
                        x += .189*step*max(0,-y);
                        y += .128*wave(t+1.12+bone*Math.PI*.923)*max(0,-y);
                    }
                    if (bone == 6)y += .054*wave(t-.43);
                    if (bone>6)z += .14*wave(t*1.08+.59*bone)*abs(y);
                }
                if (id == 7) {
                    double h=max(0,y+1.43);
                    x += h*.047*wave(.55*t+.594*bone-.32*h);
                    z += .067*h*wave(.59*t+.26*bone);
                }
                if (id == 10) {
                    double ph=(bone%2 == 1?1:-1)*.157*t,a=x;
                    x=a*cos(ph)-y*sin(ph);
                    y=a*sin(ph)+y*cos(ph);
                    z += .16*wave(t+bone*.51);
                }
                if (id == 14) {
                    double rad=hypot(x,y),v=wave(.72*t+.29*bone);
                    z += .121*rad*v;
                    y += .061*rad*v;
                }
                if (id == 13 || id == 18) {
                    double ph=.113*t,u=x;
                    x=u*cos(ph)-z*sin(ph);
                    z=u*sin(ph)+z*cos(ph);
                    if (bone >= 10)y += .117*wave(t+.38*bone+x*.83);
                    else b *= .83+.23*wave(1.3*t-.69*bone);
                }
                if (id == 11 && bone<10) {
                    double v=wave(t+bone*2.502);
                    y += .147*v*max(0,-y);
                    z += .256*v*max(0,-y);
                    x += .067*v;
                }
                if (id == 12) {
                    double phase1=wave(t+bone*.41-y*.86);
                    if (bone >= 7)y += .114*phase1;
                    else {
                        x += .181*phase1;
                        z += .156*wave(t+x);
                    }
                }
                if (id == 15 || id == 20) {
                    if (bone <= 2) {
                        y += .116*abs(x)*wave(t*1.83+.36*abs(x));
                        z += .174*abs(x)*wave(t*2.05);
                    }
                    if (bone == 5 || bone == 6) {
                        y += .09*wave(t+bone*2.93);
                        x += .062*wave(.87*t+bone);
                        if (bone == 6)b *= .52;
                    }
                }
            }
            x+=.0065*life;
            z+=.012*wave(t*.86+f);
            if (hide>0) {
                double ts=clamp(hide*(.76+tw*.49)), q=f*3.1+t+hide*2;
                x=x*(1-.64*ts)+wave(q)*ts*(1.3+r);
                z=z*(1-ts)+wave(q+Math.PI*.5)*ts*1.63;
                y=y*(1-ts)-ts*(fade>0?1.4-tw*4.2:1.85+tw*.93)+ts*wave(f*3.82)*.69;
            }
            float energy=(float)(b*gain*(.84+.24*life));
            out.point((float)x,(float)y,(float)z,points[i+3],points[i+4],points[i+5],energy,points[i+7],bone);
        }
        return total;
    }
}
