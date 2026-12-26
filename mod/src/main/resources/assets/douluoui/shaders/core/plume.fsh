#version 150
in vec2 localUV;
flat in vec4 radiance;
flat in float beam;
out vec4 fragColor;
void main() {
    float d=dot(localUV,localUV);
    if(d>=1.)discard;
    float f=exp(-d*4.1);
    float core=exp(-d*36.);
    float alpha=radiance.a*(.64*f+.40*core);
    vec3 light=radiance.rgb*(.7+.37*f+core*.4)+vec3(beam*core*.81);
    fragColor=vec4(light,clamp(alpha,0.,1.));
}
