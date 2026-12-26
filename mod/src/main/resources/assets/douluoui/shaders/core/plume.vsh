#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Rise;
uniform float Opacity;
out vec2 localUV;
flat out vec4 radiance;
flat out float beam;

void main(){
    int q=gl_VertexID & 3;
    vec2 uv=vec2((q==0 || q==3)?-1.:1.,q<2?-1.:1.);
    localUV=uv;
    int id=int(Rise.w+.5);
    float t=Rise.x*.131;
    float bone=floor(UV0.x);
    float noise=fract(UV0.x)*2.0833333;
    float seed=fract(float(gl_VertexID/4)*.61803399);
    float f=seed*8.87+noise*13.72;
    float wave=sin(t*(1.+seed)+f);
    float b=Color.a*1.76;
    vec3 p=Position;
    if(bone>.5){
        if(id==1){
            p.x+=.09*sin(.8*t+p.y+bone*.94);
            p.z+=.26*sin(t+bone*.12+p.y*.89);
        }else if(id==2 || id==8){
            float w=sin(.69*t+p.x*.93+p.y*1.1);
            p.y+=.081*w;p.x+=.063*sin(.76*t+p.y);p.z+=.138*w;
            if(bone>=4. && bone<10.)b*=.78+.43*sin(t*4.35+bone*.53);
            if(bone>=10.)p.y+=.098*sin(t+bone*1.319);
        }else if(id==3){
            if(bone<3.){
                p.y+=.119*abs(p.x)*sin(.91*t+.54*abs(p.x));
                p.z+=.124*p.x*sin(t+.46*abs(p.x));
            }else if(bone<9.){
                p.y+=.105*sin(t+.63*bone+p.x*.65);
                p.z+=.16*sin(t+p.x*.62+bone);
            }else{
                p.y+=.051*sin(t+bone*.86);
                p.x+=p.y*.046*sin(t*.71+bone*.88);
            }
        }else if(id==4 || id==9 || id==16){
            if(bone==1.){
                float k=max(0.,-p.x-1.31);
                p.y+=k*.147*sin(t-.34*k);p.z+=k*.224*sin(t*.9-.37*k);
            }else if(bone<6.){
                p.x+=.189*sin(t+bone*2.9123)*max(0.,-p.y);
                p.y+=.128*sin(t+1.12+bone*2.8997)*max(0.,-p.y);
            }else if(bone==6.)p.y+=.054*sin(t-.43);
            else p.z+=.14*sin(t*1.08+.59*bone)*abs(p.y);
        }else if(id==5){
            if(bone<=7.){
                b*=.57;
                p+=vec3(.048*sin(t+bone),.094*sin(t+bone*.81),.13*sin(t+bone*.4));
            }else{
                p.y+=.12*sin(t+p.x*1.6+bone*.29);
                p.z+=.163*sin(1.21*t+p.x*1.63+bone*.61);
            }
        }else if(id==6 && bone<=6.){
            float layer=mod(bone-1.,3.);
            p.y+=.101*abs(p.x)*sin(t+.77*layer+.4*abs(p.x));
            p.z+=.148*abs(p.x)*sin(.77*t+.98*layer);
        }else if(id==7){
            float h=max(0.,p.y+1.43);
            p.x+=h*.047*sin(.55*t+.594*bone-.32*h);
            p.z+=.067*h*sin(.59*t+.26*bone);
        }else if(id==10){
            float k=(mod(bone,2.)>.5?1.:-1.)*.157*t;
            p.xy=mat2(cos(k),sin(k),-sin(k),cos(k))*p.xy;
            p.z+=.16*sin(t+bone*.51);
        }else if(id==11 && bone<10.){
            float w=sin(t+bone*2.502);
            p+=vec3(.067*w,.147*w*max(0.,-p.y),.256*w*max(0.,-p.y));
        }else if(id==12){
            float v=sin(t+bone*.41-p.y*.86);
            if(bone>=7.)p.y+=.114*v;
            else {p.x+=.181*v;p.z+=.156*sin(t+p.x);}
        }else if(id==13){
            float a=.113*t;
            p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xz;
            if(bone>=10.)p.y+=.117*sin(t+.38*bone+p.x*.83);
            else b*=.83+.23*sin(1.3*t-.69*bone);
        }else if(id==14){
            float v=sin(.72*t+.29*bone),r=length(p.xy);
            p.yz+=vec2(.061,.121)*r*v;
        }else if(id==15){
            if(bone<=2.){
                p.y+=.116*abs(p.x)*sin(t*1.83+.36*abs(p.x));
                p.z+=.174*abs(p.x)*sin(t*2.05);
            }else if(bone==5. || bone==6.){
                p.y+=.09*sin(t+bone*2.93);p.x+=.062*sin(.87*t+bone);
                if(bone==6.)b*=.52;
            }
        }
    }
    float miss=max(1.-Rise.y,Rise.z);
    p.x+=.0065*wave;p.z+=.012*sin(t*.86+f);
    if(miss>0.){
        float e=clamp(miss*(.76+seed*.49),0.,1.);
        float a=f*3.1+t+miss*2.;
        p.x=p.x*(1.-.64*e)+sin(a)*e*(1.3+noise);
        p.z=p.z*(1.-e)+cos(a)*e*1.63;
        p.y=p.y*(1.-e)-e*(Rise.z>0.?1.4-seed*4.2:1.85+seed*.93)+e*sin(f*3.82)*.69;
    }
    vec4 eye=ModelViewMat*vec4(p,1.);
    float distance=-eye.z;
    float sweep=sin(p.y*2.2+p.x*1.4-.73*t+.3*p.z)*.5+.5;
    beam=pow(sweep,16.)*.42+pow(.5+.5*wave,18.)*.18;
    float size=(.041+.012*b)*UV0.y;
    vec2 o=uv*max(size,distance*.0017);
    eye.xy+=o;
    gl_Position=ProjMat*eye;
    vec3 light=Color.rgb;
    // A rich inner colour, a moving line of high light and subpixel sparks.
    float energy=(.63+b*.83+.12*wave);
    radiance=vec4(light*(.68+beam*.64)*energy,
       smoothstep(1.05,2.3,distance)*Opacity*smoothstep(.0,.75,Rise.y)*(1.-Rise.z)*(.66+.28*b));
}
