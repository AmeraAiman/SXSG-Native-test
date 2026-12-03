#version 450
layout(set = 0, binding = 0) uniform sampler2D u_tex;
layout(push_constant) uniform PC {
    vec4 uv_rect;
    vec4 tex_params;
    vec4 uv_clamp;
} pc;
layout(location = 0) in vec2 v_uv;
layout(location = 0) out vec4 o_col;
void main() {
    vec2 uv = clamp(v_uv, pc.uv_clamp.xy, pc.uv_clamp.zw);
    vec3 e = texture(u_tex, uv).rgb;
    if (pc.tex_params.w < 0.5) {
        o_col = vec4(e, 1.0);
        return;
    }
    vec2 d = pc.tex_params.xy;
    vec3 b = texture(u_tex, clamp(v_uv + vec2(0.0, -d.y), pc.uv_clamp.xy, pc.uv_clamp.zw)).rgb;
    vec3 l = texture(u_tex, clamp(v_uv + vec2(-d.x, 0.0), pc.uv_clamp.xy, pc.uv_clamp.zw)).rgb;
    vec3 r = texture(u_tex, clamp(v_uv + vec2( d.x, 0.0), pc.uv_clamp.xy, pc.uv_clamp.zw)).rgb;
    vec3 h = texture(u_tex, clamp(v_uv + vec2(0.0,  d.y), pc.uv_clamp.xy, pc.uv_clamp.zw)).rgb;
    vec3 mn = min(min(min(b, l), min(r, h)), e);
    vec3 mx = max(max(max(b, l), max(r, h)), e);
    vec3 amp = sqrt(clamp(min(mn, 1.0 - mx) / max(mx, vec3(1e-5)), 0.0, 1.0));
    vec3 w = amp * pc.tex_params.z;
    vec3 col = clamp((e + (b + l + r + h) * w) / (1.0 + 4.0 * w), 0.0, 1.0);
    o_col = vec4(col, 1.0);
}
