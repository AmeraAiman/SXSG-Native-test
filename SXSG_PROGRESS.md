# Sonic X Shadow Generations (`01005EA01C0FC000`) — Прогресс, Дорожная карта и Команды

## 1. Паспорт проекта
- **База апстрима:** `6fa79f5` (`https://github.com/shirai91/nx2android.git`, remote `upstream`)
- **Закрытый репозиторий прогресса:** `https://github.com/SFEZSergey/nx2android-sxsg.git` (remote `origin`, `private = true`)
- **Title ID:** `01005EA01C0FC000`
- **Android package:** `org.nx2a.t01005ea01c0fc000`
- **Проверенные Build ID модулей (`main` / `sdk`):**
  - **Sonic Generations (v0):** `cf18321e388fe490cdf35e548c70716f` (также прописана проверка v1 `d91c67509c6aed8d949e33c6b1aee307`)
  - **Shadow Generations (v0):** `29245e5bfa9bc355b168da16e9346b2a` (также прописана проверка `3aeba262cc1d26d3d54d77d0fd759359`)
  - **SDK:** `311deab1f062b504f3d646a49ddcd4e8`

---

## 2. Что уже сделано

### 2.1. Профиль игры, запуск двух программ и геймпады
- Добавлен профиль игры `nxnative/dm/games/01005EA01C0FC000/`:
  - `game.tsv`, `android.tsv`
  - Предразбор шейдеров: `shader_map.tsv`, `shader_facts.tsv`, `shader_pairs.tsv`
- Поддержка выбора и запуска обеих программ (Sonic / Shadow): `nxnative/dm/android/java/org/nx2a/ProgramActivity.java`, `GameActivity.java`, `porter/*`.
- Темы и раскладки геймпадов (Classic/Standard для Sonic и Shadow под телефон и планшет): `nxnative/dm/android/themes/sxsg/`, `nxnative/dm/android/themes/themes.tsv`, генератор `nxnative/dm/android/tools/redraw_sxsg_themes.py`, `overlay_layout.h`, `overlay_theme.c`.

### 2.2. Графика, Vulkan, Turnip, Mali и производительность (`opt1..opt11`)
- Доработки рендерера Vulkan/NVN, пайплайнов, дескрипторов, XFB, декодирования текстур и разделения шейдеров:
  - `nxnative/dm/android/gfx_vk.h`, `gfx_vk_core.c`, `gfx_vk_present.c`, `gfx_vk_shader.c`, `gfx_vk_tex.c`, `gfx_vk_quirks.c`, `gfx_vk_quirks.h`, `gfx_vk_exec_*.inc`, `gfx_vk_pipeline_cache.inc`
  - `nxnative/dm/android/front_android.c`, `perf_android.c`
  - `nxnative/dm/gfx/nvn/hle_nvn.c`, `nvn_protos.h`, `nxnative/dm/gfx/tex/nvn_bc.c`, `nxnative/dm/gfx/tools/shader_split.py`
  - Инфраструктура хоста/сборки: `nxnative/dm/host/dm.h`, `hle_net.c`, `hle_oe.c`, `build.py`, `apk/apkdriver.py`, `apk/mkapk.py`, `settings.tsv`.
- **Turnip-драйвер:** в APK сохраняется `lib/arm64-v8a/libvulkan_freedreno.so` (`ZIP_STORED`, `{"driver": "libvulkan_freedreno.so", "dropped": []}`) при сохранении совместимости с Mali.

### 2.3. Патчи движка Shadow Generations (1080p + 120 FPS, `nxnative/dm/host/loader.c`)
- Патчи FPS и frame-pacing (`0x12e3f1c`, `0x12e3f24`, убран busy-wait цикл на `0x12e40d0` для v0).
- Переопределение внутреннего 1080p-разрешения (`shadow_render_offsets`, `shadow_size_offsets`).
- Расширение GPU-пула `Rsdx-Default Allocator nvn` на `main+0x6071f4` с `600 MiB` до `1024 MiB` (`0x52a80008u`) для 1080p render targets.
- Интервал презентации SDK на `sdk+0x18a2f0`.

### 2.4. Патчи движка Sonic Generations (1080p + 120 FPS, до `opt18` включительно, `nxnative/dm/host/loader.c`)
- **Frame pacing и CPU sleep (`opt12..opt17`):**
  - Трамплин `T0` по адресу `+0x52a9000` (вызов из `0x007e4a70`): задаёт целевой период кадра `dt = 0.00818f` при 120 FPS (при FPS `0` восстанавливает стоковую инструкцию `0x1e270300u`).
  - `0x007e4a7c`: замена вечного `SleepThread(0)` на короткий таймерный сон (`~65 us` при 120 FPS, `~131 us` при 60 FPS, `~262 us` при 30 FPS) для снижения нагрузки на CPU и нагрева.
- **Фикс залипания движения в хабе White Space (`#pam000`) — ПОДТВЕРЖДЕНО ТЕСТОМ:**
  - `CPathController::StepAlongPath` (`0x01890d28/2c` и `0x01890da4/a8`): порог 1-кадрового шага `0.001f -> 1e-5f`.
  - Пороги `Stand -> Walk` (`0.2f -> 0.04f` на `0x1a06bd4`, `0x1a0733c`, `0x1b0361c`, `0x1b03c8c`, `0x1b7bac8`, `0x1beb598`), `Walk -> Stand` (`0.15f -> 0.02f` на `0x1cc632c`, `0x1cc69c8`), затухание `CSonicSpStateStand` (`0.98f -> ~0.99f` на `0x1b7bc1c`), малые пороги в `MoveByProxy` (`0x1c5b9cc`, `0x1c5d868`) и `0.1f -> 0.02f` (`0x1c4f944`, `0x1c4ffdc`, `0x1a07544`, `0x1b03e7c`).
- **Масштабирование 3D-камер под 120 FPS:**
  - `CPlayer3DNormalCamera::Update` — 7 пружин (`0x0817410..0x0818834`: `1/60 -> 1/120`, не трогая `0x8180c8`).
  - `CPlayer3DForwardCamera::Update` — 5 коэффициентов сглаживания (`0x0809b84..0x0809e14` уменьшены вдвое).
- **Корневой фикс вертикального дёрганья камеры (хаб + уровни) и низкого прыжка Classic Sonic в движении (`opt18`, ожидает проверки в игре):**
  - В Havok `hkpCharacterProxy::checkSupport` (`0x00e7c800`) проба опоры под ногами использует `input.m_deltaTime = dt` со скоростью `1.0 м/с` вниз: при 60 FPS дальность пробы `0.01667 м` достаёт до земли (`~0.010 м`), а при 120 FPS (`0.00833 м`) проба не дотягивается и возвращает `UNSUPPORTED (0)`. Из-за этого на ровной земле копилась пила гравитации `-35 м/с²` в `m_Velocity.y` (`ctx + 0x304`), ломая и камеру, и `JumpImpulse` (`0x01b976f0`) в движении.
  - Трамплин `T1` по адресу `+0x52a9040` (вызов через `bl` с `0x00e7c830`, сток `0x1e204008u`): при 120 FPS делает `fmaxnm(s0, 1/60.0f)` для `s8` внутри `checkSupport`, сохраняя дальность проверки опоры `>= 0.01667 м` для всех 26 мест вызова (Classic Sonic, Modern Sonic, враги/объекты).
- **Временная диагностика (`opt18`, удалить перед финалом):**
  - `T2` (`+0x52a9080`, `0x18ad428` -> `sonic_diag_player_cache` с исправленными оффсетами `ctx+0x300` и `ctx+0x3d0`) и `T3` (`+0x52a9100`, `0x07f3588` -> `sonic_diag_camera`), выводящие `[sonic-snap]`, `[sonic-jit]` и `[sonic-sum]` в `log.txt`.

---

## 3. Дорожная карта (Roadmap)

- [x] **Этап 1:** Dual-program запуск Sonic + Shadow, темы геймпадов, 1080p render targets + 1024 MiB GPU pool.
- [x] **Этап 2:** Базовый 120 FPS frame-pacing (`T0`) + энергосберегающий sleep (`0x007e4a7c`) + Turnip + Mali/Vulkan `opt1..opt11`.
- [x] **Этап 3:** Исправление залипания движения в хабе White Space (`CPathController::StepAlongPath`) — подтверждено пользователем.
- [x] **Этап 4:** Поиск и патч `opt18` (`T1` в `hkpCharacterProxy::checkSupport`) против дёрганья камеры и низкого прыжка в движении.
- [ ] **Этап 5 (Текущий шаг — тест `opt18`):**
  - Проверить в игре при 120 FPS: плавность камеры (в хабе и на 2D/3D уровнях), высоту прыжка Classic Sonic в беге vs стоя, физику и прыжки Modern Sonic.
  - При любых отклонениях снять `log.txt` и проверить `[sonic-sum]`/`[sonic-snap]` (в норме на ровной земле `v_y == 0.00`, `vyr == 0`, `erev.y == 0`, скорость вылета прыжка `~16.5 м/с`).
- [ ] **Этап 6 (Глубокая проверка физики 120 FPS — при необходимости):**
  - Проверить у Classic Sonic Spin Dash / Spin Roll / склоны; у Modern Sonic — Boost, Drift, Homing Attack, Quick Step, рельсы, пружины, петли и боссов.
  - При необходимости допатчить найденные `1/60` или пороговые проверки в `loader.c`.
- [ ] **Этап 7 (Чистый финальный релиз `opt19`):**
  - После полного подтверждения `opt18` убрать временные диагностические трамплины `T2`/`T3`, кэш `sonic_diag_*` и логи `[sonic-snap]`/`[sonic-jit]`/`[sonic-sum]` из `nxnative/dm/host/loader.c` (оставив `T0`, `T1` и все рабочие патчи).
  - Собрать, проверить контрольные суммы и выпустить чистый релизный APK.
- [ ] **Этап 8 (Опционально):**
  - Перенести оффсеты Sonic Generations v0 (`cf18321e388fe490cdf35e548c70716f`) на Sonic v1 (`d91c67509c6aed8d949e33c6b1aee307`), подтягивать при необходимости изменения из `upstream`.

---

## 4. Критичные ограничения (грабли)
1. **НЕ менять `0x00e7d1b8`** (`input.m_minDeltaTime` в `checkSupport` должен оставаться `1/60.0f`): в `hkSimplexSolverSolve` это верхний предел `elapsed_time`, его уменьшение ломает солвер раньше времени.
2. **НЕ менять `0x01b99130`** (`CheckGround` `60.0f`): уменьшает глубину притягивания к земле вдвое.
3. В APK файлы `lib/arm64-v8a/libvulkan_freedreno.so` и `classes.dex` (`36704` байт) **должны** храниться без сжатия (`ZIP_STORED`, `compress=0`).
4. **Не запускать** игру из скриптов агента и **не менять** `/sdcard/Android/data/org.nx2a.t01005ea01c0fc000/files/settings.txt` автоматически.
5. **Что не хранится в Git (только локально):** `.work/` (APK, сборки `libdmhost.so`, распакованные NSO `main.patched.bin`) и ключ подписи `/data/data/com.termux/files/home/.config/nx2android/signing-key.json`.

---

## 5. Рабочие команды для продолжения

### Сборка `libdmhost.so`
```bash
cd /data/data/com.termux/files/home/nx2android && \
ANDROID_NDK_HOME=/data/data/com.termux/files/home/Android/Sdk/ndk/29.0.14206865 \
python3 nxnative/dm/android/build.py --game 01005EA01C0FC000 --lib --release --out .work/shadow1080-opt19
```

### Перепаковка APK с обновлённым `libdmhost.so`
```bash
cd /data/data/com.termux/files/home/nx2android && \
python3 nxnative/dm/android/apk/apkdriver.py \
  .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt18.apk \
  .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt19.apk \
  /data/data/com.termux/files/home/.config/nx2android/signing-key.json \
  --host .work/shadow1080-opt19/libdmhost.so
```

### Проверка целостности APK (SHA-256 `libdmhost.so`, Turnip и `classes.dex`)
```bash
python3 - <<'EOF'
import hashlib, zipfile
apk = "/data/data/com.termux/files/home/nx2android/.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt19.apk"
built = "/data/data/com.termux/files/home/nx2android/.work/shadow1080-opt19/libdmhost.so"
h_built = hashlib.sha256(open(built, "rb").read()).hexdigest()
with zipfile.ZipFile(apk) as z:
    for name in ("lib/arm64-v8a/libdmhost.so", "lib/arm64-v8a/libvulkan_freedreno.so", "classes.dex"):
        info = z.getinfo(name)
        raw = z.read(name)
        print(f"{name}: size={info.file_size} compress={info.compress_type} sha256={hashlib.sha256(raw).hexdigest()[:16]}")
        if name == "lib/arm64-v8a/libdmhost.so":
            assert hashlib.sha256(raw).hexdigest() == h_built
        if name == "classes.dex":
            assert info.file_size == 36704 and info.compress_type == 0
        if name == "lib/arm64-v8a/libvulkan_freedreno.so":
            assert info.compress_type == 0
print("ALL APK CHECKS PASSED")
EOF
```

### Установка APK на устройство (без автозапуска)
```bash
su -c 'pm install -r /data/data/com.termux/files/home/nx2android/.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt19.apk'
```

### Чтение лога игры (`log.txt`)
```bash
su -c '/data/data/com.termux/files/usr/bin/python3 -' <<'EOF'
with open("/sdcard/Android/data/org.nx2a.t01005ea01c0fc000/files/log.txt", "r", errors="replace") as f:
    for line in f:
        if any(k in line for k in ("[fps]", "[sonic-sum]", "[sonic-snap]", "[sonic-jit]")):
            print(line, end="")
EOF
```

### Сохранение изменений в закрытый репозиторий и обновление из апстрима
```bash
cd /data/data/com.termux/files/home/nx2android
git status -sb
git add -A && git commit -m "описание изменений" && git push origin main
# Проверка обновлений апстрима (без перезаписи локальных правок):
git fetch upstream && git log --oneline main..upstream/main
```
