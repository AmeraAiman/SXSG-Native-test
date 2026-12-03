# Sonic X Shadow Generations — Android Port

Native arm64 Android port of **Sonic X Shadow Generations** (`01005EA01C0FC000`, package `org.nx2a.t01005ea01c0fc000`).  
The game's Nintendo Switch arm64 binaries execute natively on Android via a custom Horizon HLE runtime and NVN-to-Vulkan replay backend built on top of [nx2android](https://github.com/shirai91/nx2android) and [nxnative](https://github.com/seedds/nxnative).

> **Bring your own legally dumped game files and `prod.keys`.**  
> This repository contains **zero** copyrighted game assets, ROMs/NSPs/XCIs/NCAs, encryption keys, pre-compiled game shaders (`shaders.dmsv`), or APKs.

---

## Features

- **Dual-Program Launcher in One APK**  
  Supports switching and launching both titles inside the package via `ProgramActivity`:
  - **Shadow Generations** (Program 0, `.` data root)
  - **Sonic Generations** (Program 1, `program1/` data root)
- **1080p & 30 / 60 / 120 FPS Modes**  
  Custom runtime binary patches in `nxnative/dm/host/loader.c` alongside thermal/CPU optimizations:
  - **Shadow Generations:** 1080p internal render targets, `1024 MiB` `Rsdx-Default Allocator nvn` GPU pool (`+0x6071f4`), frame-pacing patches, and busy-spin elimination (`0x12e40d0`) across 30/60/120 FPS modes.
  - **Sonic Generations (120 FPS Gameplay & Camera Parity):**
    - White Space hub movement fix (`CPathController::StepAlongPath`) without large-coordinate infinite loops.
    - 3D camera spring & damping scaling (`CPlayer3DNormalCamera::Update`, `CPlayer3DForwardCamera::Update`).
    - Physics & jump parity at 120 FPS (`hkpCharacterProxy::checkSupport` trampoline `T1` + `CheckGround` `0x01b9912c`).
    - Synchronized ground & air turn/brake thresholds (`UpdateYaw`, `BrakeHelper`, and all 7 `CheckBrake` / `CheckAirBrake` callers) plus mid-air `CCorrectOnAir::Update` drift decay fix.
    - Energy-efficient short timer sleep (`0x007e4a7c`) and calibrated 120 FPS frame step (`T0`).
- **Low-Latency Vulkan Presentation & Renderer Improvements**  
  - Configurable `DM_VK_PRESENT_MODE=mailbox` (with automatic `FIFO` fallback for GPUs/drivers that require it) and `DM_VK_MAX_INFLIGHT=2`, `DM_VK_SWAP_IMAGES=3`, `DM_VK_PQ_MAX=1`.
  - Vulkan/NVN descriptor, XFB, pipeline cache, texture compression/aliasing, and shader translator enhancements.
- **GPU Driver Support**  
  - Adreno GPUs: supports packing Mesa Turnip (`libvulkan_freedreno.so`) via `libadrenotools` while retaining fallback and Mali compatibility.
- **Custom On-Screen Gamepad**  
  - Dedicated Classic and Standard themes/layouts for both Sonic and Shadow on phones and tablets (`nxnative/dm/android/themes/sxsg/`, `themes.tsv`, `overlay_layout.h`, `overlay_theme.c`).

---

## Verified Target Builds

| Component | Version | Main / SDK Build ID |
|---|---|---|
| **Shadow Generations** (Program 0) | v0 (`1.00`) | `main`: `29245e5bfa9bc355b168da16e9346b2a`<br>`subsdk0`: `2f9e7f4ec017bb00e214af7c2fd70f4b` |
| **Sonic Generations** (Program 1) | v0 (`1.00`) | `main`: `cf18321e388fe490cdf35e548c70716f` |
| **Nintendo SDK** | — | `sdk`: `311deab1f062b504f3d646a49ddcd4e8` |

---

## Status & Roadmap

- **Stages 1–8 (`opt1`–`opt23`) — Complete:**  
  Dual-program launch, SXSG gamepad themes, 1080p Shadow render targets, Turnip/Mali Vulkan fixes, Sonic 120 FPS physics/camera/hub/air-control patches, and low-latency Vulkan mailbox/inflight presentation.
- **Stage 9 (`opt24`) — Planned:**  
  First-run on-device setup launcher (`.nsp` picker + `prod.keys` picker + one-click extraction, NSO patching, shader setup, and automatic game launch).
- **Stage 10 — Optional:**  
  Port Sonic Generations v0 binary patch offsets to v1 (`d91c67509c6aed8d949e33c6b1aee307`).

See [SXSG_PROGRESS.md](SXSG_PROGRESS.md) for the detailed technical changelog, memory offsets, critical invariants, and build notes.

---

## Repository Layout

```text
.
├── porter/                          # Headless port & extraction CLI pipeline (python -m porter)
├── nxnative/
│   └── dm/
│       ├── android/                 # Android Vulkan backend, frontend, NDK build, APK tools, SXSG themes
│       ├── games/01005EA01C0FC000/  # SXSG game profile (game.tsv, android.tsv, shader tables)
│       ├── host/                    # Horizon OS HLE & binary rewriter/loader
│       ├── gfx/                     # NVN layer, texture helpers & shader splitter/translator
│       └── settings.tsv             # Host runtime environment switch registry
├── tests/                           # Unit & C-harness tests
├── docs/                            # Engine architecture & development documentation
└── SXSG_PROGRESS.md                 # SXSG-specific technical log, roadmap & constraints
```

---

## Building from Source

### Prerequisites
- **Python 3.11+** (`pip install -r requirements.txt`)
- **Android NDK** (`ANDROID_NDK_HOME` or `--ndk`)
- **.NET SDK 10** (for `nx_extract` / `dmsh_xlate` in the full port pipeline)
- **Android `platform-tools` (`adb`)** and an APK signing key
- Your own dumped **Sonic X Shadow Generations** `.nsp`/`.xci` and `prod.keys`

### Build the Native Host (`libdmhost.so`)
```bash
python3 nxnative/dm/android/build.py \
  --game 01005EA01C0FC000 \
  --ndk "$ANDROID_NDK_HOME" \
  --release --lib --adrenotools \
  --out .work/sxsg-host
```

### Repackage an Existing SXSG APK with Updated `libdmhost.so`
```bash
python3 nxnative/dm/android/apk/apkdriver.py \
  <input.apk> <output.apk> <signing-key.json> \
  --host .work/sxsg-host/libdmhost.so
```

### Full CLI Port Pipeline
```bash
python3 -m porter doctor
python3 -m porter port <game_folder> -k <prod.keys> --install
```

### Run Unit Tests
```bash
python3 -m unittest discover tests
```

---

## Legal Notice

You must dump your own copy of *Sonic X Shadow Generations* and your own `prod.keys` from a Nintendo Switch console you own. Do not distribute APKs, data packs, shaders, or extracted game binaries built from copyrighted files.

## Credits & License

- Built on [nx2android](https://github.com/shirai91/nx2android) and [nxnative](https://github.com/seedds/nxnative).
- Licensed under the **MIT License** — see [LICENSE](LICENSE). Third-party components under `nxnative/dm/third_party/` retain their respective licenses.
