package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;
import net.minecraft.util.math.RotationAxis;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;
import static java.lang.Math.*;

/** The page, its pointer and all actionable regions share a single coordinate space. */
abstract class FolioScreen extends Screen {
    static final int GOLD=0xFFF6D8A1, PAPER=0xFFEBF5F0, DIM=0xFFA2C0C5, GREEN=0xFF84EDD1,
            RED=0xFFFFA494, INK=0xB5061421, LINE=0x7843747C, MUTED=0xFF75929E;
    static final Identifier SEAL=art("seal"), HALO=art("halo"), RING=art("ring"), MIST=art("mist");
    private static final Identifier[] SPIRITS=new Identifier[17];
    static {
        for(int i=1;i<=16;i++) SPIRITS[i]=new Identifier("douluo","textures/gui/wuhun_portrait_"+i+".png");
    }
    private static Identifier art(String name){return new Identifier("douluoui","textures/gui/folio/"+name+".png");}
    final int pw,ph;
    float scale,ox,oy;
    int mx,my;
    long now;
    private record Hit(int x,int y,int w,int h,boolean right,IntConsumer run){
        boolean has(double px,double py){return px>=x && px<x+w && py>=y && py<y+h;}
    }
    private final List<Hit> taps=new ArrayList<>();
    private final byte[] available=new byte[17];
    FolioScreen(String title,int w,int h){
        super(Text.literal(title));pw=w;ph=h;
    }
    @Override public boolean shouldPause(){return false;}
    @Override protected void init(){
        java.util.Arrays.fill(available,(byte)0);
        scale=min(1.55f,min(max(1,width-10)/(float)pw,max(1,height-10)/(float)ph));
        ox=(width-pw*scale)/2;oy=(height-ph*scale)/2;
        taps.clear();
    }
    double lx(double x){return (x-ox)/scale;}
    double ly(double y){return (y-oy)/scale;}
    int score(String key){return ScoreUtil.get(client,"dl_"+key);}
    void start(DrawContext d,int x,int y){start(d,x,y,true);}
    void start(DrawContext d,int x,int y,boolean full){
        now=Util.getMeasuringTimeMs();
        double px=client.mouse.getX()*width/max(1,client.getWindow().getWidth());
        double py=client.mouse.getY()*height/max(1,client.getWindow().getHeight());
        mx=(int)floor(lx((int)px==x?px:x));my=(int)floor(ly((int)py==y?py:y));
        taps.clear();
        if(full)d.fillGradient(0,0,width,height,0x96020812,0xC106111B);
        var m=d.getMatrices();m.push();m.translate(ox,oy,0);m.scale(scale,scale,1);
        if(full)frame(d,0,0,pw,ph);
    }
    void frame(DrawContext d,int x,int y,int w,int h){
        d.fill(x-1,y+3,x+w+2,y+h+3,0x5C000408);
        d.fillGradient(x,y,x+w,y+h,0xF311303E,0xF5061423);
        image(d,MIST,x,y,w,h);
        d.drawBorder(x,y,w,h,0xD6B79B6A);
        d.drawBorder(x+3,y+3,w-6,h-6,0x7746787A);
        for(int a=-1;a<=1;a+=2)for(int b=-1;b<=1;b+=2){
            int i=x+(a==1?3:w-4),j=y+(b==1?3:h-4);
            d.fill(i,j,i+a*23,j+1,GOLD);d.fill(i,j,i+1,j+b*13,GOLD);
            gem(d,i,j,3,GOLD);gem(d,i+a*26,j,1,GOLD);
        }
    }
    void finish(DrawContext d){d.getMatrices().pop();}
    void header(DrawContext d,String title,String sub){
        gem(d,20,21,5,GOLD);gem(d,20,21,3,0x164052);gem(d,20,21,1,GREEN);
        txt(d,title,32,15,GOLD,1.33f,false);
        int x=41+(int)ceil(textRenderer.getWidth(title)*1.33);
        fit(d,sub,x,18,pw-x-74,DIM);
        button(d,pw-61,11,47,20,"Esc  ×",false,this::close);
        d.fill(15,37,pw-15,38,LINE);
        d.fill(15,37,x-6,38,0xDFCFB580);
    }
    void section(DrawContext d,String title,int x,int y,int w){
        gem(d,x+2,y+4,2,GREEN);
        label(d,title,x+10,y,GOLD);
        int end=x+18+textRenderer.getWidth(title);
        if(end<x+w)d.fill(end,y+4,x+w,y+5,LINE);
    }
    void meter(DrawContext d,int x,int y,int w,int v,int limit,int color){
        int l=limit<=0?0:round(w*min(1f,max(0,v)/(float)limit));
        d.fill(x,y,x+w,y+4,0xCE03121B);
        if(l>0){
            d.fillGradient(x,y,x+l,y+4,color,0x90527780);
            d.fill(x+l-1,y-1,x+l+1,y+5,0xFFF4EEE0);
        }
    }
    void image(DrawContext d,Identifier texture,int x,int y,int w,int h){
        RenderSystem.enableBlend();
        d.drawTexture(texture,x,y,0,0,w,h,w,h);
        RenderSystem.disableBlend();
    }
    void orbit(DrawContext d,Identifier texture,int cx,int cy,int diameter,float degrees,int tint){
        var m=d.getMatrices();m.push();m.translate(cx,cy,0);
        m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(degrees));
        d.setShaderColor((tint>>16&255)/255f,(tint>>8&255)/255f,(tint&255)/255f,1);
        image(d,texture,-diameter/2,-diameter/2,diameter,diameter);
        d.setShaderColor(1,1,1,1);m.pop();
    }
    float rotation(){return (now%54000)/150f;}
    void portrait(DrawContext d,int id,int x,int y,int size){
        if(id>=1 && id<=16 && available[id]==0)
            available[id]=(byte)(client.getResourceManager().getResource(SPIRITS[id]).isPresent()?1:-1);
        if(id<1 || id>16 || available[id]<0){
            orbit(d,SEAL,x+size/2,y+size/2,size,rotation(),0xFFFFFF);return;
        }
        d.fillGradient(x,y,x+size,y+size,0x9D061524,0x85276565);
        image(d,SPIRITS[id],x,y,size,size);
        d.drawBorder(x-1,y-1,size+2,size+2,0xB1D1B27F);
    }
    void border(DrawContext d,int x,int y,int w,int h,int color){d.drawBorder(x,y,w,h,color);}
    void gem(DrawContext d,int x,int y,int r,int color){
        for(int j=-r;j<=r;j++){
            int w=r-abs(j);d.fill(x-w,y+j,x+w+1,y+j+1,0xff000000|color);
        }
    }
    void label(DrawContext d,String s,int x,int y,int color){
        d.drawText(textRenderer,s,x,y,0xff000000|color,false);
    }
    void txt(DrawContext d,String s,int x,int y,int color,float size,boolean middle){
        var m=d.getMatrices();m.push();m.translate(x,y,0);m.scale(size,size,1);
        label(d,s,middle?-textRenderer.getWidth(s)/2:0,0,color);
        m.pop();
    }
    void centered(DrawContext d,String s,int x,int y,int color){txt(d,s,x,y,color,1,true);}
    void fit(DrawContext d,String s,int x,int y,int w,int color){fit(d,s,x,y,w,color,1,false);}
    void fit(DrawContext d,String s,int x,int y,int w,int color,float size,boolean middle){
        if(w<=0 || s.isEmpty())return;
        txt(d,s,x,y,color,min(size,w/(float)max(1,textRenderer.getWidth(s))),middle);
    }
    int paragraph(DrawContext d,String s,int x,int y,int w,int color,int lines){
        int n=0;
        for(var l:textRenderer.wrapLines(Text.literal(s),w)){
            if(n>=lines)break;
            d.drawText(textRenderer,l,x,y+14*n++,0xff000000|color,false);
        }
        return n;
    }
    void clearHits(){taps.clear();}
    boolean over(int x,int y,int w,int h){return mx>=x && mx<x+w && my>=y && my<y+h;}
    void click(int x,int y,int w,int h,Runnable fn){
        if(fn!=null)taps.add(new Hit(x,y,w,h,false,b->fn.run()));
    }
    void both(int x,int y,int w,int h,IntConsumer fn){taps.add(new Hit(x,y,w,h,true,fn));}
    void button(DrawContext d,int x,int y,int w,int h,String s,boolean selected,Runnable fn){
        boolean hot=fn!=null && over(x,y,w,h);
        int c=fn==null?MUTED:hot?PAPER:selected?GOLD:0xC6DFE0;
        d.fillGradient(x,y,x+w,y+h,fn==null?0x36162B34:hot?0xE8387778:selected?0xDF24575D:0xAE163742,
                hot?0xF520494F:selected?0xDF133641:0x7A071A26);
        if(hot || selected){
            d.drawBorder(x,y,w,h,hot?GREEN:0xC5DABA7A);
            if(w>40)gem(d,x+4,y+h/2,2,hot?GREEN:GOLD);
        }else d.fill(x,y+h-1,x+w,y+h,LINE);
        fit(d,s,x+w/2,y+(h-8)/2-(hot?1:0),w-(w>40?14:6),c,1,true);
        click(x,y,w,h,fn);
    }
    void tab(DrawContext d,int x,int y,int w,String name,boolean active,Runnable choose){
        boolean hot=over(x,y,w,21);
        if(hot || active){
            d.fillGradient(x,y,x+w,y+21,0x05246169,hot?0xAC42807A:0x76377774);
            d.fill(x+2,y+20,x+w-2,y+21,hot?GREEN:GOLD);
            gem(d,x+w/2,y+20,2,hot?GREEN:GOLD);
        }
        fit(d,name,x+w/2,y+6,w-6,hot?PAPER:active?GOLD:DIM,1,true);
        click(x,y,w,21,choose);
    }
    void pager(DrawContext d,int x,int y,int page,int count,IntConsumer change){
        button(d,x,y,30,20,"<",false,page<=0?null:()->change.accept(page-1));
        fit(d,(page+1)+" / "+count,x+58,y+6,50,GOLD,1,true);
        button(d,x+86,y,30,20,">",false,page>=count-1?null:()->change.accept(page+1));
    }
    protected boolean overControl(double x,double y,int button){
        for(Hit hit:taps)if((button==0 || button==1 && hit.right) && hit.has(lx(x),ly(y)))return true;
        return false;
    }
    @Override public boolean mouseClicked(double x,double y,int n){
        if(n==0 || n==1){
            for(int i=taps.size()-1;i>=0;i--){
                Hit hit=taps.get(i);
                if((n==0 || hit.right) && hit.has(lx(x),ly(y))){
                    taps.clear();
                    if(client.player!=null)client.player.playSound(SoundEvents.UI_BUTTON_CLICK.value(),.28f,1.21f);
                    hit.run.accept(n);return true;
                }
            }
            return true;
        }
        return super.mouseClicked(x,y,n);
    }
}
