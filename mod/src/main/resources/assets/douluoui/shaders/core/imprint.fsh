#version 150
// Temporary marks projected onto actual block or liquid surfaces.
// The vertex pass carries the same compact position/colour/light fields as the membrane.
in vec4 tint;
in vec2 p;
flat in int kind;
flat in float life;
out vec4 fragColor;
const float TAU=6.2831853;
float sat(float x){return clamp(x,0.,1.);}
float wave(float d,float w,float aa){return (1.-smoothstep(w,w+aa,abs(d)))*min(1.,2.*w/aa);}
float noise1(vec2 x){
    vec3 t=fract(vec3(x.xyx)*vec3(.0417,.073,.043));
    t+=dot(t,t.zxy+19.4);
    return fract((t.x+t.y)*t.z);
}
float ash(vec2 x){
    vec2 i=floor(x),f=fract(x);
    f=f*f*(3.-2.*f);
    return mix(mix(noise1(i),noise1(i+vec2(1.,0.)),f.x),
               mix(noise1(i+vec2(0.,1.)),noise1(i+1.),f.x),f.y);
}
void main(){
    float r=length(p),u=life;
    float d=clamp(fwidth(r),.002,.07);
    float a=atan(p.y,p.x+.00001);
    float t=a/TAU;
    float run=1.-pow(1.-u,4.);
    float edge=(1.-smoothstep(.77,.985,r))*smoothstep(.0,.17,run)
               *(1.-smoothstep(.49,1.,u));
    float front=1.-smoothstep(.74*run+.08,run+.16,r);
    float grime=ash(p*11.);
    float flake=ash(p*24.);
    float b=r+.035*(grime-.5);
    float v=0.;
    vec3 rgb=tint.rgb;
    if(kind==1 || kind==13){
        float pulse=sin(33.*r-19.*u+t*3.)*.4;
        float ripples=wave(r-.18-.85*run,.012,d)+.62*wave(r-.88*u,.016,d);
        ripples+=.56*wave(r-.57*u+.02*pulse,.008,d);
        v=clamp(.16*front+(.54+.32*grime+.16*pulse)*ripples,0.,1.);
        rgb=mix(vec3(.013,.136,.18),vec3(.59,.945,1.),sat(.27+1.07*ripples));
        if(kind==13)rgb=mix(rgb,vec3(.96,.98,1.),.42);
    }else if(kind==3){
        // Six ice-dendrite stems, with alternating secondary branches.
        float cell=(fract(t*6.+.5)-.5)*TAU/6.;
        float x=cos(cell)*r,y=abs(sin(cell)*r);
        float fork=abs(fract((x-y)*5.4)-.5)/5.4;
        float crystal=max(wave(y,.011,d),wave(fork,.006,d)*(1.-smoothstep(.044,.16,y)));
        float rough=smoothstep(.36,.79,grime*.62+flake*.38);
        v=(.21+.26*rough+.69*crystal)*front;
        rgb=mix(vec3(.13,.49,.84),vec3(.91,1.,1.),sat(crystal+.42*rough));
    }else if(kind==2 || kind==5 || kind==6 || kind==4 || kind==10){
        // Forked fractures. Lightning decays quickly. Fire cools into a dark scorch.
        float spokes=kind==2?11.:kind==6?7.:kind==10?4.:9.;
        float w=fract((t+.009*grime+.012*flake)*spokes+.5)-.5;
        float split=abs(w)*max(.09,r)*TAU/spokes;
        float ink=wave(split,.007+.011*(1.-r),d);
        float branch=wave(abs(split-.30*abs(fract(r*4.)-.5)),.005,d)*.64;
        float crack=max(ink,branch*grime);
        if(kind==4 || kind==10){
            float cut=abs(p.y-.32*p.x*p.x+.026);
            if(kind==10)cut=abs(fract(4.2*(p.y-.14*p.x*p.x)+.5)-.5)*.24;
            crack=wave(cut,.013,d)*(kind==10?1.-smoothstep(.26,.43,abs(p.y)):1.);
        }
        float hot=(1.-smoothstep(.01,kind==6?.48:.72,u));
        vec3 flame=kind==2?mix(vec3(.83,.048,.002),vec3(1.,.74,.079),hot):
                   kind==6?vec3(.38,.82,1.):tint.rgb;
        float ring=wave(b-.61,.021,d)*.49;
        float glow=(kind==2?.48*grime+ring:.0)+crack;
        float mark=1.-smoothstep(.06,.84,b+.15*flake);
        rgb=mix(vec3(.042,.022,.032),flame,sat(glow*hot));
        v=sat(mark*(kind==2?.88:.31)+crack*.81+glow*hot*.3)*front;
    }else{
        // Petals, poison stains, web segments and seal rings stay translucent.
        float petal=.38+.31*abs(cos(a*3.+u*.5));
        float curve=kind==9?petal:kind==11?.41+.025*cos(10.*a):.38+.18*grime;
        float trail=wave(r-curve,.022,d)*.67;
        if(kind==11)trail=max(trail,max(wave(r-curve*1.6,.013,d),wave(sin(5.*a)*r,.018,d)));
        if(kind==8)trail=max(wave(b-.68,.024,d),wave(r-.54,.01,d));
        rgb=mix(tint.rgb*.24,tint.rgb,trail+.19*grime);
        v=(trail+.23*grime+.10)*front;
    }
    float opacity=sat(edge*v*tint.a);
    if(opacity<.004)discard;
    fragColor=vec4(rgb,opacity);
}
