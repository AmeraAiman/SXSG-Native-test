"""Regression tests for opt28 cross-device thermals, UV-safe FP16 relaxation, and SXSG startup defaults."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csrc  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
PERF_SRC = ROOT / 'nxnative/dm/android/perf_android.c'
SHADER_SRC = ROOT / 'nxnative/dm/android/gfx_vk_shader.c'
FRONT_SRC = ROOT / 'nxnative/dm/android/front_android.c'


class TestOpt28ThermalADPF(unittest.TestCase):
    def test_thermal_backoff_hysteresis_and_gpu_clamp(self):
        cc = shutil.which('cc') or shutil.which('clang')
        if not cc:
            self.skipTest('a C compiler is required')
        src = PERF_SRC.read_text(encoding='utf-8')
        body = csrc.between(
            src,
            'static int64_t g_work_start;',
            '// This is game content with a controllable frame rate',
        )
        harness = r'''
#include <assert.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef struct APerformanceHintManager APerformanceHintManager;
typedef struct APerformanceHintSession APerformanceHintSession;
typedef struct AWorkDuration AWorkDuration;

static int mock_soc = -1000, mock_bat = -1000, mock_prog = 0;
static int64_t mock_now = 1000000000ll;
static int64_t last_target = -1, last_total = -1, last_cpu = -1, last_gpu = -1;
static int update_calls = 0;

static int mock_update(APerformanceHintSession *s, int64_t target) {
    (void)s; last_target = target; update_calls++; return 0;
}
static int mock_report(APerformanceHintSession *s, int64_t dur) {
    (void)s; last_total = dur; return 0;
}
static int mock_report2(APerformanceHintSession *s, AWorkDuration *w) {
    (void)s; (void)w; return 0;
}
static void mock_wd_start(AWorkDuration *w, int64_t v) { (void)w; (void)v; }
static void mock_wd_total(AWorkDuration *w, int64_t v) { (void)w; last_total = v; }
static void mock_wd_cpu(AWorkDuration *w, int64_t v) { (void)w; last_cpu = v; }
static void mock_wd_gpu(AWorkDuration *w, int64_t v) { (void)w; last_gpu = v; }
static int mock_increase(APerformanceHintSession *s, bool c, bool g, const char *n) {
    (void)s; (void)c; (void)g; (void)n; return 0;
}

static struct {
    int (*update)(APerformanceHintSession *, int64_t);
    int (*report)(APerformanceHintSession *, int64_t);
    int (*report2)(APerformanceHintSession *, AWorkDuration *);
    void (*wd_start)(AWorkDuration *, int64_t);
    void (*wd_total)(AWorkDuration *, int64_t);
    void (*wd_cpu)(AWorkDuration *, int64_t);
    void (*wd_gpu)(AWorkDuration *, int64_t);
    int (*increase)(APerformanceHintSession *, bool, bool, const char *);
} H = { mock_update, mock_report, mock_report2, mock_wd_start, mock_wd_total, mock_wd_cpu, mock_wd_gpu, mock_increase };

static APerformanceHintSession *g_hint = (APerformanceHintSession *)1;
static AWorkDuration *g_wd = (AWorkDuration *)1;
static int64_t g_hint_target = 0;
static int64_t g_gpu_mean = 0;
static uint64_t g_game_period = 0;
static int g_soc_c = -1000, g_bat_c = -1000;
static int64_t g_temp_ts = -10000000000ll;

static void dm_android_temps(int *soc, int *bat) { *soc = mock_soc; *bat = mock_bat; }
static int dm_program_index(void) { return mock_prog; }
static int64_t perf_now(void) { return mock_now; }
static int shown_late(void);
static void gpu_turbo(void) {}
static void hint_init(int64_t p) { if (!g_hint_target) g_hint_target = p; }
static void hint_threads_scan(int32_t self) { (void)self; }
#define LOG(...) do { if (0) printf(__VA_ARGS__); } while (0)
''' + csrc.PACING_INCLUDE + body + r'''
static void step_temps(int soc, int bat, int64_t p) {
    mock_soc = soc; mock_bat = bat;
    g_game_period = (uint64_t)p;
    mock_now += 3000000000ll;
    dm_perf_frame((double)p / 1e9 + 1e-12);
}

int main(void) {
    unsetenv("DM_FPS_PIN"); unsetenv("DM_ADAPTIVE_FPS");
    mock_prog = 0; // Shadow

    // 1. 60 FPS thermal progression must NEVER stay at tier 0 when SoC heats up
    int64_t p60 = 16666667ll;
    g_hint_target = p60;
    step_temps(65, 36, p60);
    assert(g_hint_target == p60);
    step_temps(72, 36, p60);
    assert(g_hint_target == p60 * 115 / 100); // tier 1
    step_temps(78, 36, p60);
    assert(g_hint_target == p60 * 135 / 100); // tier 2
    step_temps(84, 36, p60);
    assert(g_hint_target == p60 * 160 / 100); // tier 3

    // Hysteresis holds tier 3 until below soc_hi - 6 (76 C)
    step_temps(77, 36, p60);
    assert(g_hint_target == p60 * 160 / 100);
    step_temps(75, 36, p60);
    assert(g_hint_target == p60 * 135 / 100); // drops to tier 2
    step_temps(69, 36, p60);
    assert(g_hint_target == p60 * 115 / 100); // drops to tier 1
    step_temps(55, 35, p60);
    assert(g_hint_target == p60);             // back to tier 0

    // 2. 120 FPS thermal tiers (65 / 72 / 78 C) and cap at 16.67 ms at tier 3
    int64_t p120 = 8333333ll;
    g_hint_target = p120;
    step_temps(67, 36, p120);
    assert(g_hint_target == p120 * 125 / 100); // tier 1
    step_temps(74, 36, p120);
    assert(g_hint_target == p120 * 160 / 100); // tier 2
    step_temps(80, 36, p120);
    assert(g_hint_target == 16666667ll);       // tier 3
    step_temps(50, 34, p120);
    step_temps(50, 34, p120);
    step_temps(50, 34, p120);
    assert(g_hint_target == p120);             // back to tier 0

    // 3. Battery-only fallback when SoC thermal zone is unavailable (-1000)
    step_temps(-1000, 41, p60);
    assert(g_hint_target > p60);               // bat >= 40 triggers tier 2
    step_temps(-1000, 34, p60);
    step_temps(-1000, 34, p60);
    assert(g_hint_target == p60);

    // 4. GPU-bound fast-CPU clamp applies for both Shadow and Sonic
    for (int prog = 0; prog <= 1; prog++) {
        mock_prog = prog;
        g_soc_c = 55; g_bat_c = 35; g_temp_ts = mock_now;
        g_frame_gpu = 14000000ll; // > 80% of 16.67 ms
        hint_report(9000000ll, 0, 0, mock_now, p60);
        assert(last_cpu <= p60 * 70 / 100);
        assert(last_total <= p60 * 95 / 100);
    }
    return 0;
}
'''
        with tempfile.TemporaryDirectory(prefix='nx2a_opt28_therm_') as tmp:
            c = Path(tmp) / 'therm.c'
            exe = Path(tmp) / 'therm'
            c.write_text(harness, encoding='utf-8')
            csrc.pacing_files(tmp)
            res = subprocess.run([cc, '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-I' + tmp, str(c), '-o', str(exe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            res = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TestOpt28Fp16UvSafety(unittest.TestCase):
    def test_uv_chain_preserved_while_lighting_math_relaxed(self):
        cc = shutil.which('cc') or shutil.which('clang')
        if not cc:
            self.skipTest('a C compiler is required')
        src = SHADER_SRC.read_text(encoding='utf-8')
        fp16_code = csrc.between(
            src,
            'static int spv_fp16_safe_glsl(',
            'static vkshader_t *vk_shader_q(',
        )
        harness = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

''' + fp16_code + r'''

static uint32_t *emit(uint32_t *p, uint16_t op, const uint32_t *ops, uint32_t nops) {
    *p++ = ((nops + 1u) << 16) | op;
    if (nops) memcpy(p, ops, nops * 4u);
    return p + nops;
}

int main(void) {
    setenv("DM_VK_FP16", "1", 1);
    // Construct a minimal valid-layout SPIR-V module:
    // IDs:
    //  1 = float32 (OpTypeFloat 32)
    //  2 = vec2<float32>
    //  3 = ptr Function float32 (sc=7)
    //  4 = ptr Input vec2 (sc=1)
    //  5 = ptr Output vec2 (sc=3)
    //  6 = fn void(), 7 = entry main
    // 10 = Input UV var, 11 = Output color var, 12 = sampler/image
    // 13 = OpLoad UV, 14 = OpFMul UV_scaled, 15 = OpVariable Function, 16 = OpLoad UV_from_var, 17 = OpImageSampleImplicitLod
    // 18 = OpFMul light_mul (feeds OpStore to Output 11 -> NOT UV, MUST get RelaxedPrecision)
    uint32_t buf[512];
    uint32_t *p = buf;
    *p++ = 0x07230203u; *p++ = 0x00010300u; *p++ = 0; *p++ = 32; *p++ = 0;

    p = emit(p, 22, (uint32_t[]){1, 32}, 2);              // OpTypeFloat
    p = emit(p, 23, (uint32_t[]){2, 1, 2}, 3);            // OpTypeVector vec2
    p = emit(p, 32, (uint32_t[]){3, 7, 2}, 3);            // OpTypePointer Function vec2
    p = emit(p, 32, (uint32_t[]){4, 1, 2}, 3);            // OpTypePointer Input vec2
    p = emit(p, 32, (uint32_t[]){5, 3, 2}, 3);            // OpTypePointer Output vec2
    p = emit(p, 19, (uint32_t[]){6}, 1);                  // OpTypeVoid
    p = emit(p, 33, (uint32_t[]){8, 6}, 2);               // OpTypeFunction
    p = emit(p, 59, (uint32_t[]){4, 10, 1}, 3);           // Input UV var
    p = emit(p, 59, (uint32_t[]){5, 11, 3}, 3);           // Output var

    p = emit(p, 54, (uint32_t[]){6, 7, 0, 8}, 4);         // OpFunction main
    p = emit(p, 248, (uint32_t[]){9}, 1);                 // OpLabel
    p = emit(p, 59, (uint32_t[]){3, 15, 7}, 3);           // Function temp UV var
    p = emit(p, 61, (uint32_t[]){2, 13, 10}, 3);          // id 13 = OpLoad input UV
    p = emit(p, 133, (uint32_t[]){2, 14, 13, 13}, 4);     // id 14 = OpFMul (UV math)
    p = emit(p, 62, (uint32_t[]){15, 14}, 2);             // OpStore Function var 15 <- id 14
    p = emit(p, 61, (uint32_t[]){2, 16, 15}, 3);          // id 16 = OpLoad UV from Function var 15
    p = emit(p, 87, (uint32_t[]){2, 17, 12, 16}, 4);      // id 17 = OpImageSampleImplicitLod(tex, id 16)
    p = emit(p, 133, (uint32_t[]){2, 18, 17, 17}, 4);     // id 18 = OpFMul (lighting math -> Output)
    p = emit(p, 62, (uint32_t[]){11, 18}, 2);             // OpStore Output <- id 18
    p = emit(p, 253, NULL, 0);                            // OpReturn
    p = emit(p, 56, NULL, 0);                             // OpFunctionEnd

    uint32_t nw = (uint32_t)(p - buf);
    uint32_t *w = malloc((size_t)nw * 4u);
    memcpy(w, buf, (size_t)nw * 4u);
    uint32_t *out = spv_fp16_relax(w, &nw);

    int relaxed_13 = 0, relaxed_14 = 0, relaxed_16 = 0, relaxed_17 = 0, relaxed_18 = 0;
    for (uint32_t i = 5; i < nw;) {
        uint32_t n = out[i] >> 16, op = out[i] & 0xffff;
        if (op == 71 && n >= 3 && out[i + 2] == 0) {
            if (out[i + 1] == 13) relaxed_13 = 1;
            if (out[i + 1] == 14) relaxed_14 = 1;
            if (out[i + 1] == 16) relaxed_16 = 1;
            if (out[i + 1] == 17) relaxed_17 = 1;
            if (out[i + 1] == 18) relaxed_18 = 1;
        }
        i += n;
    }
    // UV chain feeding OpImageSampleImplicitLod through Function OpVariable MUST stay FP32
    assert(!relaxed_13 && !relaxed_14 && !relaxed_16 && !relaxed_17);
    // Downstream lighting math MUST get RelaxedPrecision
    assert(relaxed_18);
    free(out);
    return 0;
}
'''
        with tempfile.TemporaryDirectory(prefix='nx2a_opt28_fp16_') as tmp:
            c = Path(tmp) / 'fp16.c'
            exe = Path(tmp) / 'fp16'
            c.write_text(harness, encoding='utf-8')
            res = subprocess.run([cc, '-std=gnu11', '-Wall', '-Wextra', '-Werror', str(c), '-o', str(exe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            res = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TestOpt28SxsgDefaults(unittest.TestCase):
    def test_front_android_sxsg_defaults(self):
        src = FRONT_SRC.read_text(encoding='utf-8')
        self.assertIn('setenv("DM_VK_LRZ_TOUCH", "0", 0);', src)
        self.assertIn('setenv("DM_VK_ZEROCOPY_LAZY", "1", 0);', src)
        self.assertIn('setenv("DM_VK_SETSPLIT", "1", 0);', src)
        self.assertIn('setenv("DM_SVC_SPIN", "0", 0);', src)
        self.assertIn('setenv("DM_SVC_SPIN_US", "0", 0);', src)
        self.assertIn('setenv("DM_QOS_MAP", "1", 0);', src)
        self.assertIn('setenv("DM_SVC_SPIN", low_clock ? "0" : "1", 0);', src)
        self.assertIn('setenv("DM_SVC_SPIN_US", low_clock ? "0" : "8", 0);', src)


if __name__ == '__main__':
    unittest.main()
