#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Drama;      // elapsed ticks, deployment, time after contact, opacity
uniform vec4 Palette;    // secondary colour, score index
out vec3 pos;
out vec3 eyeNormal;
out vec3 local;
out vec3 pigment;
out vec2 st;
flat out int materialId;
mat2 rot(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
void main(){
    vec3 p=Position,n=Normal;
    float t=Drama.x*.251,k=Drama.y,u=max(0.,Drama.z);
    float wave=sin(t+1.76*p.z+1.29*p.y+Palette.w*.143);
    float hit=exp(-55.*u*u)*k;
    int b=UV2.x>>5;
    float w=clamp(float(UV2.y)*.0039215686,0.,1.);
    float side=sign(p.x);
    float end=smoothstep(.51,1.,u);
    if(b==1){
        p.x+=w*(.35*wave+.163*sin(t*1.68+p.z));
        p.y+=w*(.16*sin(t+p.x*2.4)-.29*(1.-k));
    }else if(b==2){
        p.y+=w*(.124*wave+.081*sin(t*1.67-6.*p.z));
        p.x+=w*side*(.17*hit+.112*wave);
    }else if(b==3){
        mat2 m=rot((.46*(1.-k)-.13*hit+.04*wave)*-1.);
        p.yz=m*(p.yz-vec2(.31,.57))+vec2(.31,.57);
        n.yz=m*n.yz;
    }else if(b==4){
        p.y+=.13*w*wave;p.z+=.24*w*hit;
        p.x+=side*.14*w*(1.-k);
    }else if(b==5){
        float a=side*w*(.32*sin(t*1.29-abs(p.x)*.57)+.74*(1.-k)-.16*hit);
        mat2 m=rot(a);
        p.xy=m*(p.xy-vec2(0.,.23))+vec2(0.,.23);
        n.xy=m*n.xy;
        p.z-=w*(1.-k)*abs(p.x)*.69;
    }else if(b==6){
        p.xy+=w*vec2(.145*wave,.18*cos(t*1.5+p.z*2.7)+.047*sin(11.*p.x-2.*t));
        p.z+=.1*w*sin(2.*p.y+t);
    }else if(b==7){
        p.y+=w*(.29*wave-.31*(1.-k));
        p.x+=w*side*(.21*hit-.24*end);
    }else if(b==8){
        mat2 m=rot(.12*side*w*(1.-k)+.084*sin(t*.58+p.z*1.51)*w);
        p.xy=m*p.xy;n.xy=m*n.xy;
        p.y+=w*.08*wave;
    }else if(b==9){
        float s=length(p.xz);
        float bloom=k*(1.-.2*end);
        p.xz*=1.-(1.-bloom)*w*.71;
        p.y+=s*w*((1.-bloom)*.78+.077*wave);
        p.xz=rot(w*.108*sin(t*.71))*p.xz;
    }else if(b==10){
        mat2 m=rot(w*(t*.22+.32*hit));
        p.xz=m*p.xz;n.xz=m*n.xz;
        p.y+=.116*wave*w;
    }else if(b==11){
        p.xz+=vec2(.125*wave,.163*sin(t+2.28*p.x))*w;
        p.y+=w*(.092*cos(t+p.z)+.57*end);
    }else if(b==12){
        float a=side*w*(.21*wave+.44*(1.-k)-.13*hit);
        p.xy=rot(a)*(p.xy-vec2(side*.11,.43))+vec2(side*.11,.43);
        n.xy=rot(a)*n.xy;
    }else if(b==13){
        p.z+=w*(.46*hit-.21*(1.-k));
        p.y+=w*(.24*sin(t*1.41+p.x)-.19*hit);
    }else if(b==14){
        p.y+=w*(.16*wave-.92*(1.-k));
        p.xz*=.76+.24*k;
    }else if(b==15){
        p.xy+=w*vec2(.026*sin(5.*t+p.z*7.),.019*sin(t*3.+p.z*11.));
    }else if(b==16){
        float a=w*(.38*sin(t*1.15-p.y*1.72)+.86*(1.-k));
        p.yz=rot(a)*(p.yz-vec2(.23,-.37))+vec2(.23,-.37);
        n.yz=rot(a)*n.yz;
    }else if(b==20){
        // Segment phase travels from tail to jaw. Anchor the snout on impact.
        float a=sin(1.84*p.z-t*1.23);
        p.y+=(1.-.6*w)*(.124*a+.26*hit);
        p.x+=(1.-.68*w)*(.22*cos(1.84*p.z-t*1.23))+.168*w*sin(t*1.73);
        p.y-=w*(.411*hit-.114*sin(t+1.3));
        p.z+=w*(.47*hit-.19*(1.-k));
    }else if(b==21){
        float a=w*side*(.084+.39*sin(1.37*t-.68*abs(p.x))-.43*hit+.31*(1.-k));
        p.xy=rot(a)*p.xy;n.xy=rot(a)*n.xy;
        p.z+=.18*w*wave;
    }else if(b==22){
        p+=w*vec3(.17*sin(1.348*t+1.25*p.z),.177*wave+.185*hit,0.);
    }else if(b==23){
        p.yz=rot(w*(.10*sin(t*1.28)+.28*hit))*p.yz;
        p.x+=.07*w*sin(t);
    }else if(b==24){
        float front=clamp(3.5*p.z,-1.,1.);
        float step=sin(1.624*t+1.38*clamp(7.*p.x,-1.,1.)+.78*front);
        float a=.32*step-.48*front*hit;
        p.y+=.064*sin(t*1.84+p.z)+w*(.22*hit+.125*step);
        p.yz=rot(a*w)*(p.yz-vec2(.126,.576*front))+vec2(.126,.576*front);
        p.z+=w*(.141*front*hit+.071*step);
    }else if(b==25){
        p.xy+=w*vec2(.244*wave,.185*cos(1.173*t+p.z));
    }else if(b==26){
        p.x+=w*.162*sin(t*.79+p.y);
        p.z+=w*(.46*hit-.13*wave);
        p.y-=w*(.43*hit-.17*sin(t));
    }else if(b==27){
        float foot=sin(t*1.67+side*1.34+4.36*p.z);
        p.y+=w*(.13*foot+.09)+(.076+.26*hit)*(1.-w);
        p.xz=rot(side*w*(.08*wave+.18*hit))*p.xz;
    }else if(b==28){
        p.yz=rot((p.y<.13?-.19:.049)*sin(t)+.24*hit+.13*wave*w)*p.yz;
        p.x+=w*(side*.104*wave+.027);
        p.z+=.124*w*sin(t*.978+side);
    }else if(b==29){
        p.z+=.683*hit*w+.15*w*cos(t);
        p.y+=w*(.12*wave-.39*hit);
        p.x+=.089*sin(2.*t+p.z)*sign(p.z)*side;
    }else if(b==30){
        float a=sin(5.31*p.z+6.71*p.x+3.07*p.y+1.61*t);
        float c=cos(7.31*p.y+4.03*p.z-t*1.33);
        p+=w*n*(.036*a+.021*c+.01*sin(14.*p.y+3.*t));
        p.y+=w*.053*sin(3.*p.x+t*1.34);
        p.x+=w*.079*cos(2.79*p.z-1.7*t);
    }else if(b==31 && Palette.w==193.){
        float phi=atan(p.z,p.x+.0001);
        float pulse=sin(4.*phi-2.45*t+7.61*p.y);
        float gust=sin(2.17*t-8.31*p.y+2.*phi);
        float lift=.063*pulse+.033*cos(3.15*t-11.1*p.y+5.*phi);
        p.xz=rot(w*(.154*gust+.112*pulse))*p.xz;
        p.xz+=w*vec2(.052*sin(1.66*t-8.8*p.y),.043*gust);
        p.y+=w*lift;
    }else if(b==31){
        float d=length(p.xz);
        float phi=atan(p.z,p.x+.0001);
        float k=sin(p.y*5.79+3.*phi-t*2.64)+.5*cos(9.7*p.y-7.*phi-t*4.17);
        p.xz*=1.+.081*w*k;
        p.xz+=w*vec2(.057*sin(3.6*p.y+2.07*t),.062*cos(3.1*p.y-1.68*t));
        p.y+=w*(.131*sin(5.*phi+1.42*t+p.y)+.046*k);
    }
    // When a silhouette burns through, the illuminated rim survives for a beat.
    p+=end*end*.092*n;
    pos=(ModelViewMat*vec4(p,1.)).xyz;
    gl_Position=ProjMat*vec4(pos,1.);
    mat3 basis=mat3(ModelViewMat);
    vec3 cofactor=vec3(dot(basis[0],basis[0]),dot(basis[1],basis[1]),dot(basis[2],basis[2]));
    eyeNormal=basis*(n/max(cofactor,vec3(.000001)));
    local=Position;
    pigment=Color.rgb;
    st=UV0;
    materialId=UV2.x&31;
}
