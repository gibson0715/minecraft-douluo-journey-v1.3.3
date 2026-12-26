#version 150
in vec4 tint;
in vec2 uv;
flat in float extent;
out vec4 fragColor;

void main() {
    vec2 r = vec2(max(abs(uv.x)-extent,0.0), uv.y);
    float d = dot(r,r);
    if (d > 1.0) discard;
    float core = exp(-d*55.);
    float aura = max(0., exp(-d*4.4)-.0123);
    vec3 light = mix(tint.rgb, vec3(1.), core * .32);
    fragColor = vec4(light, min(1.,tint.a * (.38 * aura + .86 * core)));
}
