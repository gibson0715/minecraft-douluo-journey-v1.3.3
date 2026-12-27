package com.douluo.ui.client;

import net.minecraft.util.math.Vec3d;

import static com.douluo.ui.client.SpiritSurfaces.Cue;
import static com.douluo.ui.client.SurfaceReactions.*;
import static com.douluo.ui.client.CelestialStage.ramp;
import static java.lang.Math.*;

/**
 * Shallow contact relief. Build the anchors once, from the same exposed faces
 * as the floor shader. The owner of the stamp owns its complete lifetime.
 * This pass never emits particles, places blocks or performs another raycast.
 */
final class ContactSculpt {
    // Stable part numbers from scripts/motion/celestials/contacts.py.
    private static final int STEAM=0, SURF=1, ARC=2, ROCK=3, BARK=4, RIME=5,
            FLARE=6, SHOOTS=7, BLOOM=8, GOLD=9, SHEAR=10, VENOM=11, PRISM=12, SNARE=13;
    private static final int[] SPAN={25,14,10,14,17,19,23,25,25,23,12,22,21,18};
    private static final int[] TINT={0xB6E6FF,0x32B4F6,0x3791FF,0xB99F86,0xC79860,0x89DDFF,
            0xFF5D13,0x3FB6FF,0xFF79AF,0xFFBB33,0x70CAFF,0x60D334,0x86CEFF,0x864DE3};
    private static final double[] OPACITY={.703,.832,.913,.956,.921,.913,.884,.963,
            .953,.933,.897,.827,.853,.774};

    private record Mark(int tile,int part,Vec3d origin,double yaw,double pitch,double roll,
                        double scale,double start,double span,double gain,int tint){}
    record Plan(Mark main,Mark border,Mark accent){
        boolean active(double age){
            return age>=0 && (age<main.start+main.span ||
                    border!=null && age<border.start+border.span ||
                    accent!=null && age<accent.start+accent.span);
        }
    }

    private static int nativePart(Cue c){
        if(c.key.equals("status/quench"))return STEAM;
        int s=c.slot;
        return switch(c.weapon){
            case 1->ROCK;
            case 2->ARC;
            case 3->FLARE;
            case 4->s==4 || s==9 || s==10?ROCK:SHEAR;
            case 5->SHEAR;
            case 6->SHEAR;
            case 7->s==7?SURF:SHOOTS;
            case 8->s==8?RIME:VENOM;
            case 9->s==1 || s==3 || s==9 || s==10?SHEAR:SNARE;
            case 10->s==1?SHEAR:s==5?RIME:GOLD;
            case 11->s==2 || s==5?VENOM:SNARE;
            case 12->SNARE;
            case 13->PRISM;
            case 14->s==6?SURF:BLOOM;
            case 15->s==7 || s==9 || s==10?PRISM:STEAM;
            case 16->s==3 || s==8?ROCK:SHEAR;
            default->switch(c.kind){
                case SpiritSurfaces.SEA->SURF;
                case SpiritSurfaces.FIRE->FLARE;
                case SpiritSurfaces.FROST->RIME;
                case SpiritSurfaces.EARTH->ROCK;
                case SpiritSurfaces.SLASH,SpiritSurfaces.FANG->SHEAR;
                case SpiritSurfaces.VENOM->VENOM;
                case SpiritSurfaces.STORM->ARC;
                case SpiritSurfaces.WEB->SNARE;
                case SpiritSurfaces.PETALS->BLOOM;
                default->PRISM;
            };
        };
    }

    // The substrate reacts first. A second piece, if appropriate, is seated
    // on the same tile and uses the same contact time (e.g. foam under steam).
    private static int response(int nativeId,int surface){
        return switch(surface){
            case WATER->switch(nativeId){
                case FLARE->STEAM;
                case ARC,VENOM,RIME,STEAM,SNARE,PRISM->nativeId;
                default->SURF;
            };
            case LAVA->nativeId==RIME || nativeId==SURF || nativeId==STEAM?STEAM:FLARE;
            case ICE->nativeId==FLARE?STEAM:nativeId==ARC?ARC:RIME;
            case METAL->nativeId==ROCK?SHEAR:nativeId;
            case WOOD,SOIL->nativeId==ROCK?BARK:nativeId;
            default->nativeId;
        };
    }
    private static int complement(int nativeId,int surface,int main){
        if(surface==WATER){
            if(main!=SURF)return SURF;
            return nativeId!=ROCK && nativeId!=SURF?nativeId:-1;
        }
        if(surface==LAVA)return main==FLARE?ROCK:main==STEAM?SURF:-1;
        if(surface==ICE){
            if(main!=RIME)return RIME;
            return nativeId!=RIME && nativeId!=ROCK?nativeId:-1;
        }
        if(surface==METAL && nativeId==ARC)return SHEAR;
        if((surface==WOOD || surface==SOIL) && (main==SHEAR || main==FLARE))return BARK;
        if(surface==SAND && (main==SHEAR || main==ARC))return ROCK;
        return -1;
    }
    private static int affinity(int medium){
        return switch(medium){
            case WATER->6;
            case LAVA->5;
            case ICE->4;
            case METAL->3;
            case WOOD,SOIL->2;
            default->1;
        };
    }

    // Choose only inset points, never the missing section of a stair tread.
    private static double inset(double x,double lo,double hi,double pad){
        return min(hi-pad,max(lo+pad,x));
    }
    private static Mark pin(Cue c,Patch patch,int tile,int part,int seed,double radius,
                            double offset,double gain,int remaining,boolean side){
        Tile v=patch.tiles[tile];
        double xSize=v.x1()-v.x0(),zSize=v.z1()-v.z0();
        double pad=min(.458,min(radius*.351,.463*min(xSize,zSize)));
        double x=inset(c.end.x,v.x0(),v.x1(),pad);
        double z=inset(c.end.z,v.z0(),v.z1(),pad);
        double reach=min(pad,radius-hypot(x-c.end.x,z-c.end.z));
        if(reach<.136)return null;
        double yaw=-toRadians(c.yaw);
        double course=atan2(x-c.end.x,z-c.end.z);
        if(side && part!=SHEAR && part!=ARC)yaw=course;
        if(part==SHEAR && c.weapon==5){
            if(c.slot==1 || c.slot==8)yaw+=1.227;
            if(c.slot==9)yaw+=side?-.319:.319;
        }else if(part!=SHEAR && part!=SURF){
            // A deterministic bank for this tile; never sample by frame time.
            yaw+=(((seed*13+tile*3)&15)-7.5)*.074;
        }
        if(part==SURF && c.weapon==5)yaw+=PI*.5;
        int i=4*tile;
        float[] h=patch.slope;
        double tx=(x-v.x0())/xSize,tz=(z-v.z0())/zSize;
        double left=h[i]*(1-tz)+h[i+3]*tz,right=h[i+1]*(1-tz)+h[i+2]*tz;
        double y=v.y()+left*(1-tx)+right*tx;
        double dx=(right-left)/xSize;
        double dz=((h[i+3]-h[i])*(1-tx)+(h[i+2]-h[i+1])*tx)/zSize;
        double pitch=-atan(dx*sin(yaw)+dz*cos(yaw));
        double roll=atan(dx*cos(yaw)-dz*sin(yaw));
        // The mesh envelope includes the animated tip and delayed dissolution.
        // Leave extra room for its horizontal projection on sloping water.
        double scale=min(1.,reach/(.469+.86*hypot(pitch,roll)));
        if(scale<.257)return null;
        if(v.medium()==SAND && part==ROCK)scale*=.723;
        double span=min(remaining-offset,SPAN[part]);
        if(span<3)return null;
        int hue=switch(part){
            case STEAM->c.weapon==15?c.rgb:TINT[part];
            case PRISM,SHEAR,SNARE,BLOOM->c.rgb;
            case VENOM->c.weapon==8 && c.slot==7?0xB968FF:TINT[part];
            default->TINT[part];
        };
        return new Mark(tile,part,new Vec3d(x,y,z),yaw,pitch,roll,scale,offset,span,gain,hue);
    }

    static Plan plan(Cue c,Patch patch,double radius,int ticks,int seed,boolean basic){
        if((FrameBudget.tier==0 && c.kind!=SpiritSurfaces.FIRE && c.kind!=SpiritSurfaces.FROST && c.kind!=SpiritSurfaces.SEA &&
                c.kind!=SpiritSurfaces.STORM) || FrameBudget.critical() || radius<.417 ||
                basic && (!c.hero || FrameBudget.tier<=1))return null;
        int profile=nativePart(c);
        int hub=patch.hub,ground=patch.tiles[hub].medium();
        Mark main=pin(c,patch,hub,response(profile,ground),seed,radius,0,basic?.64:1,ticks,false);
        if(main==null)return null;
        if(basic || FrameBudget.tier<=1)return new Plan(main,null,null);

        // One change of material can earn a second anchor. If the whole floor
        // is homogeneous, a large cast can carry a counterstroke on its edge.
        int next=-1;
        double best=-1.e9;
        double forward=-toRadians(c.yaw);
        for(long bits=patch.sampledFaces()&~(1L<<hub);bits!=0;bits&=bits-1){
            int k=Long.numberOfTrailingZeros(bits);
            Tile tile=patch.tiles[k];
            boolean same=tile.medium()==ground;
            if(same && (c.slot<7 || radius<1.65 || FrameBudget.tier<3 ||
                    main.part==PRISM || main.part==STEAM || main.part==SHEAR && c.weapon!=5))continue;
            double dx=(tile.x0()+tile.x1())*.5-c.end.x,dz=(tile.z0()+tile.z1())*.5-c.end.z;
            double dist=hypot(dx,dz);
            if(dist>radius-.14 || dist<.35)continue;
            double score=same?1.-abs(dist-radius*.587)+.23*(sin(forward)*dx+cos(forward)*dz)
                    :3.+affinity(tile.medium())*.424-.73*dist;
            if(score>best){best=score;next=k;}
        }
        Mark border=null,accent=null;
        if(next>=0){
            int surface=patch.tiles[next].medium();
            border=pin(c,patch,next,response(profile,surface),seed,radius,
                    surface==ground?2.37:1.14,surface==ground?.694:.923,ticks,true);
        }
        Mark parent=border!=null && affinity(patch.tiles[border.tile].medium())>affinity(ground)?border:main;
        int medium=patch.tiles[parent.tile].medium();
        int extra=complement(profile,medium,parent.part);
        if(extra>=0)accent=pin(c,patch,parent.tile,extra,seed,radius,
                parent.start+.36,.761,ticks,parent==border);
        return new Plan(main,border,accent);
    }


    private static boolean elemental(GroundImprint.Trace t){
        return t.element()==SpiritSurfaces.FIRE || t.element()==SpiritSurfaces.FROST ||
                t.element()==SpiritSurfaces.SEA || t.element()==SpiritSurfaces.STORM;
    }
    static boolean present(){
        if(FrameBudget.critical())return false;
        int now=SceneDirector.time();
        for(var tr:GroundImprint.traces()){
            var plan=tr.contact();
            if(plan!=null && (tr.owner() || FrameBudget.tier>1 || elemental(tr)) && plan.active(now-tr.at()))return true;
        }
        return false;
    }

    // This is a sub-limit, never a fresh pass. Act.place also decrements the
    // live scene budget, which gives combat, forms and status feedback priority.
    static void draw(SceneFrame frame,FacetArchive.Book book){
        int tier=FrameBudget.tier;
        if(book==null || FrameBudget.critical() || frame.world()==null)return;
        int faces=tier==0?4800:tier==1?6500:tier==2?8800:tier==3?13400:17900;
        int calls=tier==0?1:min(8,tier*2);
        int tick=SceneDirector.time(),remaining=2+tier;
        Vec3d eye=frame.camera().getPos();
        for(var tr:GroundImprint.traces()){
            if(calls<=0 || faces<1400 || remaining<=0)return;
            if(!tr.owner() && tier<=1 && !elemental(tr) || eye.y<tr.p().y)continue;
            double age=tick+frame.tickDelta()-tr.at();
            if(age<=0 || age>=tr.lifetime())continue;
            double d2=eye.squaredDistanceTo(tr.p());
            if(d2>34.*34.)continue;
            long live=tr.patch().faces(frame.world(),tick);
            if(live==0)continue;
            remaining--;
            var plan=tr.contact();
            if(plan==null || !plan.active(age))continue;
            double d=sqrt(d2);
            double distance=ramp(.72,1.7,d)*(1.-ramp(tier<=1?7:13,tier<=1?11:19,d));
            if(distance<.057)continue;
            for(int layer=0;layer<(tier<=1?1:3) && calls>0 && faces>=1400;layer++){
                Mark mark=layer==0?plan.main:layer==1?plan.border:plan.accent;
                if(mark==null || (live&(1L<<mark.tile))==0 || eye.y<mark.origin.y)continue;
                double local=age-mark.start;
                if(local<=0 || local>=mark.span)continue;
                var mesh=book.get(mark.part);
                if(mesh==null || mesh.faces()>faces)continue;
                if(place(frame,book,mark,local,distance,tr.owner())){
                    faces-=mesh.faces();
                    calls--;
                }
            }
        }
    }

    private static boolean place(SceneFrame frame,FacetArchive.Book book,Mark m,
                                 double age,double distance,boolean owner){
        double u=age/m.span;
        double enter=ramp(0,.23,u),late=ramp(.46,1,u);
        double lift=sin(PI*u);
        double width=.62+.38*enter,height=.231+.769*enter;
        double rise=0,opacity=1.;
        switch(m.part){
            case STEAM->{
                width=.579+.413*ramp(0,.67,u);
                height=(.329+.598*ramp(0,.54,u))*(1.-.214*late);
                rise=.109*u*u;
            }
            case SURF->{
                width=.655+.342*ramp(0,.38,u);
                height=(.216+.78*enter)*(1.-.812*late);
            }
            case ARC->{
                width=.68+.32*ramp(0,.094,u);
                height=.668+.311*lift;
                opacity=.871+.118*cos(age*1.74);
            }
            case BARK,ROCK,RIME->{
                height*=1.-.861*late;
                if(m.part!=RIME)rise=.061*lift*lift;
            }
            case FLARE->{
                height*=.86+.111*sin(age*.71)+.037*sin(age*1.221);
                width=.654+.335*lift;
            }
            case BLOOM,SHOOTS,GOLD->{
                width=.369+.631*ramp(.031,.519,u);
                height=.117+.878*ramp(0,.336,u);
            }
            case SHEAR->{
                width=.539+.455*ramp(0,.28,u);
                height*=1.-.763*late;
            }
            case VENOM,SNARE->height*=.639+.354*lift;
            case PRISM->height*=.871+.117*lift;
        }
        opacity*=OPACITY[m.part]*m.gain*distance*(owner?1.:.687)
                *ramp(0,.096,u)*(1.-ramp(.657,1,u));
        if(opacity<.029)return false;
        // Drive deformation and the material fade from a continuous local
        // clock. Keeping the final erosion below .72 prevents white pinpricks.
        var act=new CelestialStage.Act(frame,book,m.origin,24,m.part+1,m.yaw,age,
                .691+.309*enter,.104+.591*u,m.scale,opacity,false,owner,0);
        act.tint=m.tint;
        act.place(m.part,0,rise,0,width,height,width,m.pitch,0,m.roll);
        return act.drew();
    }

    private ContactSculpt(){}
}
