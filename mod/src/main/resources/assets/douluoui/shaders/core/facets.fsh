#version 150
in vec4 dye;
in vec3 eye;
out vec4 fragColor;

void main() {
    vec3 e = normalize(-eye);
    vec3 n = normalize(cross(dFdx(eye),dFdy(eye)));
    vec3 key = normalize(vec3(-.46,.82,.55));
    vec3 reflected = reflect(-e,n);
    float side = 1. - clamp(abs(dot(n,e)),0.,1.);
    float rim = side * side * side;
    float sky = clamp(.48 + n.y * .36 + n.z * .09, .1, 1.);
    float a = max(0.,dot(n,key));
    float jewel = smoothstep(.04,.3,dye.b-dye.r*.67);
    float metal = max(jewel, smoothstep(.37,.67,dye.r-dye.b));
    float lobe = pow(max(0.,dot(reflected,key)),22.) * (.035+.24*metal);
    float band = smoothstep(.94,.994,abs(dot(reflected,normalize(vec3(.86,.23,.28)))));
    vec3 color = dye.rgb * (.735+.32*sky+.155*a);
    color += (.32 + .68*metal) * rim * vec3(.07,.19,.29);
    color += lobe * vec3(1.,.91,.92) + band * .135 * metal * vec3(.53,.75,1.);
    fragColor=vec4(min(vec3(1.),color),dye.a);
}
