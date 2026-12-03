#version 450
layout(push_constant) uniform PC {
    vec4 uv_rect;    // x0, y0, dx, dy in [0..1] source texture coords
    vec4 tex_params; // xy = 1.0 / src_size, z = peak (-1.0 / mix(8.0, 5.0, sharp)), w = cas_on (1.0 or 0.0)
    vec4 uv_clamp;   // min_u, min_v, max_u, max_v (half-texel inset within crop rect)
} pc;
layout(location = 0) out vec2 v_uv;
void main() {
    vec2 p = vec2((gl_VertexIndex << 1) & 2, gl_VertexIndex & 2);
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
    v_uv = pc.uv_rect.xy + p * pc.uv_rect.zw;
}
