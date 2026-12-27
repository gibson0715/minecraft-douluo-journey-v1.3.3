package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import static com.douluo.ui.client.PlayerLocomotion.*;
import static net.minecraft.util.math.MathHelper.*;

/**
 * Actor-local choreography between the DLP skeleton and the two-link solve.
 * A row is a pickup, a loaded stance, one silhouette per actual contact, a
 * continuation and a closing pose. All times are in animation ticks. The
 * server owns startup and hit spacing. Only the rhythm between them is ours.
 */
final class MartialScore {
    // Signed lead: positive plants the right foot ahead. Pitch leans forward,
    // yaw advances the right shoulder. Knees flex independently of spine angle.
    private record Base(int pitch,int yaw,int bank,int lead,int knee,int width,
                        int lift,int chin,int gaze) {}
    private static final Base
        Ready=new Base( 4,  0,  0,  0, 28,10, 0,  1,  0),
        Root =new Base(11,  0,  0,  0, 72,22, 0,  3,  0),
        Bow  =new Base(20, 29,  6, 22, 56, 9, 0, -4, -3),
        Back =new Base(13,-42, -8,-21, 58,14, 0,  1,  8),
        Draw =new Base(-8,-47, 11,-14, 46,13, 0, -8,  4),
        Brace=new Base( 6, 22,-12, 14, 69,18, 0, -1, -8),
        Lift =new Base(-9, 12, -8,  5, 16, 7, 0,-18, -3),
        Rise =new Base(-3,-13,  7, -7, 21,10, 0,-11,  9),
        Drop =new Base(30,  6,  4,  4, 91,18, 0, 16,  0),
        Anvil=new Base(23,-15,  5,-26, 84,16, 0, 12,  5),
        Sink =new Base(25, 43, 18, 19, 82,15, 0,  6, -7),
        Low  =new Base(33,-31, -9,-18, 76,16, 0, -1,  7),
        Reach=new Base( 7, 52, -7, 23, 31, 6, 0, -2, -5),
        Slip =new Base(12,-55, 13,-16, 37,10, 0,  5,  2),
        Step =new Base( 3,-22,  4, -8, 38, 7, 0, -5,  8),
        Fold =new Base(12, 13,  7, 10, 51, 9, 0, 14, -6),
        Turn =new Base( 7, 39,  3, 14, 39, 7, 0, -3,-17),
        Arc  =new Base(-8, 36,-21,  9, 29,10, 0,-12, -2),
        Look =new Base(-4,-29, -7, -9, 17, 6, 0,  4,-37),
        Arch =new Base(-21,-8,  0, -2, 38,14, 0,-24,  0),
        Roar =new Base(32,  1, -2,  0, 54,19, 0, -6,  0),
        Lunge=new Base(35, 31, 14, 25, 48,10, 0, -7, -6),
        Rush =new Base(31,-33,-14,-21, 43,10, 0, -3,  7),
        Left =new Base( 6,-18,-23, -7, 39,16, 0,  2, 17),
        Right=new Base( 3, 17, 21, 12, 31,12, 0,  1,-15),
        Pluck=new Base( 0, 21, -4,  8, 23, 8, 0, 12, 21),
        Offer=new Base( 4, -7,  0, -5, 18, 5, 0, -2,  0),
        Veil =new Base(-8,  1,  7,  3, 14, 7, 0, -7,-10),
        Hush =new Base( 7,-11, -7,-10, 25, 8, 0, 23,  6),
        Float=new Base(-7, -4,  0,  5, 18, 7,27,-15,  0),
        Hover=new Base( 1, 16,  7, 12, 28,11,24,  3, -2),
        Glide=new Base(17,-20, -9,-13, 37,12,21,  8,  8),
        Leap =new Base(-8, 31,-16, 23, 42,10,36,-14, -9),
        Vault=new Base(-16,-35, 9,-27, 51,12,42,-16,  6),
        Dive =new Base(26, 37, 13, 25, 62,14,31, 17, -7),
        Fly  =new Base( 9, -2,  4,  7, 28, 7,45, -4,  0),
        Tuck =new Base(31,-10,  5, -4, 82,12,27, 19,  7),
        Crane=new Base(-5, 22,-12, 18, 27, 5, 0, -5,-11),
        Knee =new Base(-14,30,-13, 31, 37, 7,11,  0,-12),
        Toe  =new Base(-17,14,-15, 30, 23, 5, 5,  2, -7),
        Hook =new Base(-24,-28,18,-33, 27, 7,29,  3, 15),
        Moon =new Base(-32,26,-24, 29, 31, 8,40,  0,-16),
        Scuff=new Base(19, 33,-29, 25, 76,15, 0, 12,-13),
        Heel =new Base(22,-32, 18,-25, 51, 7,15,  4,  9),
        Dart =new Base(37, 43,-10, 26, 24, 6,13, -4,-11),
        SideKick=new Base(-21,54,-28,27,21, 9,17, -3,-13),
        Crescent=new Base(-27,-7, 9,-25,18, 7,36, -5,  3),
        Fall =new Base(29, 21,  5, 18, 65,11, 8, 14, -6);

    // Centimetres measured from the collar. X grows outwards on either
    // side, negative goes across the centre. The last two channels are
    // pronation and the elevation of the elbow pole, not hand rotations.
    private record Palm(int x,int y,int z,int wrist,int elbow) {}
    private static final Palm
        Waist=new Palm( 39,-37, 12,   6,-23),
        Belt =new Palm( 17,-35, 28, -52,-38),
        Hip  =new Palm(-10,-34, 31, -31,-11),
        Rib  =new Palm( 34,-19, 26,  18,-29),
        BackF=new Palm( 54,-29,-26,  -9, 22),
        Trail=new Palm( 71,-26,-37, -54, 36),
        Sweep=new Palm( 85,-26, 23, -72, 14),
        LowF =new Palm( 44,-54, 25, -13, -5),
        Floor=new Palm( 24,-62, 40, -60,-11),
        Press=new Palm( 24,-37, 62, -78, 14),
        Scoop=new Palm( 12,-25, 57,  81,-41),
        Point=new Palm(  8, -6, 83, -14,-14),
        Spear=new Palm(  3,  4, 96, -86,  5),
        Thrust=new Palm(32, -1, 74,  33,-15),
        Drive=new Palm( 18,-21, 79, -56, 22),
        Cut  =new Palm(-18,-13, 61, -75, 32),
        Slash=new Palm(-20, 23, 51,  51, -9),
        Cross=new Palm(-17,  7, 37, -33, 19),
        Cover=new Palm(-10,-16, 34,  47,-10),
        Close=new Palm( 13,-12, 32,  34, 19),
        Seal =new Palm(  9,  6, 46, -55,-30),
        Cup  =new Palm( 14,-21, 45,  92,-38),
        Tray =new Palm( 39,-17, 49,  76,-35),
        Cast =new Palm( 46,  6, 57, -67,  4),
        Fan  =new Palm( 69, 15, 45,  65,-12),
        Wide =new Palm( 97,  0, 11,   0,  0),
        Wing =new Palm( 86, 34,-11, -55, -8),
        Crest=new Palm( 57, 49, 25,  72,-20),
        High =new Palm( 35, 63, 12,   5, 13),
        Halo =new Palm( 13, 56, 34,  42, -2),
        Raise=new Palm( 24, 34, 63,  23,-28),
        Brow =new Palm( 15, 23, 38, -33, 25),
        Ear  =new Palm( 43, 21, 21,  17, 41),
        Guard=new Palm( 32,  6, 36,  -2,-27),
        Coil =new Palm( 61,  5, 16,  51, 32),
        Rear =new Palm( 57, 20,-13, -36, 14),
        DropF=new Palm( 58,-48,  0,  45,-25),
        Grip =new Palm( -2, -8, 52,  26, -4),
        GripH=new Palm( -8, 25, 37,  -6, 16),
        Flip =new Palm(  8, 17, 48,  97,-12),
        Pour =new Palm( 33, -5, 47, -96, 18);

    // Direction of the actual prop in the actor frame (azimuth, elevation,
    // edge roll). The hammer head and the sword guard use this same frame.
    private record Edge(int az,int el,int roll) {}
    private static final Edge
        Rest=new Edge(-31,-21,  0), Nose=new Edge(  2,  0,  0),
        Lash=new Edge( 47, -6, 85), ArcL=new Edge( 81, -9, 90),
        ArcR=new Edge(-89,  0, 86), Rim =new Edge(-53,-11, 73),
        Chop=new Edge( 14,-36,  9), Down=new Edge( -3,-78,  5),
        Plow=new Edge( -8,-27, -6), Cleave=new Edge(38,-31, 36),
        Tilt=new Edge(-32, 42,-31), Gold=new Edge(22, 28, 28),
        Mast=new Edge(  0, 84,  0), Sky =new Edge( -9, 64, -5),
        Sun =new Edge( 44, 52, 24), Bar =new Edge( 69, 23, 79),
        Pin =new Edge(  0,  1, 90), Split=new Edge( 2, 41,  2),
        Flash=new Edge(-24, 13, 64), Blade=new Edge(14, 8, -5),
        WingR=new Edge(-85, 41,-24), WingL=new Edge(82,33, 33),
        Nape=new Edge(-141, 33, 12), TuckR=new Edge(-124,-18, 63),
        TrailR=new Edge(-156, -9,  8), Reverse=new Edge(126,-12, 72),
        Scythe=new Edge( 62,-19, 63), Ramp=new Edge(-48, 21, 48),
        Rooted=new Edge(  9,-53, 19), Scar=new Edge(-31,-29,-38),
        Spine=new Edge(-162,66, -2), Glint=new Edge(27, 1, 76);

    private static final Edge
        East =new Edge(-45,13,71), West =new Edge(-45,-19,45),
        South=new Edge(-45,28,16), North=new Edge(-45, -4,89),
        Plunge=new Edge(0,-89,0);

    private record Key(Base base,Palm right,Palm left,Edge edge) {}
    private static Key k(Base b,Palm r,Palm l){return new Key(b,r,l,Rest);}
    private static Key k(Base b,Palm r,Palm l,Edge e){return new Key(b,r,l,e);}

    // Timing of the pickup, the transfer of weight and the continuation.
    private record Rhythm(float pickup,float load,float pass,float close,float drive) {}
    private static final Rhythm
        Steel=new Rhythm(.23f,.65f,.30f,.69f,.26f),
        Whip =new Rhythm(.35f,.72f,.24f,.59f,.32f),
        Wave =new Rhythm(.17f,.48f,.42f,.79f,.18f),
        Silk =new Rhythm(.29f,.57f,.27f,.76f,-.16f),
        Stone=new Rhythm(.22f,.61f,.46f,.81f,.37f),
        Snap =new Rhythm(.19f,.53f,.19f,.64f,.12f),
        Breath=new Rhythm(.26f,.52f,.39f,.73f,-.21f),
        Quiet=new Rhythm(.21f,.46f,.48f,.79f,.04f);

    // Packed channels in each landmark: head / trunk / hips / lift (0..9),
    // two legs (10..19), two grip targets (20..29), edge orientation (30..32).
    static final int HAND=20, EDGE=30;
    static final class Track {
        final float[][] keys;
        final float[] beats;
        final int spirit,duration,action,contact,interval,hits;
        final Rhythm tempo;
        Track(int w,int action,int duration,Rhythm tempo,Key... poses){
            this.spirit=w;this.duration=duration;this.action=action;this.tempo=tempo;
            int n=poses.length;
            keys=new float[n][33];beats=new float[n];
            var skill=action>0?CombatBook.skill(w,action):null;
            contact=switch(action){
                case -5 -> 2;
                case CombatPose.PERFECT -> 3;
                case CombatPose.REBOUND -> 4;
                default -> GripSolver.peak(w,action);
            };
            interval=skill==null?0:skill.damage().intervalTicks();
            hits=skill==null?1:Math.max(1,skill.damage().hits());
            if(action==CombatPose.EXECUTE){
                // A challenge before the draw, then a second recovery
                // accent. The fatal beat remains on tick twelve.
                beats[0]=1;beats[1]=2.2f+5*tempo.pickup;
                beats[2]=5+5*tempo.load;beats[3]=contact;
                beats[4]=13+5*tempo.pass;beats[5]=16+4*tempo.pass;
                beats[6]=19+2*tempo.close;
            }else{
                if(n!=hits+4)throw new IllegalArgumentException("Bad contact count "+w+"/"+action);
                beats[0]=contact*tempo.pickup;
                beats[1]=contact*(contact<=4?Math.min(.56f,tempo.load):tempo.load);
                if(action==-19 || action==-20)beats[0]=0;
                for(int i=0;i<hits;i++)beats[i+2]=contact+i*interval;
                float last=beats[n-3],tail=duration-last;
                beats[n-2]=last+tail*tempo.pass;
                beats[n-1]=last+tail*tempo.close;
                if(action==-5){beats[0]=0;beats[1]=.98f;beats[3]=3.2f;beats[4]=4.6f;}
            }
            for(int i=0;i<n;i++){
                Key key=poses[i];Base b=key.base;float[] p=keys[i];
                p[0]=b.chin-.74f*b.pitch;
                p[1]=clamp(b.gaze-.84f*b.yaw,-62,62);
                p[2]=-.65f*b.bank;
                p[3]=.87f*b.pitch;p[4]=.68f*b.yaw;p[5]=.81f*b.bank;
                p[6]=.13f*b.pitch;p[7]=.32f*b.yaw;p[8]=.19f*b.bank;
                p[9]=b.lift;
                for(int side=0;side<2;side++){
                    int sign=side==0?-1:1;
                    float lead=sign*b.lead;
                    int j=10+side*5;
                    float knee=b.knee-lead*.49f;
                    p[j]=lead-knee*.51f;p[j+1]=sign*b.width*.8f-p[7]*.55f;
                    p[j+2]=sign*b.width;p[j+3]=knee;
                    p[j+4]=clamp(-p[j]-knee-p[6],-48,43);
                    Palm h=side==0?key.right:key.left;
                    j=HAND+side*5;
                    p[j]=sign*h.x*.01f;p[j+1]=h.y*.01f;p[j+2]=h.z*.01f;
                    p[j+3]=-sign*h.wrist;p[j+4]=h.elbow;
                }
                // Footwork on one leg must not be reconstructed from a squat.
                if(b==Crane)leg(p,0,-81,86,  2, 18);
                if(b==Knee) leg(p,0,-119,101,-8, 17);
                if(b==Toe)  leg(p,0,-102, 11,-6, 20);
                if(b==Hook) leg(p,1,-121, 14,24, 23);
                if(b==Moon) leg(p,0,-146,  9,-18,25);
                if(b==Scuff)leg(p,0, -75, 13,-43,21);
                if(b==Heel) leg(p,1,  58, 17,14, 16);
                if(b==Dart)leg(p,1,24,49,15,12);
                if(b==SideKick)leg(p,0,-110,10,-45,13);
                if(b==Crescent)leg(p,1,-141,8,13,29);
                if(b==Fall) leg(p,0, -39, 12,-9,-13);
                if(b==Anvil)leg(p,0, -28,119,-17,-39);
                p[EDGE]=key.edge.az;p[EDGE+1]=key.edge.el;p[EDGE+2]=key.edge.roll;
                if(i>0){
                    float prev=keys[i-1][EDGE];
                    p[EDGE]=prev+wrapDegrees(p[EDGE]-prev);
                }
            }
        }
        private void leg(float[] p,int side,int thigh,int knee,int bank,int toe){
            int j=10+side*5;
            p[j]=thigh;p[j+2]=bank;p[j+3]=knee;p[j+4]=toe;
        }

        // Pointwise Hermite interpolation. Monotone tangents keep a held key
        // still and preserve corners without stopping a continuous slash.
        private int segment(float t){
            int i=0;
            while(i<beats.length-2 && beats[i+1]<t)i++;
            return i;
        }
        private float tangent(int i,int c){
            if(i==0 || i==keys.length-1)return 0;
            float a=(keys[i][c]-keys[i-1][c])/(beats[i]-beats[i-1]);
            float b=(keys[i+1][c]-keys[i][c])/(beats[i+1]-beats[i]);
            return a*b<=0?0:2*a*b/(a+b);
        }
        private float at(int i,float t,int c){
            float span=beats[i+1]-beats[i];
            float u=clamp((t-beats[i])/span,0,1),v=1-u;
            float a=keys[i][c],b=keys[i+1][c];
            return a+(b-a)*(u*u*(3-2*u))+span*(u*v)*(v*tangent(i,c)-u*tangent(i+1,c));
        }
        // Keep the authored beats fixed. Within each beat, hips start the
        // transfer, the leading shoulder follows and the grip arrives last.
        private float accent(int i,float t,float drive){
            float a=beats[i],b=beats[i+1];
            float u=clamp((t-a)/(b-a),0,1);
            return t+drive*u*(1-u)*(b-a);
        }
        // Turns are deliberate foot pivots. The hand targets rotate with
        // the pelvis in world view. No camera yaw or entity motion is added.
        float pivot(float t){
            return switch(spirit){
                case 1 -> action==-3?360*smooth((t-1)/7):0;
                case 3 -> action==4?360*smooth((t-1)/8):0;
                case 4 -> action==-3?360*smooth(t/6):0;
                case 5 -> {
                    // Four quadrants, five ticks apart. Half a step to
                    // accelerate into the first and brake out of the last.
                    float a=clamp(t-7,0,25);
                    yield action!=10?0:a<=5?1.8f*a*a:a>=20?360-1.8f*(25-a)*(25-a):18*a-45;
                }
                case 8 -> action==4?360*smooth((t-1)/8):0;
                case 16 -> switch(action){
                    case -21 -> 360*smooth((t-4)/8);
                    case 4 -> -360*smooth((t-3)/7);
                    case 10 -> -360*smooth((t-9)/16);
                    default -> 0;
                };
                default -> 0;
            };
        }
        float wingBeat(float t){
            int i=segment(t);
            float follow=accent(i,t,-.32f);
            float wings=(at(i,follow,HAND+1)+at(i,follow,HAND+6))*.65f;
            float flap=0;
            float span=hits>1?Math.min(4,interval*.5f):4;
            for(int j=0;j<hits;j++){
                float beat=contact+j*interval;
                flap+=pulse(t,beat-span,beat-.45f,beat+.6f*span)
                        -.87f*pulse(t,beat-.3f,beat+.52f*span,beat+span);
            }
            return clamp(wings+flap*(spirit==3?.85f:.62f),-1,1);
        }
        void shape(float[] v,float t,boolean charged){
            int i=segment(t);
            float body=accent(i,t,tempo.drive),feet=accent(i,t,.58f);
            for(int k=0;k<6;k++)v[k]=at(i,k<3?feet:body,k)+clamp(v[k],-45,45)*.095f;
            for(int k=0;k<3;k++)v[18+k]=at(i,feet,k+6);
            v[19]+=pivot(t);
            v[22]=at(i,feet,9);
            for(int side=0;side<2;side++){
                int j=10+side*5,k=12+side*3;
                for(int c=0;c<3;c++)v[k+c]=at(i,feet,j+c);
                v[26+side]=at(i,feet,j+3);v[36+side]=at(i,feet,j+4);
                v[28+side]=at(i,t,HAND+side*5+3);
                // The authored shoulder is the fallback while the grip enters
                // or releases. Limit old full-turn tracks to the local joint.
                for(int c=k-6;c<k-3;c++)v[c]=clamp(wrapDegrees(v[c]),-120,90)*.51f;
                v[k-6]-=26;v[k-4]+=side==0?-14:14;
                v[24+side]=clamp(v[24+side],8,78);
            }
            float beat=between(i,t);
            float turn=keys[i+1][4]-keys[i][4];
            if(beat>0 && action!=-5){
                // The stepping knee clears the floor before the hips turn.
                // Keep the support foot down. Aerial keys have their own lift.
                int foot=turn<0?1:0;
                float step=v[22]>0?0:beat*clamp(Math.abs(turn)*.52f,0,23);
                v[12+3*foot]-=.78f*step;v[26+foot]+=step;
                v[36+foot]+=step*.48f;
                float coil=beat*clamp(turn*.21f,-11,11);
                v[19]+=coil;v[4]-=coil*.7f;v[1]-=coil*.3f;
                if(i>1 && i<=hits){
                    // Let the weight rebound before the next actual hit.
                    float recoil=beat*(spirit==1 || spirit==4?10:spirit==6?7:4);
                    v[3]-=recoil;v[0]+=recoil*.74f;
                }
            }
            if(charged && action==-4){
                float settle=pulse(t,0,beats[1],contact)+.7f*pulse(t,contact,beats[3],duration);
                for(int s=0;s<2;s++){v[12+s*3]-=8*settle;v[26+s]+=16*settle;}
                v[3]+=9*settle;v[0]-=6*settle;
            }
            if(action==-5 && t>4.6f){
                float hold=sin((t-4.6f)*.21f);
                v[3]+=hold*1.6f;v[4]-=hold*1.1f;
            }
        }
        private float between(int i,float t){
            float span=beats[i+1]-beats[i],u=clamp((t-beats[i])/span,0,1);
            float arch=4*u*(1-u);
            return arch*arch*Math.min(1,span*.32f);
        }
        // Tangential motion between landmarks. Displacement and first
        // derivative both vanish at each contact, including repeated blows.
        private void carry(float[] dst,int i,float t){
            float wave=between(i,t);
            if(wave==0)return;
            float u=(t-beats[i])/(beats[i+1]-beats[i]);
            boolean repeat=i>=2 && i<=hits;
            for(int side=0;side<2;side++){
                int j=HAND+side*5,sign=side==0?-1:1;
                float dx=keys[i+1][j]-keys[i][j];
                float dy=keys[i+1][j+1]-keys[i][j+1];
                float dz=keys[i+1][j+2]-keys[i][j+2];
                float arc=wave*Math.min(1,(Math.abs(dx)+Math.abs(dy)+Math.abs(dz))*1.3f);
                float back=repeat?-.16f:0;
                switch(spirit){
                    case 1 -> { // weight of the head trails the hips
                        dst[j+1]-=.12f*arc;dst[j+2]+=arc*(.05f+back);
                        if(side==0)dst[EDGE+1]-=arc*17;
                    }
                    case 2 -> { // hook the forearm before extending the claws
                        dst[j]+=arc*sign*.15f;dst[j+2]+=arc*(back-.04f);
                    }
                    case 3 -> { // lift on the downstroke, fold on the upstroke
                        dst[j]+=arc*sign*(dy<0?.18f:-.09f);
                        dst[j+1]+=arc*(repeat?.13f:.055f);
                    }
                    case 4 -> { // the elbow breaks the line first
                        dst[j+4]+=arc*23;dst[j+2]+=arc*(.08f+back);
                    }
                    case 5 -> {
                        if(side==0 && action==9 && repeat){
                            dst[j+1]+=.39f*arc;dst[EDGE+1]+=66*arc;
                            dst[EDGE]-=51*arc;
                        }else if(side==0 && action==1){
                            dst[j+1]-=.13f*arc;dst[j+2]+=.12f*arc;
                        }else{
                            dst[j+2]+=arc*(side==0?.1f:back);
                            dst[j+1]+=arc*(side==0?-.04f:.09f);
                        }
                    }
                    case 6 -> {dst[j+1]+=.13f*arc;dst[j]+=arc*sign*.11f;}
                    case 7 -> { // wind the vine, then release the tension
                        dst[j]-=arc*sign*dy*.23f;dst[j+1]+=arc*sign*dx*.23f;
                    }
                    case 8 -> {
                        dst[j]+=arc*sign*(u-.5f)*.53f;dst[j+1]-=arc*.095f;
                    }
                    case 9 -> {dst[j+1]-=arc*.09f;dst[j+2]+=arc*(back-.06f);}
                    case 10 -> {
                        if(side==0){dst[j]-=arc*dy*.29f;dst[j+1]+=arc*dx*.29f;}
                    }
                    case 11 -> {dst[j]+=arc*sign*.11f;dst[j+2]+=arc*(side==0?-.11f:.08f);}
                    case 12 -> {dst[j+1]-=arc*.16f;dst[j+2]+=arc*back;}
                    case 13 -> { // circle the eaves while the tower stays level
                        if(side==0){dst[j+2]+=.13f*arc;dst[j]-=arc*dy*.35f;}
                    }
                    case 14 -> {dst[j]+=sign*arc*.11f;dst[j+1]+=arc*.065f;}
                    case 15 -> {dst[j+1]-=arc*(side==0?.12f:.035f);dst[j+2]+=.08f*arc;}
                    case 16 -> {dst[j]+=sign*arc*.15f;dst[j+1]-=sign*arc*.09f;}
                }
            }
        }
        float grip(float[] dst,float t){
            int i=segment(t);
            for(int j=HAND;j<=EDGE+2;j++){
                float time=accent(i,t,j>=EDGE?-.37f:j>=HAND+5?.22f:-tempo.drive);
                dst[j]=at(i,time,j);
            }
            carry(dst,i,t);
            float attack=action==-19 || action==-20?1:smooth(t/Math.min(1.55f,contact*.51f));
            if(action==-5)return attack;
            return attack*smooth((duration-t)/(action==-21?5f:2.7f));
        }
    }
    private static final Track[][] MOVES=new Track[17][32];
    private static void m(int w,int seq,int length,Rhythm tempo,Key... keys){
        MOVES[w][seq+21]=new Track(w,seq,length,tempo,keys);
    }
    static Track get(int w,int seq){
        return seq< -21 || seq>10?null:MOVES[w][seq+21];
    }

    // 昊天锤
    private static void hammer(){
        m(1,-1,12,Steel, // 拦腰抡
            k(Fold,Rib,Grip,Nape),k(Draw,Rear,GripH,TuckR),k(Brace,Cast,Grip,ArcL),
            k(Turn,Cut,Cast,ArcL),k(Brace,Rib,Grip,Tilt));
        m(1,-2,12,Wave, // 横步挑
            k(Step,Hip,Grip,Scythe),k(Sink,Hip,Grip,Cleave),k(Arc,Raise,GripH,Ramp),
            k(Rise,Crest,Brow,Sky),k(Ready,Guard,Close,Nape));
        m(1,-3,15,Stone, // 旋身砸
            k(Right,LowF,Belt,Scar),k(Back,Rear,GripH,Nape),k(Turn,Slash,GripH,Rooted),
            k(Sink,Press,Grip,Rooted),k(Root,Belt,Rib,Rim));
        m(1,-4,20,Stone, // 叠浪崩
            k(Drop,Floor,Belt,Plow),k(Arch,High,Halo,Spine),k(Anvil,Press,Grip,Chop),
            k(Drop,Belt,Grip,Rooted),k(Draw,Rib,Close,WingR));
        m(1,-5,10,Snap, // 格挡
            k(Fold,Belt,Guard,Nape),k(Back,Guard,Grip,Sky),k(Root,Rib,Grip,Bar),
            k(Brace,Close,Grip,Glint),k(Step,Guard,Grip,Bar));
        m(1,-19,10,Whip, // 弹刀
            k(Step,Guard,Grip,Bar),k(Brace,Guard,Grip,Glint),k(Reach,Cast,Grip,Rim),
            k(Lift,Crest,Brow,WingR),k(Back,Ear,Grip,Nape));
        m(1,-20,12,Wave, // 震退
            k(Root,Rib,Grip,Bar),k(Draw,Rear,Coil,Nape),k(Left,Trail,Tray,WingR),
            k(Drop,DropF,Belt,Scar),k(Ready,Rib,Grip,Bar));
        m(1,-21,24,Stone, // 处决
            k(Back,Rib,Grip,Bar),k(Low,LowF,Floor,Scar),k(Vault,High,Halo,Spine),
            k(Dive,Thrust,Grip,Cleave),k(Drop,Press,Grip,Rooted),k(Fold,Belt,Grip,Rim),
            k(Arc,Coil,Fan,WingR));
        m(1,1,19,Steel, // 泰坦之锤
            k(Step,Coil,Close,WingR),k(Draw,Ear,GripH,Nape),k(Lunge,Drive,Grip,Cleave),
            k(Sink,Hip,Grip,Scythe),k(Brace,Guard,Grip,Gold));
        m(1,2,8,Snap, // 昊天护体
            k(Ready,Rib,Cup,Nape),k(Step,Close,Grip,WingR),k(Root,Guard,Grip,Pin),
            k(Fold,Rib,Grip,Bar),k(Rise,Ear,Close,Nape));
        m(1,3,24,Wave, // 乱披风锤法
            k(Low,DropF,Waist,TuckR),k(Draw,Waist,Grip,Rim),k(Low,Sweep,Grip,Rim),
            k(Arc,Raise,GripH,Ramp),k(Drop,Press,Grip,Chop),k(Turn,Hip,Grip,Scythe),
            k(Ready,Coil,Rib,Nape));
        m(1,4,23,Stone, // 大须弥锤·炸环
            k(Ready,Ear,GripH,Mast),k(Back,Coil,Grip,WingR),k(Root,Rib,Grip,Bar),
            k(Fold,Rib,Grip,Pin),k(Anvil,LowF,Waist,Plow));
        m(1,5,17,Wave, // 震地波
            k(Brace,Belt,Hip,Scar),k(Anvil,Floor,Grip,Plow),k(Low,Floor,Grip,Plow),
            k(Lunge,Drive,Grip,Plow),k(Rise,Guard,Cup,Tilt));
        m(1,6,30,Snap, // 昊天九绝
            k(Back,Waist,Belt,TuckR),k(Draw,Rib,Grip,Rim),k(Reach,Thrust,Grip,Flash),
            k(Sink,Press,Grip,Chop),k(Turn,Cut,Grip,Lash),k(Slip,Scoop,Grip,Gold),
            k(Root,Drive,Grip,Plow),k(Back,Tray,Grip,Rim),k(Arc,Raise,GripH,Split),
            k(Bow,Drive,Grip,Cleave),k(Brace,Cut,Grip,ArcL),k(Left,Hip,Cup,Scythe),
            k(Ready,Ear,Close,Nape));
        m(1,7,20,Breath, // 器魂真身·昊天真身
            k(Hush,LowF,Cup,Scar),k(Root,Belt,Grip,Nose),k(Lift,High,GripH,Mast),
            k(Rise,Crest,Guard,Sky),k(Step,Ear,Rib,Nape));
        m(1,8,26,Whip, // 大须弥锤·碎星
            k(Hush,DropF,Belt,Plow),k(Vault,Halo,High,Spine),k(Glide,Grip,GripH,Rooted),
            k(Drop,Press,Close,Chop),k(Fold,Rib,Cup,Rim));
        m(1,9,30,Steel, // 昊天九绝·破天
            k(Draw,Ear,GripH,Nape),k(Low,LowF,Grip,Scar),k(Back,Scoop,Grip,Flash),
            k(Arc,Raise,GripH,Gold),k(Lift,High,Halo,Sky),k(Arch,Ear,GripH,Spine),
            k(Root,Guard,Grip,Bar));
        m(1,10,29,Stone, // 神技·一锤定乾坤
            k(Root,Belt,Cup,Down),k(Tuck,Rear,GripH,Nape),k(Dive,GripH,Halo,Rooted),
            k(Fall,Press,Belt,Chop),k(Anvil,LowF,Trail,Scar));
    }

    // 蓝电霸王龙
    private static void dragon(){
        m(2,-1,9,Snap, // 探爪
            k(Back,Waist,Guard),k(Draw,Coil,Brow),k(Bow,Thrust,Close),
            k(Turn,Cut,Rib),k(Step,Guard,Coil));
        m(2,-2,9,Steel, // 双臂绞
            k(Ready,Coil,Guard),k(Ready,Sweep,Wide),k(Rush,Cut,Slash),
            k(Left,Cover,Cross),k(Brace,Rib,Guard));
        m(2,-3,12,Breath, // 龙首撞
            k(Rise,Ear,Ear),k(Root,BackF,BackF),k(Roar,Sweep,Sweep),
            k(Lunge,Trail,DropF),k(Fold,Guard,Guard));
        m(2,-4,17,Whip, // 逆鳞引雷
            k(Anvil,Belt,Cup),k(Arch,High,Rear),k(Lunge,Drive,Raise),
            k(Sink,Floor,Cast),k(Arc,Crest,Coil));
        m(2,-5,10,Steel, // 格挡
            k(Fold,Rib,Guard),k(Step,Close,Guard),k(Root,Cross,Cover),
            k(Brace,Guard,Seal),k(Step,Seal,Close));
        m(2,-19,10,Snap, // 弹刀
            k(Step,Seal,Close),k(Low,Cover,Cross),k(Reach,Fan,Cut),
            k(Arc,Wing,Pour),k(Draw,Ear,Rib));
        m(2,-20,12,Steel, // 震退
            k(Fold,Guard,Cover),k(Right,Coil,Cross),k(Arch,Rear,Wing),
            k(Back,BackF,Guard),k(Ready,Rib,Guard));
        m(2,-21,24,Whip, // 处决
            k(Ready,Guard,Close),k(Anvil,Floor,Guard),k(Vault,Wing,Coil),
            k(Lunge,Press,Slash),k(Sink,Cross,Press),k(Right,Coil,Cover),
            k(Arc,Wide,Ear));
        m(2,1,11,Whip, // 雷霆龙爪
            k(Fold,Waist,Guard),k(Draw,BackF,Close),k(Bow,Cast,Rib),
            k(Right,Cut,Tray),k(Turn,Guard,Waist));
        m(2,2,17,Steel, // 雷霆万钧
            k(Ready,Coil,Coil),k(Fold,Close,Close),k(Back,Seal,Thrust),
            k(Bow,Thrust,Guard),k(Drop,Press,Press),k(Step,LowF,LowF));
        m(2,3,13,Breath, // 龙之怒
            k(Hush,Rib,Rib),k(Root,Waist,Waist),k(Arch,Wing,Wing),
            k(Rise,Wide,Wide),k(Roar,Trail,Trail));
        m(2,4,14,Stone, // 雷龙覆甲
            k(Back,Cross,Close),k(Fold,Cover,Cross),k(Root,Guard,Guard),
            k(Brace,Coil,Coil),k(Ready,DropF,Waist));
        m(2,5,17,Snap, // 雷霆龙首
            k(Look,Seal,Waist),k(Draw,Brow,BackF),k(Reach,Spear,Trail),
            k(Arc,Guard,DropF),k(Step,Rib,Close));
        m(2,6,29,Wave, // 雷龙吐息
            k(Rise,Guard,Guard),k(Arch,Trail,Trail),k(Rush,Trail,Wide),
            k(Rush,Trail,Cast),k(Lunge,Cast,BackF),k(Low,Wide,DropF),
            k(Bow,Coil,Sweep),k(Fold,Seal,Close),k(Hush,Rib,Rib));
        m(2,7,32,Breath, // 雷龙真身·雷翼风暴
            k(Fold,Cross,Guard),k(Draw,Ear,Waist),k(Leap,Crest,Wing),
            k(Glide,Sweep,Cast),k(Fly,Crest,Crest),k(Dive,Wide,Wide),
            k(Hover,Thrust,Thrust),k(Root,Guard,Guard));
        m(2,8,35,Whip, // 蓝电神雷劫
            k(Pluck,Brow,Cover),k(Lift,High,GripH),k(Fold,Pour,GripH),
            k(Reach,Drive,Cover),k(Sink,Floor,Hip),k(Right,LowF,Guard),
            k(Ready,DropF,Close));
        m(2,9,23,Stone, // 雷龙灭世
            k(Drop,Waist,Waist),k(Low,BackF,BackF),k(Roar,Spear,Spear),
            k(Rise,Sweep,Fan),k(Draw,Trail,Trail));
        m(2,10,51,Silk, // 神技·九天雷罚
            k(Ready,Cup,Cup),k(Float,Halo,Halo),k(Hover,Drive,Crest),
            k(Glide,Crest,Pour),k(Fly,Cast,Halo),k(Hover,Brow,Cast),
            k(Glide,Drive,Raise),k(Leap,Raise,Drive),k(Hover,Press,Guard),
            k(Glide,Guard,Press),k(Dive,Pour,Pour),k(Fold,Close,Close),
            k(Root,Waist,Waist));
    }

    // 邪火凤凰
    private static void phoenix(){
        m(3,-1,9,Wave, // 振翅
            k(Hush,DropF,DropF),k(Rise,Wing,Wing),k(Roar,Cast,Cast),
            k(Fold,Sweep,Sweep),k(Ready,BackF,BackF));
        m(3,-2,9,Whip, // 掷羽
            k(Pluck,Guard,Cup),k(Arc,Fan,Ear),k(Rush,BackF,Point),
            k(Left,Wide,Cut),k(Step,Waist,Coil));
        m(3,-3,12,Steel, // 双羽剪
            k(Ready,Wide,Wide),k(Arch,Crest,Crest),k(Glide,Cross,Cover),
            k(Hover,Slash,Cut),k(Rise,Wing,Wing));
        m(3,-4,17,Breath, // 涅槃回焰
            k(Root,Cross,Cover),k(Tuck,DropF,DropF),k(Fly,Raise,Halo),
            k(Glide,Fan,Fan),k(Fold,Cup,Cup));
        m(3,-5,10,Silk, // 格挡
            k(Step,Guard,Waist),k(Fold,Cross,Cover),k(Ready,Brow,Seal),
            k(Hush,Seal,Close),k(Rise,Guard,Close));
        m(3,-19,10,Wave, // 弹刀
            k(Rise,Guard,Close),k(Hush,Guard,Cover),k(Arc,Wing,Wide),
            k(Glide,Trail,Trail),k(Fold,Fan,Tray));
        m(3,-20,12,Breath, // 震退
            k(Fold,Brow,Guard),k(Back,Cover,Coil),k(Arch,Rear,Rear),
            k(Left,Wing,DropF),k(Root,LowF,LowF));
        m(3,-21,24,Whip, // 处决
            k(Fold,Cross,Seal),k(Hush,Cup,Cup),k(Fly,High,High),
            k(Dive,Press,Press),k(Glide,Trail,Trail),k(Hover,Fan,Cast),
            k(Arch,Wing,Wide));
        m(3,1,10,Snap, // 凤凰火线
            k(Ready,Rib,Rib),k(Arch,Coil,Coil),k(Roar,BackF,BackF),
            k(Fold,Waist,Rib),k(Hush,Close,Rib));
        m(3,2,14,Stone, // 凤凰啸天击
            k(Drop,DropF,LowF),k(Crane,Sweep,Trail),k(Lift,Crest,Wing),
            k(Arch,Rear,Rear),k(Ready,Sweep,Sweep));
        m(3,3,9,Breath, // 浴火重生
            k(Fold,Cross,Cover),k(Hush,Close,Close),k(Hush,Cover,Seal),
            k(Rise,Crest,Crest),k(Arch,Wide,Wide));
        m(3,4,14,Wave, // 凤凰火环
            k(Right,Waist,Crest),k(Slip,Rear,High),k(Sink,Sweep,Wing),
            k(Left,DropF,Wide),k(Ready,Fan,Fan));
        m(3,5,29,Silk, // 凤凰流星雨
            k(Pluck,Cup,Tray),k(Lift,Flip,Raise),k(Hover,Pour,Crest),
            k(Glide,Raise,Cast),k(Leap,Drive,Brow),k(Hover,Seal,Press),
            k(Right,Sweep,Tray),k(Offer,DropF,Rib));
        m(3,6,14,Steel, // 凤凰穿云击
            k(Back,Rib,Waist),k(Low,BackF,Trail),k(Lunge,Spear,BackF),
            k(Bow,Wing,Wide),k(Root,Cast,Cast));
        m(3,7,18,Breath, // 凤凰真身·凤翼天翔
            k(Crane,DropF,DropF),k(Hush,BackF,BackF),k(Fly,Wing,Wing),
            k(Float,Wide,Wide),k(Glide,Trail,Trail));
        m(3,8,36,Snap, // 十首火凤凰
            k(Fold,Cover,Cross),k(Veil,Brow,Brow),k(Hover,Cast,Flip),
            k(Glide,Flip,Cast),k(Hover,Pour,Raise),k(Glide,Raise,Pour),
            k(Hover,Thrust,Brow),k(Glide,Brow,Thrust),k(Hover,Drive,Guard),
            k(Glide,Guard,Drive),k(Hover,Press,Cup),k(Glide,Cup,Press),
            k(Rise,High,Close),k(Offer,High,Tray));
        m(3,9,21,Stone, // 凤凰领域
            k(Ready,Fan,Fan),k(Float,Wing,Wing),k(Drop,Floor,Floor),
            k(Root,Sweep,Sweep),k(Ready,LowF,Sweep));
        m(3,10,26,Wave, // 神技·浴火涅槃·焚天
            k(Anvil,Floor,DropF),k(Tuck,Scoop,Scoop),k(Fly,High,High),
            k(Float,Wing,Wing),k(Hush,Close,Close));
    }

    // 白虎
    private static void tiger(){
        m(4,-1,10,Snap, // 左拳
            k(Ready,Guard,Guard),k(Turn,Brow,Waist),k(Rush,Guard,Thrust),
            k(Back,Close,Guard),k(Step,Guard,Brow));
        m(4,-2,10,Steel, // 沉肩
            k(Fold,Cover,Guard),k(Back,Waist,Ear),k(Lunge,Coil,Cut),
            k(Sink,Rib,Press),k(Brace,Guard,Close));
        m(4,-3,13,Wave, // 虎尾摆
            k(Low,Waist,Trail),k(Slip,Sweep,BackF),k(Arc,Wide,Cut),
            k(Turn,Trail,Rib),k(Ready,Coil,Guard));
        m(4,-4,18,Stone, // 白虎镇岳
            k(Brace,Guard,Cross),k(Arch,Rear,Coil),k(Root,Drive,Drive),
            k(Anvil,Floor,Press),k(Brace,Guard,Brow));
        m(4,-5,10,Stone, // 格挡
            k(Step,Guard,Rib),k(Root,Brow,Brow),k(Ready,Guard,Guard),
            k(Fold,Seal,Guard),k(Root,Guard,Seal));
        m(4,-19,10,Steel, // 弹刀
            k(Root,Guard,Seal),k(Anvil,Brow,Cross),k(Reach,Cast,Cover),
            k(Turn,Wide,Rib),k(Brace,Guard,Coil));
        m(4,-20,12,Snap, // 震退
            k(Brace,Seal,Guard),k(Right,Cross,Coil),k(Arch,Ear,Rear),
            k(Back,Waist,Trail),k(Root,Guard,Guard));
        m(4,-21,24,Stone, // 处决
            k(Step,Guard,Ear),k(Low,DropF,DropF),k(Arch,Rear,Crest),
            k(Roar,Slash,Drive),k(Drop,Floor,Floor),k(Root,Coil,Guard),
            k(Draw,Coil,Coil));
        m(4,1,12,Breath, // 白虎烈光波
            k(Fold,Rib,Rib),k(Arch,Waist,Waist),k(Roar,Waist,Waist),
            k(Root,Close,Close),k(Ready,Guard,Guard));
        m(4,2,7,Steel, // 白虎护身障
            k(Root,Guard,Ear),k(Fold,Cover,Guard),k(Root,Ear,Ear),
            k(Brace,Guard,Guard),k(Step,Seal,Guard));
        m(4,3,10,Stone, // 白虎金刚变
            k(Fold,Close,Close),k(Hush,Rib,Rib),k(Root,Coil,Sweep),
            k(Rise,Coil,Wide),k(Ready,Rib,Rib));
        m(4,4,31,Whip, // 白虎流星雨
            k(Lift,Brow,Coil),k(Arch,Crest,Halo),k(Bow,Press,Raise),
            k(Rush,Raise,Press),k(Lunge,Drive,Crest),k(Rush,Crest,Drive),
            k(Sink,Pour,Guard),k(Low,Guard,Pour),k(Fold,Guard,Close),
            k(Root,Rib,Rib));
        m(4,5,15,Whip, // 白虎魔神变
            k(Low,Cross,Cover),k(Fold,GripH,Cross),k(Roar,Wide,Wide),
            k(Rise,BackF,BackF),k(Brace,Coil,Guard));
        m(4,6,21,Steel, // 白虎破灭杀
            k(Back,BackF,Guard),k(Draw,Waist,Tray),k(Lunge,Rib,Cut),
            k(Sink,Press,Trail),k(Anvil,Floor,Waist),k(Root,Belt,Close));
        m(4,7,18,Stone, // 白虎真身
            k(Drop,DropF,DropF),k(Low,Floor,Waist),k(Roar,Floor,Press),
            k(Sink,Drive,Floor),k(Low,Floor,Drive));
        m(4,8,35,Quiet, // 白虎领域
            k(Ready,LowF,LowF),k(Root,Belt,Belt),k(Root,Thrust,Rib),
            k(Root,Rib,Thrust),k(Root,Cast,Guard),k(Root,Guard,Cast),
            k(Root,Cross,Guard),k(Ready,Cross,Guard));
        m(4,9,20,Breath, // 白虎裂天啸
            k(Arch,Guard,Coil),k(Fold,Waist,Waist),k(Anvil,Trail,Sweep),
            k(Low,Wide,Wide),k(Lift,Crest,Crest));
        m(4,10,23,Wave, // 神技·白虎镇天吼
            k(Drop,Cross,Cover),k(Root,Close,Cover),k(Fly,Wing,Crest),
            k(Arch,Sweep,Trail),k(Fold,Close,Close));
    }

    // 七杀剑
    private static void sword(){
        m(5,-1,9,Whip, // 平刺
            k(Step,Rib,Point,Blade),k(Draw,Waist,Seal,Nose),k(Reach,Spear,Trail,Nose),
            k(Bow,Thrust,BackF,Blade),k(Step,Guard,Cast,Rest));
        m(5,-2,9,Steel, // 返撩
            k(Fold,Cover,Wide,Scythe),k(Sink,Hip,Sweep,Cleave),k(Arc,Raise,Trail,Tilt),
            k(Rise,Ear,Sweep,WingR),k(Left,Rib,Guard,Rest));
        m(5,-3,12,Wave, // 截月
            k(Back,Sweep,Guard,Rim),k(Draw,Wing,Seal,WingR),k(Turn,Cut,Fan,Lash),
            k(Brace,Hip,Cast,ArcL),k(Ready,Belt,Brow,Tilt));
        m(5,-4,17,Stone, // 一线天
            k(Low,Belt,Seal,Rest),k(Draw,Rear,Point,Spine),k(Bow,Drive,Guard,Scar),
            k(Drop,Press,Sweep,Rooted),k(Rise,Ear,Close,Sky));
        m(5,-5,10,Silk, // 格挡
            k(Hush,Belt,Guard,Rest),k(Step,Guard,Cup,Tilt),k(Brace,Rib,Seal,Bar),
            k(Fold,Close,Cast,Glint),k(Step,Guard,Grip,Bar));
        m(5,-19,10,Whip, // 弹刀
            k(Step,Guard,Grip,Bar),k(Sink,Belt,Cross,Glint),k(Arc,Cast,Trail,Ramp),
            k(Turn,Crest,Waist,WingR),k(Step,Ear,Seal,Tilt));
        m(5,-20,12,Steel, // 震退
            k(Brace,Guard,Grip,Bar),k(Left,Cast,Cross,Gold),k(Arch,Wing,Close,Nape),
            k(Draw,Trail,Brow,TuckR),k(Low,LowF,Guard,Rest));
        m(5,-21,24,Steel, // 处决
            k(Look,Waist,Point,TrailR),k(Hush,Hip,Seal,Reverse),k(Back,High,Point,Spine),
            k(Sink,Cut,Trail,Cleave),k(Anvil,Hip,Wide,Scythe),k(Turn,Belt,Brow,ArcL),
            k(Rise,Belt,Close,Rest));
        m(5,1,10,Whip, // 七杀剑斩
            k(Pluck,Cover,Brow,Scythe),k(Turn,Hip,Guard,ArcL),k(Slip,Drive,Wing,Rim),
            k(Back,Sweep,Cast,ArcR),k(Step,Waist,Close,TuckR));
        m(5,2,12,Steel, // 剑气纵横
            k(Ready,Guard,Close,Pin),k(Fold,Brow,GripH,Bar),k(Bow,Point,Seal,Blade),
            k(Turn,Thrust,Cup,Nose),k(Brace,Guard,Rib,Gold));
        m(5,3,13,Wave, // 七杀剑意
            k(Hush,LowF,Seal,Scar),k(Low,Floor,Rib,Plow),k(Leap,Raise,Trail,Split),
            k(Hover,High,Waist,Sky),k(Step,Ear,Cup,Tilt));
        m(5,4,18,Stone, // 七杀剑阵
            k(Look,Rear,Belt,Down),k(Draw,High,Hip,Down),k(Anvil,Halo,Press,Plunge),
            k(Drop,Brow,Cup,Rooted),k(Fold,Cover,Seal,Rest));
        m(5,5,15,Quiet, // 威震四方
            k(Back,Waist,Belt,TrailR),k(Hush,Rear,Rib,Nape),k(Arch,Coil,Wing,Spine),
            k(Rise,Guard,Fan,Bar),k(Ready,Close,Tray,Pin));
        m(5,6,32,Silk, // 万剑归宗
            k(Crane,Guard,Flip,Sky),k(Float,High,Halo,Mast),k(Hover,High,Pour,Mast),
            k(Hover,Crest,Thrust,Sky),k(Fly,Halo,Drive,Mast),k(Fly,High,Cast,Mast),
            k(Hover,Ear,Press,Sky),k(Glide,Crest,Cut,Sun),k(Ready,Guard,Cup,Tilt),
            k(Hush,Belt,Guard,Rest));
        m(5,7,15,Snap, // 七杀真身
            k(Step,Rib,Cross,Pin),k(Back,Guard,Point,ArcL),k(Dart,Spear,Rear,Pin),
            k(Turn,Cast,BackF,Sky),k(Lift,Ear,Cup,Mast));
        m(5,8,21,Stone, // 移山填海
            k(Brace,Sweep,Guard,Rim),k(Draw,Rear,Brow,Nape),k(Sink,Drive,Sweep,Chop),
            k(Drop,Press,Trail,Rooted),k(Arc,Coil,Tray,Tilt));
        m(5,9,23,Steel, // 神魔两斩
            k(Slip,Hip,Tray,Cleave),k(Low,LowF,Cross,Scar),k(Arc,Slash,Sweep,Sun),
            k(Lunge,Cut,Trail,Plow),k(Sink,Hip,Cast,Scythe),k(Step,Belt,Guard,Rest));
        m(5,10,39,Breath, // 神技·人剑合一·七杀领域
            k(Fold,Close,Seal,Gold),k(Float,Halo,GripH,Mast),k(Hover,Cast,Wing,East),
            k(Glide,Thrust,Coil,South),k(Leap,Cut,Fan,West),k(Fly,Wing,Wide,North),
            k(Float,Guard,Cup,Bar),k(Offer,Belt,Tray,Rest));
    }

    // 六翼天使
    private static void angel(){
        m(6,-1,10,Wave, // 举锋
            k(Hush,LowF,Cup,Rest),k(Step,Waist,Brow,Plow),k(Lift,Raise,Wide,Gold),
            k(Rise,High,Wing,Sky),k(Offer,Guard,Tray,Bar));
        m(6,-2,10,Silk, // 展翼
            k(Fold,Cross,Close,Scythe),k(Hush,Belt,Rib,Rest),k(Float,Wing,Wing,WingR),
            k(Glide,Wide,Fan,Rim),k(Ready,Rib,Cast,Gold));
        m(6,-3,13,Stone, // 裁落
            k(Lift,Crest,Guard,Sun),k(Arch,High,Wing,Spine),k(Bow,Drive,Cast,Chop),
            k(Anvil,Press,Wide,Rooted),k(Step,Waist,Rib,Rest));
        m(6,-4,18,Breath, // 羽轮庇护
            k(Root,Cover,Cross,ArcL),k(Vault,Halo,Brow,Sky),k(Fly,Wide,Wide,ArcR),
            k(Hover,Cut,Fan,ArcL),k(Offer,Close,Tray,Bar));
        m(6,-5,10,Wave, // 格挡
            k(Hush,Rib,Cup,Tilt),k(Rise,Guard,Brow,Sun),k(Ready,Guard,Fan,Bar),
            k(Step,Rib,Seal,Glint),k(Offer,Close,Guard,Gold));
        m(6,-19,10,Silk, // 弹刀
            k(Offer,Close,Guard,Gold),k(Veil,Brow,Seal,Sun),k(Left,Wing,Cast,WingR),
            k(Rise,High,Wide,Mast),k(Step,Ear,Guard,Bar));
        m(6,-20,12,Breath, // 震退
            k(Ready,Guard,Close,Bar),k(Draw,Rear,Ear,WingR),k(Vault,High,Trail,Nape),
            k(Arc,Crest,DropF,Sky),k(Root,Rib,Cup,Rest));
        m(6,-21,24,Wave, // 处决
            k(Pluck,Cover,Tray,Bar),k(Hush,Close,Cross,Glint),k(Fly,High,Halo,Sun),
            k(Glide,Cast,Wide,Scar),k(Anvil,Floor,Tray,Plow),k(Arch,Crest,Wing,Sky),
            k(Lift,Raise,Crest,Mast));
        m(6,1,10,Steel, // 圣光斩
            k(Step,Guard,Close,Tilt),k(Draw,Crest,Cross,Nape),k(Bow,Cut,Guard,Cleave),
            k(Turn,Hip,Sweep,Scythe),k(Ready,Waist,Tray,Rest));
        m(6,2,8,Snap, // 天使之翼
            k(Fold,Hip,Close,Scythe),k(Root,Waist,Rib,Rim),k(Glide,Trail,Trail,TrailR),
            k(Lunge,Fan,Fan,Flash),k(Brace,Guard,Cast,Tilt));
        m(6,3,14,Silk, // 圣光普照
            k(Offer,Cover,Tray,Bar),k(Pluck,Seal,Flip,Glint),k(Hover,Scoop,Cast,Gold),
            k(Glide,Fan,Pour,Tilt),k(Rise,Guard,Cup,Sun));
        m(6,4,16,Stone, // 天使圣铠
            k(Hush,Close,Close,Mast),k(Fold,Brow,Cross,Sky),k(Arch,Fan,Crest,WingR),
            k(Rise,Fan,Fan,Ramp),k(Brace,Rib,Seal,Bar));
        m(6,5,16,Whip, // 神圣之剑
            k(Veil,Brow,Seal,Gold),k(Lift,Halo,GripH,Mast),k(Arc,Spear,Wing,Nose),
            k(Arc,Thrust,Wing,Pin),k(Offer,Rib,Tray,Pin));
        m(6,6,30,Breath, // 天使咆哮
            k(Ready,Rib,Guard,Bar),k(Arch,BackF,Rear,Nape),k(Roar,Wide,Trail,WingR),
            k(Bow,Sweep,Wing,Rim),k(Rush,Wing,Sweep,WingR),k(Root,Cast,Fan,Flash),
            k(Roar,Sweep,Cast,Rest),k(Drop,LowF,LowF,Scar),k(Offer,Rib,Tray,Gold));
        m(6,7,18,Quiet, // 天使真身·圣翼虚像
            k(Hush,Cross,Cover,ArcL),k(Fold,Guard,Close,Bar),k(Lift,Crest,Fan,Mast),
            k(Rise,Wide,Wide,ArcR),k(Offer,DropF,Tray,Rest));
        m(6,8,32,Silk, // 天使领域
            k(Veil,Brow,Brow,Mast),k(Float,Halo,GripH,Sky),k(Fly,Crest,Crest,Sun),
            k(Hover,Fan,Wing,Ramp),k(Glide,Wide,Wide,ArcR),k(Hover,Sweep,Sweep,Rest),
            k(Ready,DropF,DropF,Scar),k(Rise,Waist,Cup,Tilt));
        m(6,9,28,Steel, // 六翼审判
            k(Lift,Brow,Halo,Sun),k(Fly,High,Crest,Spine),k(Dive,Press,Wing,Chop),
            k(Leap,Raise,Press,Flash),k(Anvil,Drive,Cut,Plow),k(Fold,Cover,Cross,Scythe),
            k(Brace,Guard,Seal,Bar));
        m(6,10,24,Breath, // 神技·天使神装·圣裁
            k(Hush,Cup,Cup,Glint),k(Float,Halo,Halo,Mast),k(Hover,Thrust,Flip,Pin),
            k(Glide,Cast,Wide,Blade),k(Offer,Guard,Tray,Gold));
    }

    // 蓝银皇
    private static void vines(){
        m(7,-1,10,Whip, // 抽藤
            k(Hush,Belt,Cup),k(Back,Trail,Guard),k(Bow,Cast,Pour),
            k(Turn,Cut,Sweep),k(Offer,Close,Tray));
        m(7,-2,10,Silk, // 绞腕
            k(Fold,Cut,Flip),k(Pluck,Guard,Flip),k(Rush,Sweep,Cut),
            k(Step,Belt,Cross),k(Rise,Tray,Guard));
        m(7,-3,13,Snap, // 藤刺
            k(Root,LowF,Press),k(Back,Waist,Thrust),k(Bow,Drive,Coil),
            k(Turn,Cast,Rib),k(Fold,Hip,Seal));
        m(7,-4,18,Wave, // 千藤回扣
            k(Drop,Floor,Floor),k(Rise,Wide,Fan),k(Root,Close,Cover),
            k(Fold,Seal,Cross),k(Lift,High,Raise));
        m(7,-5,10,Silk, // 格挡
            k(Step,Belt,Cup),k(Fold,Close,Cover),k(Offer,Seal,Cross),
            k(Ready,Guard,Cast),k(Step,Cross,Cup));
        m(7,-19,10,Wave, // 弹刀
            k(Step,Cross,Cup),k(Low,Press,Seal),k(Turn,Fan,Cut),
            k(Arc,Crest,Sweep),k(Pluck,Close,Tray));
        m(7,-20,12,Silk, // 震退
            k(Offer,Close,Tray),k(Back,Cast,Wide),k(Look,Trail,Wing),
            k(Hush,DropF,Cup),k(Ready,Guard,Tray));
        m(7,-21,24,Whip, // 处决
            k(Step,Cup,Tray),k(Low,Floor,Cup),k(Arc,Crest,Wide),
            k(Anvil,Cross,Grip),k(Drop,Hip,Belt),k(Brace,Close,Scoop),
            k(Rise,Halo,Fan));
        m(7,1,10,Whip, // 蓝银缠绕
            k(Hush,LowF,Cup),k(Drop,Floor,Seal),k(Arc,Flip,Cast),
            k(Lift,Brow,Rib),k(Step,Close,Belt));
        m(7,2,14,Silk, // 蓝银囚笼
            k(Ready,Waist,Waist),k(Root,Tray,Tray),k(Fold,Seal,Close),
            k(Hush,Cup,Cup),k(Step,DropF,LowF));
        m(7,3,15,Steel, // 蓝银霸王枪
            k(Pluck,Cut,Cup),k(Back,Rib,Cast),k(Reach,Point,Trail),
            k(Turn,Fan,Waist),k(Ready,Wide,Tray));
        m(7,4,26,Wave, // 蓝银藤网
            k(Hush,Cross,Cover),k(Fold,Cross,GripH),k(Turn,Wide,Seal),
            k(Slip,Guard,Wide),k(Bow,Sweep,Cup),k(Back,Close,Sweep),
            k(Root,Pour,Pour),k(Offer,LowF,LowF));
        m(7,5,25,Whip, // 蓝银突刺阵
            k(Low,LowF,Thrust),k(Drop,Floor,Point),k(Brace,Scoop,Cast),
            k(Bow,Flip,Guard),k(Lift,High,Tray),k(Arc,Crest,Wide),
            k(Step,Guard,Cup));
        m(7,6,17,Stone, // 蓝银邪魔镜之灭
            k(Step,Rib,Rib),k(Pluck,Brow,Cup),k(Roar,Thrust,Thrust),
            k(Rise,Cast,Fan),k(Offer,Wide,Wide));
        m(7,7,17,Breath, // 蓝银真身·虎鲸魔之摄
            k(Anvil,Press,Floor),k(Drop,LowF,LowF),k(Float,High,Crest),
            k(Fly,High,Wing),k(Root,Fan,Wide));
        m(7,8,29,Steel, // 蓝银天青龙之魂
            k(Back,Waist,Hip),k(Draw,Coil,Cross),k(Reach,Point,Drive),
            k(Back,Rib,Cover),k(Lunge,Drive,Thrust),k(Crane,Guard,Seal),
            k(Fold,Close,Cup));
        m(7,9,19,Silk, // 蓝银青龙缠之韧
            k(Hush,Belt,Belt),k(Rise,Fan,Crest),k(Brace,GripH,Cover),
            k(Fold,Cover,Cross),k(Lift,Scoop,Raise));
        m(7,10,38,Wave, // 神技·蓝银领域·森罗万象
            k(Anvil,Floor,Press),k(Root,Scoop,Scoop),k(Rise,Scoop,Tray),
            k(Rise,Tray,Flip),k(Hover,Raise,Fan),k(Float,Crest,Crest),
            k(Fly,Wing,Wing),k(Lift,Wide,Wide));
    }

    // 碧磷蛇皇
    private static void snake(){
        m(8,-1,9,Snap, // 探信
            k(Look,Guard,Waist),k(Left,Coil,Tray),k(Reach,Flip,BackF),
            k(Turn,Slash,Tray),k(Step,Guard,LowF));
        m(8,-2,9,Silk, // 投毒
            k(Pluck,Seal,Cup),k(Right,Cast,Ear),k(Rush,Trail,Pour),
            k(Left,Sweep,Cut),k(Hush,Belt,Guard));
        m(8,-3,12,Whip, // 毒牙合
            k(Back,Wide,Trail),k(Arch,Ear,Wing),k(Bow,Point,Slash),
            k(Sink,Cut,Seal),k(Brace,Cover,Close));
        m(8,-4,17,Quiet, // 凝碧
            k(Hush,Cup,Belt),k(Arc,Brow,Flip),k(Low,Pour,Floor),
            k(Anvil,Sweep,Floor),k(Veil,Seal,Close));
        m(8,-5,10,Silk, // 格挡
            k(Step,Belt,Waist),k(Left,Cover,Close),k(Right,Cross,Brow),
            k(Fold,Close,Cross),k(Left,Guard,Cover));
        m(8,-19,10,Whip, // 弹刀
            k(Left,Guard,Cover),k(Slip,Cover,Brow),k(Turn,Fan,Cut),
            k(Arc,Pour,Cross),k(Veil,Coil,Seal));
        m(8,-20,12,Breath, // 震退
            k(Hush,Seal,Close),k(Right,Slash,Coil),k(Look,Wing,Trail),
            k(Low,Sweep,Waist),k(Step,Belt,Guard));
        m(8,-21,24,Silk, // 处决
            k(Left,Waist,Cross),k(Look,Flip,Guard),k(Arc,Slash,Crest),
            k(Lunge,Slash,Press),k(Drop,Cover,Hip),k(Hush,Cover,Seal),
            k(Lift,Flip,Ear));
        m(8,1,9,Snap, // 毒牙噬咬
            k(Left,Guard,Coil),k(Slip,Ear,Seal),k(Bow,Spear,Thrust),
            k(Turn,Cut,Guard),k(Hush,Pour,Belt));
        m(8,2,13,Silk, // 碧磷毒雾
            k(Pluck,Tray,Cup),k(Veil,Flip,Flip),k(Step,Pour,Press),
            k(Back,Sweep,Sweep),k(Look,Trail,DropF));
        m(8,3,14,Breath, // 蛇皇威慑
            k(Fold,Rib,Waist),k(Low,Belt,Hip),k(Arch,Wing,Wide),
            k(Rise,Fan,Fan),k(Offer,Seal,Cup));
        m(8,4,14,Wave, // 蛇皇毒环
            k(Right,Waist,Coil),k(Draw,Trail,Sweep),k(Sink,LowF,Cast),
            k(Low,Wide,DropF),k(Hush,Hip,Cup));
        m(8,5,10,Whip, // 蛇蟒天罡盾
            k(Drop,Cover,Belt),k(Fold,Cup,Close),k(Lift,Fan,Wing),
            k(Right,Raise,Coil),k(Veil,Brow,Seal));
        m(8,6,17,Silk, // 碧磷迷阵
            k(Anvil,Floor,Sweep),k(Low,Scoop,Sweep),k(Arc,Flip,Pour),
            k(Left,Cast,Cut),k(Step,LowF,Belt));
        m(8,7,17,Stone, // 蛇皇真身·紫毒潮
            k(Hush,Waist,Rib),k(Arch,Rear,Trail),k(Roar,Wide,Cast),
            k(Low,Press,Wide),k(Look,Tray,Coil));
        m(8,8,20,Quiet, // 时光凝固
            k(Look,Flip,Waist),k(Fold,Seal,Cover),k(Veil,Brow,Cup),
            k(Veil,Brow,Cup),k(Hush,Pour,Tray));
        m(8,9,18,Steel, // 碧磷神光
            k(Step,Guard,Rib),k(Right,Slash,Cross),k(Ready,Brow,Brow),
            k(Left,Pour,Cut),k(Slip,DropF,Sweep));
        m(8,10,24,Wave, // 神技·毒雾领域·万毒归墟
            k(Fold,Cup,Seal),k(Arch,Halo,High),k(Drop,Press,Floor),
            k(Root,Pour,LowF),k(Hush,Cross,Close));
    }

    // 幽冥灵猫
    private static void cat(){
        m(9,-1,8,Snap, // 低掠
            k(Drop,Floor,Guard),k(Low,DropF,Cover),k(Lunge,Drive,Trail),
            k(Sink,Hip,Rear),k(Brace,Close,Guard));
        m(9,-2,8,Whip, // 反挠
            k(Fold,Coil,Waist),k(Right,Guard,Waist),k(Rush,Guard,Slash),
            k(Left,Sweep,Fan),k(Step,Brow,Guard));
        m(9,-3,11,Steel, // 双爪穿
            k(Low,Belt,Guard),k(Drop,BackF,BackF),k(Dive,Spear,Point),
            k(Lunge,Cut,Slash),k(Root,Sweep,Sweep));
        m(9,-4,16,Whip, // 影袭折返
            k(Look,Waist,Wide),k(Low,Trail,Cover),k(Leap,Cut,Slash),
            k(Slip,Wide,Press),k(Back,Coil,Waist));
        m(9,-5,10,Snap, // 格挡
            k(Step,Waist,Guard),k(Low,Close,Brow),k(Fold,Cross,Seal),
            k(Drop,Cover,Guard),k(Low,Guard,Cross));
        m(9,-19,10,Whip, // 弹刀
            k(Low,Guard,Cross),k(Sink,Cover,Brow),k(Leap,Slash,Wing),
            k(Turn,Cast,Sweep),k(Brace,Coil,Close));
        m(9,-20,12,Steel, // 震退
            k(Fold,Seal,Guard),k(Left,Coil,Cover),k(Glide,Wing,BackF),
            k(Low,Trail,Floor),k(Hush,DropF,Close));
        m(9,-21,24,Whip, // 处决
            k(Look,Trail,Brow),k(Anvil,Floor,LowF),k(Vault,Cross,Ear),
            k(Dive,Slash,Cut),k(Sink,Cut,Trail),k(Low,Press,Sweep),
            k(Look,BackF,Guard));
        m(9,1,8,Snap, // 幽冥突刺
            k(Low,LowF,Guard),k(Drop,Floor,Waist),k(Lunge,Point,Rear),
            k(Slip,Hip,Wide),k(Slip,DropF,Guard));
        m(9,2,18,Whip, // 幽冥百爪
            k(Hush,Cover,Cross),k(Fold,Guard,Brow),k(Bow,Cast,Close),
            k(Rush,Close,Cast),k(Lunge,Cut,Brow),k(Rush,Brow,Cut),
            k(Sink,Drive,Guard),k(Low,Guard,Press),k(Drop,Brow,Floor),
            k(Step,Guard,Close));
        m(9,3,11,Wave, // 幽冥裂空斩
            k(Low,LowF,Coil),k(Anvil,Floor,Guard),k(Leap,Raise,Trail),
            k(Arc,Wing,Belt),k(Fold,Close,Guard));
        m(9,4,14,Snap, // 幽冥残像
            k(Right,Guard,Waist),k(Slip,BackF,Ear),k(Bow,Cut,Wide),
            k(Rush,Rear,Slash),k(Left,Trail,Coil),k(Look,Guard,Waist));
        m(9,5,21,Steel, // 幽冥影分身
            k(Fold,Cross,Close),k(Root,Close,Seal),k(Rush,Wing,Drive),
            k(Lunge,Drive,Wing),k(Roar,Thrust,Thrust),k(Drop,Press,Floor),
            k(Low,Cover,Belt));
        m(9,6,17,Silk, // 幽冥影相连
            k(Fold,Cross,Rib),k(Draw,Ear,Tray),k(Reach,Spear,Rib),
            k(Back,Rib,Point),k(Brace,Fan,Fan),k(Step,DropF,DropF));
        m(9,7,11,Stone, // 灵猫真身·幽冥附体
            k(Low,Close,Guard),k(Low,Floor,DropF),k(Lunge,Floor,Drive),
            k(Sink,Cover,Cut),k(Root,Press,Sweep));
        m(9,8,26,Whip, // 幽冥千影·鬼步
            k(Look,BackF,Ear),k(Slip,Wide,Guard),k(Left,Fan,Cut),
            k(Bow,Cut,Brow),k(Back,Sweep,Cast),k(Turn,Cast,Sweep),
            k(Low,Coil,Press),k(Sink,Press,Rear),k(Left,DropF,Trail),
            k(Back,Guard,Rib));
        m(9,9,30,Snap, // 幽冥九命绝杀
            k(Anvil,Guard,Cover),k(Tuck,Cross,Cover),k(Leap,Cast,Guard),
            k(Glide,Guard,Cast),k(Hover,Slash,Cut),k(Glide,Press,Ear),
            k(Leap,Ear,Press),k(Fly,Cut,Slash),k(Dive,Drive,Wing),
            k(Glide,Wing,Drive),k(Fall,Floor,Press),k(Drop,LowF,Floor),
            k(Back,Coil,Guard));
        m(9,10,26,Steel, // 神技·幽冥白虎·裂空
            k(Low,Sweep,Sweep),k(Arch,Sweep,Trail),k(Rush,Flip,Thrust),
            k(Leap,Raise,Crest),k(Dive,Wide,Wide),k(Root,Cross,Cover),
            k(Brace,Cover,Coil));
    }

    // 奇茸通天菊
    private static void chrysanthemum(){
        m(10,-1,9,Silk, // 拈花
            k(Offer,Cross,Cup),k(Veil,Flip,Cup),k(Turn,Cast,Tray),
            k(Arc,Fan,Flip),k(Offer,Close,Cup));
        m(10,-2,9,Wave, // 回旋瓣
            k(Step,Waist,Flip),k(Right,Coil,Flip),k(Step,Sweep,Cast),
            k(Left,Cross,Pour),k(Rise,Fan,Tray));
        m(10,-3,12,Whip, // 散金
            k(Pluck,Hip,Flip),k(Back,Ear,Tray),k(Bow,Pour,Fan),
            k(Right,Cut,Wide),k(Offer,Guard,Tray));
        m(10,-4,17,Breath, // 万蕊归心
            k(Root,Belt,Cup),k(Float,Wing,Crest),k(Fold,Close,Seal),
            k(Hush,Cross,Cup),k(Rise,Raise,Flip));
        m(10,-5,10,Quiet, // 格挡
            k(Pluck,Cover,Tray),k(Hush,Close,Cup),k(Ready,Brow,Flip),
            k(Veil,Seal,Tray),k(Offer,Guard,Cup));
        m(10,-19,10,Silk, // 弹刀
            k(Offer,Guard,Cup),k(Pluck,Cross,Tray),k(Arc,Fan,Pour),
            k(Veil,Crest,Cast),k(Fold,Close,Cup));
        m(10,-20,12,Snap, // 震退
            k(Ready,Guard,Tray),k(Left,Pour,Crest),k(Look,Wing,Fan),
            k(Hush,DropF,Cup),k(Pluck,Guard,Tray));
        m(10,-21,24,Wave, // 处决
            k(Pluck,Seal,Tray),k(Root,Hip,Scoop),k(Float,Halo,Flip),
            k(Hover,Cut,Fan),k(Glide,Cut,Sweep),k(Arc,Fan,Flip),
            k(Offer,Raise,Tray));
        m(10,1,9,Whip, // 奇茸飞针
            k(Pluck,Cover,Tray),k(Draw,Ear,Cup),k(Reach,Thrust,Cup),
            k(Turn,Flip,Cup),k(Veil,Flip,Tray));
        m(10,2,8,Stone, // 通天护体
            k(Offer,Belt,Cup),k(Hush,Close,Tray),k(Ready,Seal,Cast),
            k(Rise,Brow,Fan),k(Veil,Ear,Tray));
        m(10,3,26,Silk, // 金蕊花阵
            k(Pluck,Hip,Cup),k(Step,Scoop,Tray),k(Turn,Flip,Cup),
            k(Veil,Raise,Tray),k(Arc,Fan,Flip),k(Lift,High,Cast),
            k(Hover,Crest,Tray),k(Hush,LowF,Cup));
        m(10,4,15,Wave, // 金菊绽放
            k(Hush,Cross,Cup),k(Fold,Cover,Close),k(Rise,Wing,Fan),
            k(Rise,Wide,Fan),k(Offer,Pour,Tray));
        m(10,5,16,Quiet, // 寒英之聚
            k(Ready,Pour,Pour),k(Lift,Fan,Wide),k(Hush,Close,Cup),
            k(Fold,Cover,Seal),k(Pluck,Belt,Tray));
        m(10,6,30,Silk, // 金蕊泛流霞
            k(Offer,Rib,Cup),k(Rise,Flip,Tray),k(Right,Fan,Pour),
            k(Step,Cut,Tray),k(Arc,Raise,Cast),k(Left,Slash,Flip),
            k(Right,Pour,Tray),k(Look,Wide,Cup),k(Offer,Waist,Tray));
        m(10,7,33,Breath, // 奇茸真身·流光万丈
            k(Fold,Brow,Seal),k(Hush,Close,Cup),k(Ready,Fan,Tray),
            k(Veil,Raise,Fan),k(Hover,Crest,Crest),k(Fly,High,Halo),
            k(Float,Wing,Fan),k(Offer,Wide,Cast));
        m(10,8,35,Whip, // 菊花残满地伤
            k(Veil,Brow,Flip),k(Arch,High,Halo),k(Leap,Ear,Flip),
            k(Glide,Cast,Pour),k(Leap,Slash,Cast),k(Hover,Pour,Fan),
            k(Glide,Cut,Press),k(Dive,Drive,Pour),k(Right,Sweep,Cup),
            k(Offer,DropF,Tray));
        m(10,9,21,Quiet, // 两极静止领域
            k(Lift,Crest,Wing),k(Arc,Wide,Fan),k(Fold,Cross,Cover),
            k(Fold,Cross,Cover),k(Step,Tray,Cast));
        m(10,10,39,Stone, // 神技·万华天裁
            k(Lift,Flip,Tray),k(Float,Halo,Crest),k(Hover,Pour,Raise),
            k(Glide,Press,Cast),k(Hover,Drive,Pour),k(Glide,Cast,Press),
            k(Dive,Press,Press),k(Fold,Close,Cup),k(Lift,Raise,Flip));
    }

    // 死亡蛛皇
    private static void spider(){
        m(11,-1,10,Whip, // 投丝
            k(Hush,Cover,Seal),k(Draw,Coil,Cast),k(Bow,Point,Tray),
            k(Turn,Pour,Cut),k(Fold,Guard,Close));
        m(11,-2,10,Silk, // 交织
            k(Root,Sweep,Scoop),k(Right,Coil,Sweep),k(Back,Cut,Slash),
            k(Left,Cover,Seal),k(Step,Rib,Guard));
        m(11,-3,13,Snap, // 毒针
            k(Look,Coil,Waist),k(Draw,Ear,BackF),k(Bow,Spear,Sweep),
            k(Sink,Drive,Sweep),k(Low,Guard,Belt));
        m(11,-4,18,Stone, // 噬魂结网
            k(Drop,Floor,Press),k(Arch,Crest,Wing),k(Root,Cut,Cut),
            k(Fold,GripH,Cross),k(Lift,Seal,Flip));
        m(11,-5,10,Steel, // 格挡
            k(Step,Belt,Guard),k(Fold,Cross,Cover),k(Root,Brow,Brow),
            k(Hush,Seal,Cover),k(Ready,Cross,Close));
        m(11,-19,10,Whip, // 弹刀
            k(Ready,Cross,Close),k(Fold,Cover,Brow),k(Arch,Wing,Wing),
            k(Rise,Fan,Wide),k(Root,Coil,Guard));
        m(11,-20,12,Wave, // 震退
            k(Fold,Cross,Cover),k(Left,Seal,Ear),k(Draw,Wing,Rear),
            k(Back,Wide,Sweep),k(Anvil,LowF,Floor));
        m(11,-21,24,Steel, // 处决
            k(Root,Cross,Close),k(Low,Press,Cup),k(Draw,Rear,Wing),
            k(Sink,Slash,Cut),k(Drop,Cross,Cover),k(Back,Coil,Tray),
            k(Lift,Fan,Raise));
        m(11,1,11,Silk, // 蛛丝束缚
            k(Hush,Cross,Guard),k(Step,Sweep,Tray),k(Turn,Point,Coil),
            k(Brace,Guard,Cast),k(Hush,Close,Waist));
        m(11,2,11,Snap, // 死亡毒刺
            k(Look,BackF,Guard),k(Draw,Rear,Coil),k(Bow,Ear,Press),
            k(Right,Guard,Sweep),k(Step,Rib,Belt));
        m(11,3,15,Wave, // 死亡领域
            k(Root,LowF,LowF),k(Drop,Floor,Floor),k(Low,Sweep,Sweep),
            k(Anvil,LowF,Press),k(Hush,Tray,Waist));
        m(11,4,12,Stone, // 蛛皇甲胄
            k(Ready,Close,Cross),k(Hush,Cross,Cover),k(Ready,Brow,Seal),
            k(Brace,Coil,Guard),k(Step,Fan,Cast));
        m(11,5,17,Breath, // 死亡毒雾
            k(Root,Scoop,Cup),k(Rise,Flip,Flip),k(Drop,Pour,Press),
            k(Back,Sweep,LowF),k(Look,Trail,Tray));
        m(11,6,18,Whip, // 死亡猎杀
            k(Low,Rear,Rear),k(Arch,Wing,Crest),k(Rush,Point,Thrust),
            k(Back,Rib,Cross),k(Fold,Cross,Cross),k(Root,Seal,Guard));
        m(11,7,17,Steel, // 蛛皇真身·嗜血蛛刺
            k(Drop,Belt,Belt),k(Low,Crest,Wing),k(Roar,Coil,Coil),
            k(Sink,Sweep,Cast),k(Back,Cast,Sweep));
        m(11,8,31,Silk, // 蛛皇分身
            k(Hush,LowF,DropF),k(Root,Pour,Pour),k(Turn,Flip,Press),
            k(Step,Press,Flip),k(Arc,Raise,LowF),k(Left,LowF,Raise),
            k(Hush,Hip,Cross),k(Pluck,Seal,Cup));
        m(11,9,17,Snap, // 不死之身
            k(Hush,GripH,Cross),k(Tuck,Cover,Cross),k(Leap,Wing,Wide),
            k(Rise,Sweep,Sweep),k(Step,Point,Close));
        m(11,10,24,Wave, // 神技·罗刹魔镰·修罗审判
            k(Back,Ear,Rear),k(Draw,High,Halo),k(Turn,Cut,Trail),
            k(Sink,Hip,Wide),k(Look,Coil,Waist));
    }

    // 鬼魅
    private static void ghost(){
        m(12,-1,8,Silk, // 掠影
            k(Look,DropF,LowF),k(Back,Waist,Coil),k(Reach,Slash,Waist),
            k(Turn,Cut,Trail),k(Ready,Waist,LowF));
        m(12,-2,8,Snap, // 肘击
            k(Step,Close,Waist),k(Right,Cross,Coil),k(Rush,BackF,Rib),
            k(Back,Trail,Guard),k(Look,DropF,Belt));
        m(12,-3,11,Whip, // 抹喉
            k(Back,Waist,Cross),k(Draw,Ear,Seal),k(Reach,Cross,Trail),
            k(Brace,Cross,Wide),k(Look,DropF,Waist));
        m(12,-4,16,Wave, // 幽门换位
            k(Hush,Hip,Belt),k(Look,Wide,Cast),k(Slip,Cover,Cut),
            k(Left,Sweep,Rear),k(Ready,DropF,LowF));
        m(12,-5,10,Quiet, // 格挡
            k(Ready,LowF,Waist),k(Look,Coil,Cross),k(Left,Guard,Cover),
            k(Hush,Cross,Close),k(Step,Cover,Guard));
        m(12,-19,10,Silk, // 弹刀
            k(Step,Cover,Guard),k(Look,Guard,Brow),k(Slip,Trail,Cut),
            k(Back,Wide,Fan),k(Ready,LowF,Waist));
        m(12,-20,12,Whip, // 震退
            k(Fold,Cross,Guard),k(Right,Pour,Coil),k(Arc,Wing,Ear),
            k(Draw,BackF,Coil),k(Hush,Belt,Rib));
        m(12,-21,24,Snap, // 处决
            k(Ready,DropF,Waist),k(Look,LowF,Coil),k(Back,Rear,Trail),
            k(Reach,Slash,Cover),k(Turn,Hip,Cross),k(Slip,BackF,Sweep),
            k(Hush,DropF,LowF));
        m(12,1,10,Whip, // 鬼影爪
            k(Ready,LowF,Waist),k(Step,Ear,Rib),k(Lunge,Cut,Trail),
            k(Sink,Pour,Sweep),k(Veil,Flip,Waist));
        m(12,2,8,Snap, // 魅影迷踪
            k(Look,Waist,Rib),k(Slip,Trail,Waist),k(Rush,Trail,Trail),
            k(Step,DropF,LowF),k(Ready,LowF,DropF));
        m(12,3,17,Steel, // 怨灵冲击
            k(Ready,Sweep,Sweep),k(Fold,Seal,Cup),k(Bow,Thrust,Seal),
            k(Rush,Cross,Point),k(Hush,Cover,Cross),k(Ready,Waist,Waist));
        m(12,4,14,Silk, // 暗影帷幕
            k(Hush,Seal,Cross),k(Root,Cross,Cover),k(Left,Wide,Wing),
            k(Slip,Trail,Cast),k(Look,BackF,Rib));
        m(12,5,15,Stone, // 巨变鬼手
            k(Anvil,LowF,Guard),k(Drop,Floor,Hip),k(Lift,Raise,Wide),
            k(Turn,Coil,Trail),k(Step,Rib,DropF));
        m(12,6,21,Wave, // 鬼门关
            k(Right,Cover,Seal),k(Left,Guard,Tray),k(Rush,Sweep,Cast),
            k(Bow,Cast,Sweep),k(Fold,Cross,Close),k(Hush,Cup,Cup));
        m(12,7,17,Breath, // 鬼魅真身·黑影地潭手
            k(Hush,Belt,LowF),k(Drop,Floor,Press),k(Float,Raise,Crest),
            k(Fly,Wing,Halo),k(Ready,DropF,Guard));
        m(12,8,27,Whip, // 魑魅魍魉
            k(Low,Floor,Belt),k(Fold,Scoop,Cup),k(Turn,Cast,Waist),
            k(Slip,Cover,Cast),k(Arc,Raise,Trail),k(Left,BackF,Cut),
            k(Look,Trail,Waist),k(Ready,LowF,LowF));
        m(12,9,32,Quiet, // 地狱魍魉
            k(Veil,Brow,Seal),k(Hush,Pour,Cup),k(Sink,Press,Cross),
            k(Low,Cover,Press),k(Drop,Cut,Cut),k(Drop,Pour,Pour),
            k(Step,LowF,Waist));
        m(12,10,34,Stone, // 神技·黑狱鬼甲·万鬼朝宗
            k(Hush,Close,Cover),k(Arch,Halo,Halo),k(Hover,Ear,Cast),
            k(Glide,Cast,Ear),k(Leap,Wing,Cut),k(Dive,Cut,Wing),
            k(Brace,Cross,Hip),k(Step,Cover,Rib));
    }

    // 七宝琉璃塔
    private static void pagoda(){
        m(13,-1,9,Silk, // 折光
            k(Hush,Hip,Tray),k(Hush,Belt,Cup),k(Arc,Pour,Tray),
            k(Turn,Fan,Tray),k(Offer,Guard,Cup));
        m(13,-2,9,Snap, // 分棱
            k(Pluck,Seal,Flip),k(Veil,Brow,Tray),k(Step,Cut,Flip),
            k(Left,Sweep,Cast),k(Offer,Rib,Tray));
        m(13,-3,12,Quiet, // 合塔
            k(Ready,Wide,Fan),k(Pluck,Flip,Tray),k(Fold,Seal,Cup),
            k(Hush,Close,Tray),k(Lift,Brow,Flip));
        m(13,-4,17,Wave, // 宝光折射
            k(Step,Sweep,Cup),k(Arc,Raise,Flip),k(Float,Wide,Crest),
            k(Hover,Cast,Fan),k(Pluck,Seal,Tray));
        m(13,-5,10,Quiet, // 格挡
            k(Offer,Waist,Tray),k(Pluck,Cover,Cup),k(Ready,Brow,Tray),
            k(Veil,Seal,Flip),k(Offer,Cross,Tray));
        m(13,-19,10,Whip, // 弹刀
            k(Offer,Cross,Tray),k(Hush,Guard,Cup),k(Reach,Fan,Flip),
            k(Arc,Raise,Cast),k(Step,Guard,Tray));
        m(13,-20,12,Stone, // 震退
            k(Offer,Guard,Tray),k(Right,Cover,Fan),k(Left,Rear,Cast),
            k(Hush,Belt,Cup),k(Pluck,Close,Tray));
        m(13,-21,24,Steel, // 处决
            k(Hush,Seal,Cup),k(Pluck,Hip,Tray),k(Arch,High,Flip),
            k(Hover,Raise,Cast),k(Turn,Cut,Flip),k(Veil,Flip,Tray),
            k(Offer,Seal,Tray));
        m(13,1,8,Snap, // 力量增幅
            k(Offer,Rib,Tray),k(Pluck,Hip,Cup),k(Reach,Point,Tray),
            k(Turn,Flip,Cast),k(Pluck,Cover,Tray));
        m(13,2,8,Whip, // 速度增幅
            k(Pluck,Seal,Tray),k(Step,Hip,Cup),k(Lift,Raise,Flip),
            k(Arc,Fan,Tray),k(Offer,Tray,Cast));
        m(13,3,9,Stone, // 防御增幅
            k(Hush,Cover,Cup),k(Pluck,Brow,Tray),k(Root,Press,Cast),
            k(Fold,Cross,Cup),k(Brace,Close,Tray));
        m(13,4,12,Silk, // 琉璃护阵
            k(Step,Belt,Tray),k(Turn,Flip,Cup),k(Arc,Cast,Fan),
            k(Right,Cover,Tray),k(Brace,Seal,Cast));
        m(13,5,10,Steel, // 攻击增幅·五曰攻
            k(Veil,GripH,Flip),k(Back,Coil,Cup),k(Bow,Spear,Fan),
            k(Right,Pour,Cast),k(Offer,Wide,Tray));
        m(13,6,12,Wave, // 属性增幅·六曰增
            k(Pluck,Close,Tray),k(Veil,Slash,Flip),k(Rise,Fan,Wide),
            k(Arc,Wing,Cast),k(Veil,Pour,Tray));
        m(13,7,16,Breath, // 琉璃塔真身
            k(Fold,Hip,Cup),k(Pluck,Cross,Tray),k(Float,Halo,Raise),
            k(Hover,Fan,Crest),k(Offer,LowF,Flip));
        m(13,8,9,Stone, // 九宝神光护体
            k(Pluck,GripH,Tray),k(Fold,Seal,Tray),k(Ready,Guard,Cast),
            k(Step,Scoop,Tray),k(Offer,Cup,Cup));
        m(13,9,7,Quiet, // 九宝无敌神光
            k(Pluck,Close,Cup),k(Pluck,Flip,Raise),k(Veil,Seal,Raise),
            k(Veil,Seal,Raise),k(Step,Rib,Cup));
        m(13,10,20,Silk, // 神技·七宝领域·七宝神辉
            k(Look,Sweep,Tray),k(Left,Hip,Cup),k(Turn,Wide,Flip),
            k(Arc,Fan,Raise),k(Float,Halo,Halo));
    }

    // 九心海棠
    private static void begonia(){
        m(14,-1,9,Breath, // 启蕊
            k(Hush,Rib,Cup),k(Pluck,Seal,Tray),k(Rise,Raise,Flip),
            k(Veil,Crest,Cast),k(Offer,Scoop,Cup));
        m(14,-2,9,Silk, // 引露
            k(Fold,Cover,Tray),k(Right,Sweep,Flip),k(Step,Slash,Cast),
            k(Left,Flip,Tray),k(Offer,Cup,Tray));
        m(14,-3,12,Wave, // 芳华
            k(Root,Scoop,Tray),k(Rise,Fan,Tray),k(Hover,Cast,Wide),
            k(Glide,Pour,Tray),k(Offer,Flip,Tray));
        m(14,-4,17,Quiet, // 九心归露
            k(Hush,Press,Scoop),k(Lift,Flip,Cup),k(Float,Crest,Halo),
            k(Rise,Wing,Wide),k(Hush,Cup,Tray));
        m(14,-5,10,Silk, // 格挡
            k(Hush,Belt,Cup),k(Fold,Close,Cup),k(Ready,Fan,Tray),
            k(Veil,Brow,Cast),k(Offer,Seal,Tray));
        m(14,-19,10,Breath, // 弹刀
            k(Offer,Seal,Tray),k(Fold,Cover,Cup),k(Lift,Raise,Fan),
            k(Rise,Wing,Wide),k(Pluck,Cup,Tray));
        m(14,-20,12,Wave, // 震退
            k(Pluck,Guard,Tray),k(Hush,Close,Flip),k(Look,Trail,Cast),
            k(Step,DropF,Cup),k(Offer,Seal,Tray));
        m(14,-21,24,Silk, // 处决
            k(Pluck,Cup,Tray),k(Hush,Close,Close),k(Float,Halo,Cup),
            k(Glide,Press,Cast),k(Veil,Fan,Wide),k(Left,Scoop,Raise),
            k(Fold,Cross,Cup));
        m(14,1,10,Wave, // 海棠花雨
            k(Hush,Close,Cup),k(Pluck,Cup,Tray),k(Offer,Scoop,Flip),
            k(Rise,Fan,Cast),k(Step,Pour,Tray));
        m(14,2,10,Silk, // 九心回春
            k(Pluck,Cover,Cup),k(Fold,Cross,Cup),k(Turn,Flip,Cast),
            k(Right,Pour,Flip),k(Rise,Scoop,Cup));
        m(14,3,7,Snap, // 海棠净化
            k(Fold,Cover,Seal),k(Hush,Guard,Close),k(Lift,Wide,Fan),
            k(Veil,Wing,Wide),k(Hush,Seal,Cup));
        m(14,4,13,Quiet, // 海棠花幕
            k(Step,Cup,Tray),k(Ready,Scoop,Cup),k(Arch,Crest,Crest),
            k(Rise,Wide,Cast),k(Offer,Fan,Cast));
        m(14,5,10,Breath, // 海棠守护
            k(Hush,Cover,Close),k(Root,Cup,Close),k(Lift,Flip,Flip),
            k(Rise,Raise,Fan),k(Hush,Close,Cup));
        m(14,6,13,Silk, // 镜花水月
            k(Hush,Pour,Tray),k(Back,Sweep,Cup),k(Turn,Cut,Cast),
            k(Left,Wide,Wide),k(Offer,Tray,Tray));
        m(14,7,16,Wave, // 海棠真身·落英缤纷
            k(Fold,Seal,Cup),k(Hush,Cover,Close),k(Float,Wing,Wing),
            k(Veil,Fan,Cast),k(Pluck,Close,Tray));
        m(14,8,12,Stone, // 九心轮回·涅槃花海
            k(Pluck,Slash,Tray),k(Hush,Seal,Cup),k(Anvil,Floor,Cup),
            k(Low,Scoop,Cast),k(Fold,Rib,Cup));
        m(14,9,15,Quiet, // 九心领域·万花朝圣
            k(Offer,Tray,Tray),k(Ready,Pour,Pour),k(Root,Press,Press),
            k(Fold,Cup,Cup),k(Hush,Seal,Close));
        m(14,10,19,Breath, // 神技·九心海棠·长生渡
            k(Ready,Cup,Close),k(Fold,Close,Tray),k(Float,Raise,Raise),
            k(Lift,Halo,Wing),k(Veil,Flip,Cup));
    }

    // 香肠
    private static void food(){
        m(15,-1,9,Whip, // 抛掷
            k(Step,Waist,Tray),k(Draw,Coil,Tray),k(Reach,Thrust,Cast),
            k(Turn,Cut,Tray),k(Offer,Rib,Cup));
        m(15,-2,9,Snap, // 弹挑
            k(Hush,Cover,Belt),k(Root,Hip,Tray),k(Lift,Flip,Cast),
            k(Arc,Raise,Tray),k(Ready,Guard,Tray));
        m(15,-3,12,Wave, // 回旋抛
            k(Back,Waist,Cup),k(Slip,Trail,Tray),k(Turn,Cast,Fan),
            k(Right,Hip,Cast),k(Step,Coil,Cup));
        m(15,-4,17,Stone, // 开席
            k(Root,Close,Tray),k(Arch,Crest,Flip),k(Root,Cast,Tray),
            k(Lift,Wide,Cast),k(Hush,Tray,Cup));
        m(15,-5,10,Steel, // 格挡
            k(Ready,Rib,Tray),k(Fold,Guard,Cup),k(Root,Cross,Cast),
            k(Step,Guard,Tray),k(Ready,Close,Tray));
        m(15,-19,10,Snap, // 弹刀
            k(Ready,Close,Tray),k(Low,Cup,Belt),k(Arc,Coil,Flip),
            k(Turn,Fan,Cast),k(Offer,Guard,Tray));
        m(15,-20,12,Whip, // 震退
            k(Fold,Guard,Tray),k(Back,Cross,Cup),k(Draw,Rear,Flip),
            k(Step,DropF,Tray),k(Hush,Close,Cup));
        m(15,-21,24,Wave, // 处决
            k(Step,Waist,Flip),k(Hush,Cover,Tray),k(Draw,BackF,Cup),
            k(Leap,Fan,Flip),k(Sink,Pour,Cast),k(Fold,Rib,Cup),
            k(Offer,Scoop,Tray));
        m(15,1,10,Silk, // 恢复大香肠
            k(Pluck,Rib,Cup),k(Hush,Cover,Flip),k(Bow,Scoop,Tray),
            k(Turn,Pour,Tray),k(Ready,Fan,Cup));
        m(15,2,8,Snap, // 解毒大香肠
            k(Fold,Seal,Tray),k(Hush,Cup,Cup),k(Arc,Coil,Sweep),
            k(Left,Cast,Pour),k(Ready,DropF,Tray));
        m(15,3,10,Whip, // 亢奋大香肠
            k(Fold,Cross,Cup),k(Root,Cover,Close),k(Lift,Seal,Flip),
            k(Arch,Wing,Crest),k(Step,BackF,Tray));
        m(15,4,14,Silk, // 极品香肠盛宴
            k(Look,LowF,Waist),k(Pluck,Cut,Cup),k(Offer,Tray,Cast),
            k(Turn,Wide,Tray),k(Step,Belt,Waist));
        m(15,5,10,Whip, // 急速飞行蘑菇肠
            k(Pluck,Flip,Cup),k(Step,Close,Tray),k(Leap,Raise,Fan),
            k(Arc,Crest,Tray),k(Back,Rib,Waist));
        m(15,6,12,Stone, // 超越极限墨绿肠
            k(Root,Close,Cup),k(Fold,Rib,Tray),k(Root,Thrust,Thrust),
            k(Bow,Pour,Cast),k(Fold,DropF,Cast));
        m(15,7,14,Wave, // 食神真身·复制镜像肠
            k(Pluck,Brow,Tray),k(Hush,Seal,Tray),k(Rise,Pour,Flip),
            k(Veil,Ear,Cast),k(Pluck,Close,Cast));
        m(15,8,9,Snap, // 坚挺金苍蝇
            k(Step,Guard,Flip),k(Back,Rib,Cup),k(Vault,Point,Flip),
            k(Glide,Fan,Tray),k(Step,Cross,Cup));
        m(15,9,13,Steel, // 多一半钻石肠
            k(Pluck,Flip,Tray),k(Hush,Cover,Cup),k(Right,Wide,Tray),
            k(Turn,Cast,Wide),k(Offer,Seal,Cast));
        m(15,10,18,Breath, // 神技·食神盛宴·水晶毛虫肠
            k(Fold,Guard,Cup),k(Root,Scoop,Tray),k(Float,High,High),
            k(Lift,Fan,Cast),k(Offer,Point,Tray));
    }

    // 柔骨兔
    private static void rabbit(){
        m(16,-1,8,Snap, // 垫步踢
            k(Step,Rib,Guard),k(Crane,Guard,Seal),k(Toe,BackF,Cast),
            k(Knee,Coil,Guard),k(Fold,Close,Waist));
        m(16,-2,8,Whip, // 回旋蹬
            k(Turn,Wide,Guard),k(Step,Waist,Ear),k(Hook,Cast,Trail),
            k(Left,Guard,Sweep),k(Step,Belt,Rib));
        m(16,-3,11,Wave, // 倒钩
            k(Drop,LowF,Belt),k(Tuck,Press,Floor),k(Moon,Trail,Wing),
            k(Dive,Sweep,Trail),k(Root,Floor,Guard));
        m(16,-4,16,Steel, // 柔骨摔
            k(Back,Press,Guard),k(Knee,Seal,Grip),k(Fall,Press,Drive),
            k(Drop,Hip,Floor),k(Lift,Wing,Fan));
        m(16,-5,10,Snap, // 格挡
            k(Step,Belt,Guard),k(Fold,Seal,Cover),k(Crane,Brow,Close),
            k(Hush,Guard,Guard),k(Step,Seal,Guard));
        m(16,-19,10,Silk, // 弹刀
            k(Step,Seal,Guard),k(Low,Cross,Belt),k(Knee,Wide,Cut),
            k(Arc,Wing,Trail),k(Step,Guard,Close));
        m(16,-20,12,Wave, // 震退
            k(Fold,Seal,Close),k(Right,Cover,Fan),k(Hook,BackF,Wing),
            k(Left,Sweep,Guard),k(Ready,Rib,Close));
        m(16,-21,24,Whip, // 处决
            k(Crane,Guard,Cast),k(Anvil,Press,Guard),k(Vault,Wide,Rear),
            k(Moon,Trail,Press),k(Scuff,LowF,Wide),k(Knee,Raise,Trail),
            k(Look,Waist,Ear));
        m(16,1,11,Steel, // 腰弓
            k(Right,Close,Guard),k(Slip,Cover,Cast),k(Knee,Raise,Seal),
            k(Arch,Wing,Trail),k(Step,DropF,Belt));
        m(16,2,10,Quiet, // 魅惑
            k(Step,Brow,BackF),k(Look,Trail,Tray),k(Turn,Flip,Waist),
            k(Right,Brow,Cup),k(Fold,Guard,Waist));
        m(16,3,25,Snap, // 八段摔
            k(Fold,Seal,Close),k(Crane,Cup,Cast),k(Scuff,Cut,Guard),
            k(Knee,Flip,Seal),k(Turn,Wide,Cover),k(Hook,Guard,Cross),
            k(Tuck,Press,Cut),k(Fall,Drive,Press),k(Scuff,Sweep,Floor),
            k(Drop,Floor,Belt),k(Anvil,LowF,Guard),k(Step,Waist,Rib));
        m(16,4,16,Wave, // 柔骨回旋
            k(Fold,Close,Rib),k(Crane,Coil,Guard),k(Hook,Wide,Trail),
            k(Scuff,Floor,Wing),k(Anvil,Press,LowF),k(Root,Belt,Guard));
        m(16,5,8,Whip, // 瞬移
            k(Look,BackF,Close),k(Low,Trail,Coil),k(Rush,Trail,Spear),
            k(Left,Fan,Cast),k(Look,Coil,Belt));
        m(16,6,8,Stone, // 无敌金身
            k(Step,Close,Close),k(Fold,Cross,Cover),k(Lift,Seal,Seal),
            k(Veil,Brow,Guard),k(Step,Guard,Waist));
        m(16,7,13,Breath, // 柔骨真身·柔骨锁
            k(Anvil,DropF,BackF),k(Low,Belt,Waist),k(Knee,Cross,Seal),
            k(Tuck,Cover,Cross),k(Step,DropF,Guard));
        m(16,8,26,Steel, // 虚无·爆杀八段摔
            k(Look,Waist,Guard),k(Crane,Brow,Coil),k(SideKick,Wing,Point),
            k(Rush,Coil,Rib),k(Knee,Flip,Seal),k(Arc,Wing,Sweep),
            k(Tuck,Cross,Press),k(Fall,Floor,Guard),k(Scuff,Wide,Press),
            k(Heel,Cast,Trail),k(Step,Coil,Guard),k(Ready,Waist,Seal));
        m(16,9,26,Wave, // 九天之月
            k(Crane,Press,Press),k(Tuck,Floor,Sweep),k(Crescent,Raise,Sweep),
            k(Moon,Wide,BackF),k(Toe,Wing,Pour),k(Scuff,Trail,Guard),
            k(Root,Close,Belt));
        m(16,10,37,Silk, // 神技·金丝魔网·月华天牢
            k(Hush,Belt,Close),k(Crane,Sweep,Fan),k(Leap,Thrust,Coil),
            k(Glide,Rib,Thrust),k(Fly,Cast,Flip),k(Hover,Flip,Cast),
            k(Dive,Drive,Press),k(Root,Pour,Cast),k(Offer,Close,Guard));
    }

    static {
        hammer();dragon();phoenix();tiger();sword();angel();vines();snake();
        cat();chrysanthemum();spider();ghost();pagoda();begonia();food();rabbit();
    }
    private MartialScore(){}
}
