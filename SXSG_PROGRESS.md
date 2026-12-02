# Sonic X Shadow Generations (`01005EA01C0FC000`) — Progress Snapshot

- **Base upstream commit:** `6fa79f5` (`https://github.com/shirai91/nx2android.git`)
- **Title ID:** `01005EA01C0FC000`
- **Android package:** `org.nx2a.t01005ea01c0fc000`
- **Verified guest module build IDs (`main` / `sdk`):**
  - **Sonic Generations (v0):** `cf18321e388fe490cdf35e548c70716f` (also references `d91c67509c6aed8d949e33c6b1aee307`)
  - **Shadow Generations (v0):** `29245e5bfa9bc355b168da16e9346b2a` (also references `3aeba262cc1d26d3d54d77d0fd759359`)
  - **SDK:** `311deab1f062b504f3d646a49ddcd4e8`

---

## What Is Saved in This Repository

### 1. Game Profile, Shaders & Themes
- Profile & pre-analyzed shader tables: `nxnative/dm/games/01005EA01C0FC000/` (`game.tsv`, `android.tsv`, `shader_map.tsv`, `shader_facts.tsv`, `shader_pairs.tsv`)
- Dual-program Android launcher & controls: `nxnative/dm/android/java/org/nx2a/ProgramActivity.java`, `GameActivity.java`
- Gamepad themes & generator: `nxnative/dm/android/themes/sxsg/`, `nxnative/dm/android/themes/themes.tsv`, `nxnative/dm/android/tools/redraw_sxsg_themes.py`, `overlay_layout.h`, `overlay_theme.c`
- Global settings & porter pipeline: `nxnative/dm/settings.tsv`, `porter/cli.py`, `porter/datapack.py`, `porter/pipeline.py`

### 2. Vulkan / Turnip / Mali / Host Performance & Graphics (`opt1..opt11`)
- Vulkan renderer, descriptor/pipeline/draw execution, shader splitting & texture decoding:
  - `nxnative/dm/android/gfx_vk.h`, `gfx_vk_core.c`, `gfx_vk_present.c`, `gfx_vk_shader.c`, `gfx_vk_tex.c`, `gfx_vk_quirks.c`, `gfx_vk_quirks.h`, `gfx_vk_exec_*.inc`, `gfx_vk_pipeline_cache.inc`
  - `nxnative/dm/android/front_android.c`, `perf_android.c`
  - `nxnative/dm/gfx/nvn/hle_nvn.c`, `nvn_protos.h`, `nxnative/dm/gfx/tex/nvn_bc.c`, `nxnative/dm/gfx/tools/shader_split.py`
  - `nxnative/dm/host/dm.h`, `hle_net.c`, `hle_oe.c`, `loader.c`
  - `nxnative/dm/android/build.py`, `apk/apkdriver.py`, `apk/mkapk.py`

### 3. Shadow Generations 1080p + 120 FPS (`nxnative/dm/host/loader.c`)
- FPS & busy-wait pacing fixes (`0x12e3f1c`, `0x12e3f24`, `0x12e40d0` for v0)
- Internal scene/view render resolution overrides (`shadow_render_offsets`, `shadow_size_offsets`)
- `Rsdx-Default Allocator nvn` expanded from `600 MiB` to `1024 MiB` at `main+0x6071f4` (`0x52a80008u`) for 1080p targets
- SDK present interval patch at `sdk+0x18a2f0`

### 4. Sonic Generations 1080p + 120 FPS Engine Patches (`opt18`, `nxnative/dm/host/loader.c`)
- **Frame pacing & CPU sleep:**
  - `T0` trampoline at `+0x52a9000` (called from `0x007e4a70`) sets live target `dt` (`0.00818f` at 120 FPS) while restoring stock `0x1e270300u` on FPS `0` reset.
  - `0x007e4a7c` replaces busy yield `SleepThread(0)` with timed sleep (`~65 us` at 120 FPS, `~131 us` at 60 FPS, `~262 us` at 30 FPS).
- **White Space Hub (`#pam000`) standing-to-moving stall (confirmed fixed):**
  - `CPathController::StepAlongPath` (`0x01890d28/2c` & `0x01890da4/a8`): `0.001f -> 1e-5f`.
  - Stand -> Walk thresholds (`0.2f -> 0.04f` at `0x1a06bd4`, `0x1a0733c`, `0x1b0361c`, `0x1b03c8c`, `0x1b7bac8`, `0x1beb598`), Walk drop-out (`0.15f -> 0.02f` at `0x1cc632c`, `0x1cc69c8`), `CSonicSpStateStand` damping (`0.98f -> ~0.99f` at `0x1b7bc1c`), `MoveByProxy` small-vel checks (`0x1c5b9cc`, `0x1c5d868`), and `0.1f -> 0.02f` thresholds (`0x1c4f944`, `0x1c4ffdc`, `0x1a07544`, `0x1b03e7c`).
- **3D camera 120 FPS scaling:**
  - `CPlayer3DNormalCamera` 7 springs (`0x0817410..0x0818834`: `1/60 -> 1/120`, keeping `0x8180c8` untouched).
  - `CPlayer3DForwardCamera` 5 smoothing factors (`0x0809b84..0x0809e14` halved).
- **Camera vertical jitter (hub & levels) + Classic/Modern Sonic moving jump fix (`opt18`, pending user in-game confirmation):**
  - Trampoline `T1` at `+0x52a9040` (called via `bl` from `0x00e7c830` inside `hkpCharacterProxy::checkSupport`, stock `0x1e204008u`): computes `fmaxnm(dt, 1/60.0f)` so downward support probe distance (`1.0 m/s * dt`) remains `>= 0.01667 m` at 120 FPS instead of `0.00833 m`. Prevents false `UNSUPPORTED` returns that caused a `-35 m/s^2` `m_Velocity.y` gravity sawtooth on flat ground.
- **Diagnostic hooks (temporary — remove once `opt18` is confirmed):**
  - `T2` at `+0x52a9080` (`0x18ad428` -> `sonic_diag_player_cache`, reading `ctx+0x300` velocity & `ctx+0x3d0` ground contact)
  - `T3` at `+0x52a9100` (`0x07f3588` -> `sonic_diag_camera`)
  - **TODO after confirmation:** remove `T2`/`T3` hooks and diagnostic logging from `loader.c` for a clean final release build.

---

## Known Pitfalls (Do Not Re-introduce)
- **Do NOT** change `0x00e7d1b8` (`hkpCharacterProxy::checkSupport` `input.m_minDeltaTime`): it is the max `elapsed_time` guard in `hkSimplexSolverSolve`, so lowering it from `1/60` causes early exit.
- **Do NOT** change `0x01b99130` (`CheckGround` `60.0f`): it halves ground snap distance.
- Ensure `lib/arm64-v8a/libvulkan_freedreno.so` and `classes.dex` (`36704` B) stay `ZIP_STORED` (`compress_type == 0`) inside the APK.
- Local `.work/` dumps/APKs, Switch keys/ROMs, and `~/.config/nx2android/signing-key.json` are excluded from Git and stay local.

---

## Build, Repackage, Verify & Install Commands

```bash
cd /data/data/com.termux/files/home/nx2android

# 1. Build libdmhost.so
ANDROID_NDK_HOME=/data/data/com.termux/files/home/Android/Sdk/ndk/29.0.14206865 \
  python3 nxnative/dm/android/build.py --game 01005EA01C0FC000 --lib --release --out .work/shadow1080-opt18

# 2. Repackage APK with updated libdmhost.so and signing key
python3 nxnative/dm/android/apk/apkdriver.py \
  .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt17.apk \
  .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt18.apk \
  /data/data/com.termux/files/home/.config/nx2android/signing-key.json \
  --host .work/shadow1080-opt18/libdmhost.so

# 3. Install APK (do not launch automatically)
su -c 'pm install -r /data/data/com.termux/files/home/nx2android/.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt18.apk'
```
