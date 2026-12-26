"""Small untextured core-shader materials, usable directly by Photon 1.1.17 on Fabric 1.20.1."""
import json
from pathlib import Path
folder=Path(__file__).resolve().parents[2]/'mod/src/main/resources/assets/photon/shaders/core/douluo'
folder.mkdir(exist_ok=True,parents=True)
def save(name,s):(folder/name).write_text(s.strip()+'\n',encoding='utf8')
def mat(key):
    return {"name":key,"type":"matrix4x4","count":16,"values":[float(i%5==0)for i in range(16)]}
def program(vertex,name,atts,samplers=(),uniforms=(),add=True):
    desc=dict(blend=dict(func="add",srcrgb="srcalpha",dstrgb="1-srcalpha"),
        vertex='photon:douluo/'+vertex,fragment='photon:douluo/'+name,attributes=atts,
        samplers=[dict(name=n)for n in samplers],uniforms=[mat('ModelViewMat'),mat('ProjMat'),*uniforms])
    save(name+'.json',json.dumps(desc,indent=2))
def write():
    save('ph_spirit.vsh',"""#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec4 tint;
out vec2 uv;
void main() {
    gl_Position=ProjMat*ModelViewMat*vec4(Position,1.);
    uv=UV0*2.-1.;
    tint=vec4(Color.rgb*(.994+.006*clamp(float(UV2.x)*.00417,0.,1.)),Color.a);
}""")
    functions="""#version 150
in vec4 tint;
in vec2 uv;
out vec4 fragColor;
float G(float x,float k){return exp(-x*x*k);}
float H(float x,float y,float v){return 1.-smoothstep(x,y,abs(v));}
void main(){
    vec2 p=uv;
    float r=length(p);
    float a=atan(p.y,p.x);
    float strength=0.;
    float hot=0.;
"""
    tails="""
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}"""
    surfaces={
    'pearl':"""    float z=sqrt(max(0.,1.-r*r));
    vec3 n=vec3(p,z);
    float s=dot(n,normalize(vec3(-.37,.52,.73)));
    float rim=G(r-.814,1840.)+.54*G(r-.81,125.);
    float shell=.5+.5*sin(23.*(z+.082*sin(4.*a+z*7.))+cos(a*3.+z*3.));
    float inner=G(r-.54-.065*sin(a*3.+8.*r),1650.);
    hot=pow(max(0.,s),87.)+.21*rim+.25*inner;
    strength=.078+.68*rim+.21*shell*shell+.41*inner+hot;""",
    'wave':"""    float needle=sin(11.*a+23.*r)*sin(5.*a-7.*r);
    float edge=.786+.039*needle+.015*sin(23.*a);
    hot=G(r-edge,4610.);
    strength=hot*.89+.33*G(r-edge,250.)+.36*G(r-edge*.86,1900.)*smoothstep(-.4,.2,needle);""",
    'foil':"""    float w=pow(max(0.,1.-abs(p.x)),.62);
    float y=(p.y-.46*p.x*p.x+.18)/max(.021,w);
    float fine=.5+.5*cos(100.*y+5.*p.x+sin(11.*p.x));
    hot=G(y+.078,2070.);strength=hot+.57*G(y,55.)+.14*G(y,.39)*fine;""",
    'lance':"""    float stem=1.-abs(p.x);
    hot=G(p.y/(.08+stem),900.);
    strength=hot+.68*G(p.y,42.)*stem+.46*G(r,25.)+.76*G(p.x,2990.)*G(p.y,16.);""",
    'flake':"""    vec2 q=vec2(cos(mod(a+.5236,1.0472)-.5236),sin(mod(a+.5236,1.0472)-.5236))*r;
    hot=H(.007,.025,q.y);
    float pair=min(abs(q.x-abs(q.y)*.94-.307),abs(q.x-abs(q.y)*.94-.539));
    strength=.72*hot+.81*H(.009,.027,pair)*H(.11,.17,q.y)+G(r,13.)+.18*G(q.y,53.);""",
    'ember':"""    float flow=.64+.36*sin(6.*p.y+9.*p.x);
    float air=.18*sin(5.4*p.y)*smoothstep(.31,-.78,p.y);
    float d=length(vec2((p.x+air)*(2.1-.77*p.y),p.y-.09));
    hot=G(d,18.);
    strength=G(d,2.)*flow+.74*hot+.57*G(d-.58,117.)*flow*(1.-abs(p.y));""".replace("smoothstep(.31,-.78,p.y)","(1.-smoothstep(-.78,.31,p.y))"),
    'halo':"""    float bit=fract((a+3.141593)*3.819719);
    float line=H(.009,.022,r-.752)+.3*H(.003,.013,r-.69);
    float markers=H(.017,.044,bit-.5)*H(.027,.094,r-.724);
    hot=.46*line+.39*markers;
    strength=line+.45*G(r-.762,185.)+markers+G(r-.51,2200.)*smoothstep(.0,.61,cos(a*4.));""",
    'petal':"""    vec2 q=vec2(abs(p.x),p.y);
    float line=q.x*1.73+.61*q.y*q.y-.53+.164*p.y;
    hot=H(.013,.039,line)+.41*H(.003,.017,q.x);
    strength=hot+.43*G(line,7.)+.34*H(.05,.6,line)*(1.-smoothstep(.0,.06,line));""",
    'arc':"""    float x=p.x;
    float q=abs(p.y-.13*sin(7.*x)*cos(5.*x)-.064*sin(23.*x)-.02*sin(49.*x));
    hot=H(.004,.017,q);strength=hot+.73*G(q,344.)+.32*G(q,19.);""",
    'star':"""    hot=G(r,122.);
    vec2 v=abs(p);
    strength=.89*hot+.60*G(r,7.)+.7*exp(-27.*min(v.x,v.y))*G(r,4.2)+.55*G(v.x-v.y,1870.)*G(r,12.);"""
    }
    for key,formula in surfaces.items():
        program('ph_spirit','ph_'+key,['Position','UV0','Color','UV2'])
        save('ph_'+key+'.fsh',functions+formula+tails)
if __name__=='__main__':write()
