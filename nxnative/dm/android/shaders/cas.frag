#version 450
layout(set = 0, binding = 0) uniform sampler2D u_tex;
layout(push_constant) uniform PC {
    vec4 dst_ndc;
    vec4 uv_rect;
    vec4 src_params;
    vec4 uv_clamp;
    vec4 fsr_params;
} pc;
layout(location = 0) in vec2 v_uv;
layout(location = 0) out vec4 o_col;

vec3 sample_src(vec2 uv) {
    return texture(u_tex, clamp(uv, pc.uv_clamp.xy, pc.uv_clamp.zw)).rgb;
}

float fsr_luma(vec3 c) {
    return c.g * 0.5 + (c.r + c.b) * 0.25;
}

vec3 apply_rcas(vec3 e, vec3 b, vec3 d, vec3 f, vec3 h, float sharp) {
    float bL = fsr_luma(b), dL = fsr_luma(d), eL = fsr_luma(e), fL = fsr_luma(f), hL = fsr_luma(h);
    float nz = 0.25 * (bL + dL + fL + hL) - eL;
    float mxL = max(max(bL, dL), max(eL, max(fL, hL)));
    float mnL = min(min(bL, dL), min(eL, min(fL, hL)));
    float nzf = 1.0 - 0.5 * clamp(abs(nz) / max(mxL - mnL, 1e-4), 0.0, 1.0);
    vec3 mn4 = min(min(b, d), min(f, h));
    vec3 mx4 = max(max(b, d), max(f, h));
    vec3 hitMin = min(mn4, e) / max(4.0 * mx4, vec3(1e-5));
    vec3 hitMax = (1.0 - max(mx4, e)) / max(4.0 * (1.0 - mn4), vec3(1e-5));
    float limit = min(min(min(hitMin.r, hitMin.g), hitMin.b), min(min(hitMax.r, hitMax.g), hitMax.b));
    limit = min(limit, 0.1875);
    float w = -limit * sharp * nzf;
    return clamp((e + (b + d + f + h) * w) / (1.0 + 4.0 * w), 0.0, 1.0);
}

void easu_set(inout vec2 dir, inout float len, float w, float lU, float lL, float lC, float lR, float lD) {
    float dirX = lR - lL;
    float lenX = clamp(abs(dirX) / max(max(abs(lR - lC), abs(lC - lL)), 1e-4), 0.0, 1.0);
    lenX *= lenX;
    float dirY = lD - lU;
    float lenY = clamp(abs(dirY) / max(max(abs(lD - lC), abs(lC - lU)), 1e-4), 0.0, 1.0);
    lenY *= lenY;
    dir += vec2(dirX, dirY) * w;
    len += (lenX + lenY) * 0.5 * w;
}

void easu_tap(inout vec3 aC, inout float aW, vec2 off, vec2 f, vec2 dir, vec2 len2, float lob, float clp, vec3 c) {
    vec2 v = off - f;
    vec2 rv = vec2(v.x * dir.x + v.y * dir.y, -v.x * dir.y + v.y * dir.x) * len2;
    float d2 = min(dot(rv, rv), clp);
    float wB = 0.4 * d2 - 1.0;
    float wA = lob * d2 - 1.0;
    wB *= wB;
    wA *= wA;
    wB = (25.0 / 16.0) * wB - (25.0 / 16.0 - 1.0);
    float w = wB * wA;
    aC += c * w;
    aW += w;
}

void main() {
    if (pc.fsr_params.y < 0.5) {
        o_col = vec4(sample_src(v_uv), 1.0);
        return;
    }
    vec2 d = pc.src_params.zw;
    if (pc.fsr_params.y < 1.5) {
        vec3 e = sample_src(v_uv);
        vec3 b = sample_src(v_uv + vec2(0.0, -d.y));
        vec3 l = sample_src(v_uv + vec2(-d.x, 0.0));
        vec3 r = sample_src(v_uv + vec2( d.x, 0.0));
        vec3 h = sample_src(v_uv + vec2(0.0,  d.y));
        o_col = vec4(apply_rcas(e, b, l, r, h, pc.fsr_params.x), 1.0);
        return;
    }
    vec2 pp = v_uv * pc.src_params.xy - 0.5;
    vec2 fp = floor(pp);
    vec2 f = pp - fp;
    vec2 p0 = (fp + 0.5) * d;

    vec3 cb = sample_src(p0 + vec2( 0.0, -d.y));
    vec3 cc = sample_src(p0 + vec2( d.x, -d.y));
    vec3 ce = sample_src(p0 + vec2(-d.x,  0.0));
    vec3 cf = sample_src(p0);
    vec3 cg = sample_src(p0 + vec2( d.x,  0.0));
    vec3 ch = sample_src(p0 + vec2(2.0 * d.x, 0.0));
    vec3 ci = sample_src(p0 + vec2(-d.x,  d.y));
    vec3 cj = sample_src(p0 + vec2( 0.0,  d.y));
    vec3 ck = sample_src(p0 + vec2( d.x,  d.y));
    vec3 cl = sample_src(p0 + vec2(2.0 * d.x, d.y));
    vec3 cn = sample_src(p0 + vec2( 0.0, 2.0 * d.y));
    vec3 co = sample_src(p0 + vec2( d.x, 2.0 * d.y));

    float bL = fsr_luma(cb), cL = fsr_luma(cc), eL = fsr_luma(ce), fL = fsr_luma(cf);
    float gL = fsr_luma(cg), hL = fsr_luma(ch), iL = fsr_luma(ci), jL = fsr_luma(cj);
    float kL = fsr_luma(ck), lL = fsr_luma(cl), nL = fsr_luma(cn), oL = fsr_luma(co);

    vec2 dir = vec2(0.0);
    float len = 0.0;
    easu_set(dir, len, (1.0 - f.x) * (1.0 - f.y), bL, eL, fL, gL, jL);
    easu_set(dir, len,        f.x  * (1.0 - f.y), cL, fL, gL, hL, kL);
    easu_set(dir, len, (1.0 - f.x) *        f.y , fL, iL, jL, kL, nL);
    easu_set(dir, len,        f.x  *        f.y , gL, jL, kL, lL, oL);

    float dir2 = dot(dir, dir);
    bool z = dir2 < 1e-5;
    dir = z ? vec2(1.0, 0.0) : dir * inversesqrt(dir2);
    len = z ? 0.0 : len * len;
    float stretch = 1.0 / max(max(abs(dir.x), abs(dir.y)), 1e-4);
    vec2 len2 = vec2(1.0 + (stretch - 1.0) * len, 1.0 - 0.5 * len);
    float lob = 0.5 - 0.29 * len;
    float clp = 1.0 / lob;

    vec3 aC = vec3(0.0);
    float aW = 0.0;
    easu_tap(aC, aW, vec2( 0.0, -1.0), f, dir, len2, lob, clp, cb);
    easu_tap(aC, aW, vec2( 1.0, -1.0), f, dir, len2, lob, clp, cc);
    easu_tap(aC, aW, vec2(-1.0,  0.0), f, dir, len2, lob, clp, ce);
    easu_tap(aC, aW, vec2( 0.0,  0.0), f, dir, len2, lob, clp, cf);
    easu_tap(aC, aW, vec2( 1.0,  0.0), f, dir, len2, lob, clp, cg);
    easu_tap(aC, aW, vec2( 2.0,  0.0), f, dir, len2, lob, clp, ch);
    easu_tap(aC, aW, vec2(-1.0,  1.0), f, dir, len2, lob, clp, ci);
    easu_tap(aC, aW, vec2( 0.0,  1.0), f, dir, len2, lob, clp, cj);
    easu_tap(aC, aW, vec2( 1.0,  1.0), f, dir, len2, lob, clp, ck);
    easu_tap(aC, aW, vec2( 2.0,  1.0), f, dir, len2, lob, clp, cl);
    easu_tap(aC, aW, vec2( 0.0,  2.0), f, dir, len2, lob, clp, cn);
    easu_tap(aC, aW, vec2( 1.0,  2.0), f, dir, len2, lob, clp, co);

    vec3 mn4 = min(min(cf, cg), min(cj, ck));
    vec3 mx4 = max(max(cf, cg), max(cj, ck));
    vec3 e = clamp(aC / max(aW, 1e-5), mn4, mx4);

    vec3 bn = mix(cb, cc, f.x);
    vec3 hn = mix(cn, co, f.x);
    vec3 dn = mix(ce, ci, f.y);
    vec3 fn = mix(ch, cl, f.y);
    o_col = vec4(apply_rcas(e, bn, dn, fn, hn, pc.fsr_params.x), 1.0);
}
