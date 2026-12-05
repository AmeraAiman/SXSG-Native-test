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
- Патчи FPS и frame-pacing (`0x12e3f1c`, `0x12e3f24`, убран busy-spin цикл на `0x12e40d0` на 30/60/120 FPS для снижения нагрузки/нагрева; при Graphics 0 восстанавливается сток).
- Переопределение внутреннего 1080p-разрешения (`shadow_render_offsets`, `shadow_size_offsets`).
- Расширение GPU-пула `Rsdx-Default Allocator nvn` на `main+0x6071f4` с `600 MiB` до `1024 MiB` (`0x52a80008u`) для 1080p render targets.
- Интервал презентации SDK на `sdk+0x18a2f0`.

### 2.4. Патчи движка Sonic Generations, геймпада и задержки ввода (`opt22..opt23`)
- **Frame pacing и CPU sleep (`opt12..opt17`):**
  - Трамплин `T0` по адресу `+0x52a9000` (вызов из `0x007e4a70`): задаёт целевой период кадра `dt = 0.00818f` при 120 FPS (при FPS `0` восстанавливает стоковую инструкцию `0x1e270300u`).
  - `0x007e4a7c`: замена вечного `SleepThread(0)` на короткий таймерный сон (`~65 us` при 120 FPS, `~131 us` при 60 FPS, `~262 us` при 30 FPS) для снижения нагрузки на CPU и нагрева.
- **Фикс залипания движения в хабе White Space (`#pam000`) — ПОДТВЕРЖДЕНО ТЕСТОМ:**
  - `CPathController::StepAlongPath` (`0x01890d28/2c`): порог входа уменьшен с `0.001f` до `1e-5f` (порог выхода из цикла `0x01890da4/a8` оставлен стоковым `0.001f` во избежание бесконечного цикла на больших координатах!).
  - Пороги `Stand -> Walk` (`0.2f -> 0.04f` на `0x1a06bd4`, `0x1a0733c`, `0x1b0361c`, `0x1b03c8c`, `0x1b7bac8`, `0x1beb598`), `Walk -> Stand` (`0.15f -> 0.02f` на `0x1cc632c`, `0x1cc69c8`), затухание `CSonicSpStateStand` (`0.98f -> ~0.99f` на `0x1b7bc1c`), малые пороги в `MoveByProxy` (`0x1c5b9cc`, `0x1c5d868`) и `0.1f -> 0.02f` (`0x1c4ffdc`, `0x1a07544`, `0x1b03e7c`).
- **Масштабирование 3D-камер под 120 FPS:**
  - `CPlayer3DNormalCamera::Update` — 7 пружин (`0x0817410..0x0818834`: `1/60 -> 1/120`, не трогая `0x8180c8`).
  - `CPlayer3DForwardCamera::Update` — 5 коэффициентов сглаживания (`0x0809b84..0x0809e14` уменьшены вдвое).
- **Фикс вертикального дёрганья камеры (хаб + уровни) и низкого прыжка в движении (`opt18` + `opt19`, ПОДТВЕРЖДЕНО в игре и по логу `erev=(0,0,0)`, `vyr=0`, `v=(59.99,0.00,0.00)`):**
  - `T1` по адресу `+0x52a9040` (вызов через `bl` с `0x00e7c830` в `hkpCharacterProxy::checkSupport`, сток `0x1e204008u`): при 120 FPS вычисляет `fmaxnm(s0, 1/60.0f)`, сохраняя дальность проверки опоры `>= 0.01667 м`.
  - `0x01b9912c` в `CheckGround` (`0x01b990b4`): при 120 FPS выставлен `nop` (`0xd503201fu`, при 30/60 FPS — сток `0x34000108u`), включающий встроенную в движок компенсацию дистанции притяжения `s4 / (dt * 60.0f)` (`0.08333 м > 0.050 м m_keepDistance`).
- **Фикс зависания на уровне Модерн Соника + финальная очистка (`opt20`):**
  - Выявлено, что снижение порога выхода из цикла `while` на `0x01890da4/a8` (`CPathController::StepAlongPath`) с `0.001f` до `1e-5f` падает ниже `float32` ULP на больших мировых координатах (`>512 м` в 2D-секциях Модерн Соника), из-за чего `remaining` перестаёт уменьшаться и главный поток зависает под 100% CPU. Патч `0x01890da4/a8` убран (оставлен сток `0.001f`), входной порог `0x01890d28/2c` (`1e-5f`) сохранён.
  - Временные диагностические хуки `T2`/`T3` и логирование `[sonic-snap]`/`[sonic-jit]`/`[sonic-sum]` удалены.
- **Фикс задержки ходьбы/разворота на 120 FPS (Classic + Modern) и залипания торможения Classic Sonic на Death Egg Robot (`opt21`):**
  - Синхронно масштабированы пороги `0.1f -> 0.05f` (`0x3dcccccd -> 0x3d4ccccd`, верхнее слово `movk` `0x72a7b988u -> 0x72a7a988u`) в `CPlayerSpeedPostureCommon::UpdateYaw` (`0x01c5af98`), `BrakeHelper` (`0x01c5f81c`) и во всех 5 точках входа в торможение после `CheckBrake` (`0x01c4f948`, `0x01c57210`, `0x01c52b00`, `0x01c4b3e0`, `0x01b64df0`); рассинхрон `0x1c4f944` (`0.02f`) убран.
  - `CPlayerSpeedPostureInputOnPath::CCorrectOnAir::Update` (`0x01c67a68/6c`): покадровое затухание ввода в воздухе `0.98f -> 0.99f` (`sqrt(0.98)`).
- **Снижение задержки ввода, оптимизации 30/60/120 FPS и чистка визуала геймпада (`opt22`):**
  - **Геймпад (`redraw_sxsg_themes.py` + `themes/sxsg/*.png`):** убраны диагональные/торчащие полосы на кнопках `A/B/X/Y`, `ZL/L/ZR/R`, D-pad Shadow и кольцах стиков в обоих играх; исправлено условие рисования шапки стика (`part=='knob' or state=='knob'`) и убраны вырезы на углах восьмиугольников Shadow; координаты и размеры `theme.tsv` сохранены без изменений.
  - **Задержка ввода (`settings.tsv`, `gfx_vk_present.c`, `front_android.c`, `loader.c`):** добавлены `DM_VK_SWAP_IMAGES=3` (вместо 4) и `DM_VK_PQ_MAX=1` (вместо 4) в `gfx_vk_present.c` и дефолты SXSG в `front_android.c`, а также скорректирован период ожидания Sonic 120 FPS (`0.00818f -> 0.00826f`) для уменьшения буферизации кадров перед экраном.
  - **Оптимизация 30/60/120 FPS:** busy-spin хвост Shadow (`0x12e40d0`) отключается при всех целевых режимах `30/60/120` (кроме стокового `Graphics 0`), при сохранении 120 FPS физики и снижении нагрева/нагрузки CPU на 30/60/120 FPS.
- **Фикс управления в воздухе (Classic + Modern Sonic 2D/3D) и устранение очереди FIFO (`opt23`):**
  - **Пороги входа в торможение в воздухе (`loader.c`):** в `turn_brake_01_hi_offs[]` добавлены два пропущенных в `opt21` вызова `CheckAirBrake` — `Posture2DAir::CStateNormal::Update` (`0x01c485a0`) и `Posture3DAir::CStateNormal::Update` (`0x01c51498`), чтобы вход и выход из воздушного торможения/разворота на 120 FPS срабатывали синхронно по `0.05f` (при 30/60 FPS восстанавливается сток `0.1f`).
  - **Затухание инерционного ввода в воздухе (`CCorrectOnAir::Update`, `0x01c67a68/6c`):** вместо `0.99f` (из `opt21`, который удерживал фантомный ввод стика до `1.9 с` после отпускания и уносил Соника с платформ/на шипы) установлено `0.90f` (`0x3f666666`, ~22 кадра / `0.183 с` на 120 FPS; при 30/60 FPS — сток `0.98f`).
  - **Уменьшение очереди дисплея Vulkan (`settings.tsv`, `gfx_vk_present.c`, `front_android.c`):** на Adreno 830 / Turnip добавлены опциональные настройки `DM_VK_PRESENT_MODE=mailbox` и `DM_VK_MAX_INFLIGHT` (поддерживаются для ручного включения через `env.txt`).
- **Фикс перегрева 103 °C и просадки FPS в Shadow 120 FPS / Sonic 60+ FPS (`opt23b`):**
  - **Снято принудительное включение GPU Turbo (`front_android.c`, `perf_android.c`):** убран `setenv("DM_GPU_TURBO", "auto", 1)`, который перебивал `DM_GPU_TURBO=0` из `env.txt` и при непрочитанных датчиках (`SoC -1000 C`) на загрузке отключал power control KGSL, вызывая скачок SoC до `103 °C` через 4 секунды. По умолчанию выставлено `DM_GPU_TURBO=0` (с `overwrite=0`), а в `turbo_auto()` добавлена защита от `soc/bat <= -100` и лёгких загрузочных кадров (`g_gpu_mean < 4 ms`).
  - **Восстановлена пропускная способность FIFO + async replay (`front_android.c`):** убраны дефолтные `DM_VK_PRESENT_MODE=mailbox` (раздувавший swapchain до 5 буферов и мешавший `VK_GOOGLE_display_timing`) и `DM_VK_MAX_INFLIGHT=2`, а `DM_VK_PQ_MAX` поднят с `1` до `2` для сохранения перекрытия async replay и GPU.
  - **Снижен холостой CPU-спин и смягчён ранний ADPF-троттлинг (`front_android.c`, `perf_android.c`):** `DM_SVC_SPIN_US=0` (убраны сотни тысяч пустых циклов ожидания в 15–30 потоках при сохранении спина `G_lock()`), в `hint_report` добавлена проверка валидности датчиков (`soc < 75/78 C`, `bat < 40 C`), а ступени `dm_perf_frame` сдвинуты с `58/65 °C` на `76/85 °C` (`bat 40/42 °C`).
  - **Маркер лога (`loader.c`):** `[fps] sonic 120fps opt23b clean physics+camera+air/turn/brake+thermal/fifo patches active`; все бинарные патчи физики и воздушного торможения из `opt23` сохранены без изменений.
- **Фикс плавающего FPS в Sonic Generations на 60 и 120 FPS (`opt23c`):**
  - **Устранено падение потока заданий в futex (`front_android.c`, `hle_thread.c`):** в `opt23b` `DM_SVC_SPIN_US=0` отправлял все 15 рабочих потоков Hedgehog Engine в ядро Linux (`pthread_cond_wait`) на каждом микро-барьере кадра (`p95 49–71 ms`, `max 203 ms`, `67/222` дропов). Возвращён короткий спин перед парковкой (`DM_SVC_SPIN_US=16` для Sonic, `8` для Shadow) с безопасной публикацией `__atomic_store_n(&t->woke, 1, __ATOMIC_RELEASE)` и флагом `t->parked`, чтобы `wake()` не вызывал лишний `pthread_cond_signal()` под глобальным локом `G`, пока поток ещё в спине.
  - **Полное покрытие ADPF для 15 рабочих потоков и запас частот на 60 FPS (`perf_android.c`):** в `hint_threads_scan()` увеличено число слотов ADPF для Sonic до всех `8` (`max_extra=7`, порог активности `8%`), при `>= 12 ms` период перескана снижен со 300 до 150 кадров, а для Sonic при 60 FPS в холодном режиме (`soc < 72 °C`, `bat < 39 °C`) задан target `85%` (`14.17 ms`), чтобы частоты CPU/GPU не падали перед тяжёлыми участками (`1000–2255` draw calls).
  - **Мгновенный ре-полл частоты экрана при смене FPS (`gfx_vk_present.c`):** `pace_desired()` отслеживает смену `requested_ns` (`120 <-> 60 <-> 30 Гц`) и опрашивает `vkGetRefreshCycleDurationGOOGLE` каждый кадр (первые 30 кадров) вместо паузы в 120 кадров (`9 resyncs -> 0`).
  - **Маркер лога (`loader.c`):** `[fps] sonic 120fps opt23c clean physics+camera+air/turn/brake+spin/adpf/fifo patches active`.
- **Фикс отзывчивости управления Sonic Generations на 120 FPS (`opt23d`):**
  - **Устранено накопление очередей NVN/Present на 120 FPS (`front_android.c`, `loader.c`):** в блоке `g_program_index == 1` удалён `DM_NVN_ACQ_REPLAYED=0` (включён дефолт `=1`), снижен `DM_VK_PQ_MAX` с `"2"` до `"1"`, а `g_sonic_target_dt_bits` на 120 FPS изменён с `0.00826f` на `0.00831f` (ближе к 8.333 мс vsync без набивания очередей реплея и swapchain).
  - **Масштабирование slerp/поворота ориентации (`loader.c`):** добавлен патч `0x01c5a694u` в `CPlayerSpeedPostureCommon::Update` (`0x72a7b988u` — `0.1f` при 120 FPS вместо `0.2f`, с возвратом к стоковому `0x72a7c988u` на 30/60 FPS).
  - **Маркер лога (`loader.c`):** `[fps] sonic 120fps opt23d clean physics+camera+air/turn/brake+spin/adpf/fifo+queue patches active`.
- **Лаунчер первого запуска и распаковка NSP прямо на устройстве (`opt24`):**
  - **Нативный экстрактор NSP/NCA3 + IVFC + BKTR-LZ4 + `SXMP` (`nsp_extract.h`, `nsp_extract.c`, `nsp_extract_jni.c`):** прямо на Android расшифровывает оба Program NCA (`01005ea01c0fc000` Shadow и `01005ea01c0fc001` Sonic) с помощью пользовательского `prod.keys` (AES-128-XTS, AES-128-CTR с аппаратным ARMv8 Crypto ускорением и C-фоллбэком, BKTR LZ4 CompressedStorage для Sonic RomFS), патчит ExeFS NSO в побитно точные `mods/*.patched.bin` + `*.tsv` через компактный дифф-пакет `assets/patches/sxsg_mods.bin` (~488 КБ, генератор `nxnative/dm/android/tools/make_sxsg_modpatch.py`), устанавливает встроенные `assets/shaders/{shadow,sonic}.dmsv`, `env.txt` (если ещё не создан) и `nx2a-data.json`.
  - **Минималистичный UI первого запуска (`LauncherActivity.java`, `NspExtractor.java`, `mkapk.py --setup-launcher`):** при отсутствии данных игры открывает экран с выбором `.nsp`, `prod.keys` и кнопкой «Распаковать» (+ прогресс-бар); по завершении автоматически запускает `GameActivity` (`finish()`), а при наличии распакованных файлов сразу переходит в игру без показа лаунчера.
  - **Сборщик самодостаточного APK (`pack_sxsg_apk.py`, `SonicXShadowGenerations-shadow120-1080-opt24b.apk`, `versionCode=5`, ~179 МБ):** компилирует `classes.dex`, вшивает `sxsg_mods.bin`, `shadow.dmsv`, `sonic.dmsv`, темы геймпада, `libvulkan_freedreno.so`, `libadrenotools` и stripped `libc++_shared.so` (нужен Turnip `Mesa 26.3` на устройствах без системного `/odm/lib64/libc++_shared.so`, например Redmi Note 9 Pro / Adreno 618).
  - **Логирование ошибок `adrenotools` (`hook_impl.cpp`, `apkdriver.py`):** ошибки загрузки кастомного Vulkan-драйвера пишутся в `stderr` (`log.txt`), а `apkdriver.py` добавляет `libc++_shared.so` в `OWN`.
- **Четыре системные оптимизации хоста без потери качества графики (`opt25`, `SonicXShadowGenerations-shadow120-1080-opt25.apk`, `versionCode=6`):**
  1. **Auto-Lazy Multi-Chunk Pools (`gfx_vk_core.c`):** добавлена проверка `zc_low_ram()` (`<= 8 GiB`); при неустановленном `DM_VK_ZEROCOPY_LAZY` многочанковые пулы (`size > ZC_CHUNK`, например `624 MiB` `nvn(cpu)`) на устройствах с некэшируемым AHB (`zc_uncached()`) или `<= 8 GiB` RAM автоматически создаются в ленивом режиме, оставляя неиспользуемые GPU области в быстром кэшируемом CPU RAM (`19.3 GB/s` вместо `1.2 GB/s`) и экономя память под LPDDR4X/UFS 2.1.
  2. **Защита планировщика для 2+6 SoC и адаптивный спин (`perf_android.c`, `front_android.c`):** `dm_perf_replay_thread()` больше не привязывает поток реплея (`DM_PIN_REPLAY`) на 6+-ядерных SoC, если у них `<= 2` быстрых ядра (например, Snapdragon 720G 2+6), сохраняя привязку на 6-ядерном perf-кластере флагманов (Snapdragon 8 Elite); в `front_android.c` добавлена функция `sxsg_cpu_max_mhz()` — для SoC с пиковой частотой `< 2600 MHz` дефолт `DM_SVC_SPIN_US` снижается до `"0"` (Shadow) / `"4"` (Sonic) вместо `"8"` / `"16"`.
  3. **Авто-`LOAD_OP_DONT_CARE` на Adreno GMEM (`gfx_vk.h`, `gfx_vk_shader.c`, `gfx_vk_exec_*.inc`, `settings.tsv`):** добавлен живой переключатель `DM_VK_FAST_LOAD` (дефолт `1`). `spv_is_fsq_vs()` + флаг `fs_discard` в `vkshader_t` распознают первый non-indexed 3-вершинный draw с полноэкранным треугольником (без vertex attributes, без UBO-смещения XY, без discard/`gl_FragDepth`, без depth/stencil test, без blending, маска запись `0xf`, полное покрытие вьюпорта и ножниц) и до `pass_commit()` заменяет `VK_ATTACHMENT_LOAD_OP_LOAD` цветовых таргетов на `VK_ATTACHMENT_LOAD_OP_DONT_CARE`, устраняя лишнее чтение тайлов из DDR на тайловых GPU (Adreno/Mali).
  4. **Однопроходный FidelityFX CAS 1.0 + объединённый Present/Overlay (`shaders/cas.vert`, `shaders/cas.frag`, `gfx_vk_present.c`, `gfx_vk_tex.c`, `settings.tsv`):** добавлены `DM_VK_CAS` (дефолт `1`) и `DM_VK_CAS_SHARP` (`0.35`). Единый `vkCmdBeginRendering` рендерит картинку игры напрямую через 5-tap CAS при апскейле (`cw < dw || ch < dh`) или линейную выборку иначе, совмещая в одном тайловом проходе очистку чёрных полос (`LOAD_OP_CLEAR`), геймпад/HUD/FPS-оверлей (`ov_render`), освобождая view `im->full` в `vk_tex_view_drop_all()`.
- **Переключатель FSR (`Off` / `Low` / `High`) во вкладке Graphics (`opt25b` -> `opt25c`, `versionCode=8`):**
  - В меню паузы на вкладку **Graphics** добавлен живой переключатель `FSR` (`OVM_FSR`, `OVM_PER_TAB=7`, `OVM_FSR_SHIFT=9` в `overlay_layout.h`, `gfx_vk_present.c`, `front_android.c`).
  - Режимы `Off` (`0`), `Low` (`0.45`) и `High` (`0.85`) работают на **любом разрешении** (включая `1080p` и `1080p + 3D scale`) без перезапуска игры и сохраняются в `settings.txt` (`fsr=0/1/2`). Дефолт по SoC (`graphics_fsr_init`): `Off` на флагманах (`>= 2600 MHz`) и `Low` на средне-бюджетных SoC (`< 2600 MHz`).
- **Крупный релизный патч производительности и качества (`opt26`, `SonicXShadowGenerations-shadow120-1080-opt26.apk`, `versionCode=9`):**
  1. **Прямая пре-ротация в Present (`cas.vert`, `overlay.vert`, `overlay.frag`, `gfx_vk_present.c`):** поворот экрана (`ROTATE_90`/`270`) выполняется прямо в вершинных шейдерах с рендером непосредственно в `g_simg[idx]` — убраны промежуточный рендер-таргет `g_rot.img` (`-10..13 МБ` VRAM) и весь второй полноэкранный проход GPU (`-20..26 МБ/кадр` трафика памяти) на всех устройствах.
  2. **Полноценный AMD FidelityFX FSR 1.0 (`cas.frag`):** при апскейле (`cw < dw || ch < dh`) выполняется 12-tap **EASU** (направленная реконструкция диагональных краёв с анти-рингингом) + luma-guided **RCAS**, на 1:1 — **RCAS**, при `Off` — 1-tap выборка без нагрузки (Adreno & Mali).
  3. **Авто-`FP16` (`RelaxedPrecision`) для фрагментных шейдеров (`gfx_vk_shader.c`, `DM_VK_FP16=1`):** `spv_fp16_relax()` помечает безопасную ALU-математику цвета/освещения флагом `RelaxedPrecision` (исключая `FragCoord`, текстурные координаты/градиенты, `Bitcast` и `DepthReplacing`), снижая давление на регистры и ускоряя шейдерные ядра Adreno/Mali до ~2× по ALU без визуальных потерь.
  4. **Узкие барьеры между проходами (`gfx_vk.h`, `gfx_vk_core.c`, `gfx_vk_exec_passes.inc`, `DM_VK_NARROW_BAR=1`):** для проходов без записи в SSBO/storage-буферы (`!g_pass_wmem && !g_tf_in_pass`) барьер сужается с `ALL_GRAPHICS` до attachment/fragment стадий (`vk_barrier_gfx_pass_end_ex`), уменьшая простои биннинга на тайловых GPU.
  5. **Адаптивное перекрытие CPU↔GPU (`front_android.c`):** на средне-бюджетных SoC (`< 2600 MHz`) для SXSG автоматически выставляются `DM_VK_CB_DRAWS=128` и `DM_VK_PQ_MAX=2` (вместо `0` и `1`), обеспечивая параллельную запись и исполнение команд CPU и GPU; флагманы (`>= 2600 MHz`) сохраняют `0` / `1` для минимального input lag на 120 FPS.
- **Исправление `FP16 RelaxedPrecision` и узких барьеров без отката оптимизаций (`opt26b`, `SonicXShadowGenerations-shadow120-1080-opt26b.apk`, `versionCode=10`):**
  - **Двунаправленный dataflow-анализ `spv_fp16_relax()` (`gfx_vk_shader.c`, `DM_VK_FP16=1`):** вместо однопроходной проверки добавлен 8-итерационный forward+backward распространитель через `OpVariable` (`Function`/`Private`), `OpStore`/`OpLoad`, `OpAccessChain`, `OpVectorShuffle`, `OpCompositeConstruct`/`Extract`/`Insert`, `OpSelect` и `OpPhi`. В строгом **FP32** теперь гарантированно остаются: все `Input`-переменные фрагментного шейдера и `FragCoord`, любые вычисления до `OpImageSample*`/`OpImageFetch`/`OpImageGather`/`OpImageQueryLod` (UV-координаты, IBL-кубмапы колец, 3D Light Fields декораций), `OpImageFetch`/`OpImageRead`/`OpBitcast`/целочисленные преобразования и производные (`DPdx`/`DPdy`/`Fwidth`), `FDiv`/`FRem`/`FMod`, `Pow`/`Exp`/`Log`/`Sqrt`/`Normalize`/`Reflect`/`Refract`, `OpDot`, матричные операции, сравнения/`OpIsNan`, `StorageBuffer`/`OpFunctionCall`/атомарные операции; при этом безопасная ALU-математика цвета (`FAdd`/`FSub`/`FMul`/`Fma`/`FMix`/`FClamp`/`FMin`/`FMax` и др.) по-прежнему получает `RelaxedPrecision` (`FP16`).
  - **Усиление `DM_VK_NARROW_BAR=1` (`gfx_vk_core.c`, `gfx_vk_exec_draws.inc`):** в узкий межпроходный барьер добавлены `VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT` (источник) и `VK_PIPELINE_STAGE_GEOMETRY_SHADER_BIT` (приёмник), а учёт `g_pass_wmem` на быстром пути `prepare_draw` сделан безусловным (не только при `g_order_keep`). Все оптимизации `opt25`/`opt26` (`DM_VK_FP16`, `DM_VK_FAST_LOAD`, `DM_VK_NARROW_BAR`, прямая пре-ротация, FSR 1.0, auto-lazy pools, адаптивные `spin`/`cb_draws`/`pq_max`) сохранены включёнными.
- **Перевод `DM_VK_FP16`, `DM_VK_FAST_LOAD` и `DM_VK_NARROW_BAR` в opt-in (`opt26c`, `SonicXShadowGenerations-shadow120-1080-opt26c.apk`, `versionCode=11`):**
  - В `opt26b` выявлено, что мутация SPIR-V (`DM_VK_FP16=1`) инвалидирует 28 МБ кэш пайплайнов Turnip (`vk_pipeline_cache`) и заставляет 3 потока `prewarm` компилировать 1 249 пайплайнов на входе в уровень (скачок CPU до 105–106 °C), а также меняет IBL/bloom/light-field точность в шейдерах.
  - Переключатели `DM_VK_FP16` (`gfx_vk_shader.c`), `DM_VK_FAST_LOAD` (`gfx_vk_exec_state.inc`) и `DM_VK_NARROW_BAR` (`gfx_vk_core.c`, с сохранением правок надёжности) и их значения по умолчанию в `settings.tsv` переведены в `0` (opt-in через `env.txt`), возвращая 100% попадание в кэш Turnip и исходную FP32-точность освещения колец, лазеров и декораций при полном сохранении безопасных оптимизаций: прямой пре-ротации, AMD FSR 1.0 EASU+RCAS + меню `FSR: Off/Low/High`, auto-lazy multi-chunk пулов, защиты 2+6 SoC и адаптивных `DM_SVC_SPIN_US`/`DM_VK_CB_DRAWS`/`DM_VK_PQ_MAX`.
- **Исправление 3D Light Field + 2D LUT освещения, снижение расхода RAM и возврат безопасных GPU-оптимизаций (`opt27`, `SonicXShadowGenerations-shadow120-1080-opt27.apk`, `versionCode=12`):**
  - **Восстановление света колец, лазеров и декораций (`gfx_vk_tex.c` -> `cpu_content_tex`):** в upstream-базе `DM_GAME_TEX_CPU_UNCACHED && (f->compressed || is_cube)` отклоняло `NVN_TEXTURE_FLAGS_COMPRESSIBLE` до проверки `DM_NVN_CPU_TEX2D_FIRST_USE` и не пропускало несжатые 3D-текстуры (`NVN_TEXTURE_TARGET_3D` — объёмное зондовое освещение Light Field `fp_t_tcb_*`) и 2D LUT кривых затухания света (`RingFalloff_ddpn.ps`). Вычисление `allow_comp` теперь включает `t->d.target == NVN_TEXTURE_TARGET_3D || tex2d`.
  - **Снижение расхода RAM до ~1.2–1.7 ГБ (защита Termux/фона от `lmkd` OOM):** в `front_android.c` для SXSG выставлен `DM_VK_ZEROCOPY_LAZY=1` (3 гигантских пула суммарно `2264 MB` остаются ленивыми/выгружаемыми до реального использования GPU), а в `vk_tex_sweep()` (`gfx_vk_tex.c`) добавлено безопасное вытеснение холодных read-only текстур (`packaged && !gpu_w && !wseq && !novl && age >= PKG_IDLE`) при росте пула текстур выше `512 MiB` (целевой порог `448 MiB`, до `256` за проход).
  - **Реальные GPU-оптимизации без поломки кэша Turnip:** снова включены `DM_VK_FAST_LOAD=1` (`LOAD_OP_DONT_CARE` на непрозрачных полноэкранных треугольниках) и усиленный `DM_VK_NARROW_BAR=1` (`EARLY_FRAGMENT_TESTS_BIT` + `GEOMETRY_SHADER_BIT` + безусловный `g_pass_wmem`), тогда как `DM_VK_FP16=0` оставлен в opt-in.
- **Возврат UV-безопасного `opt26` FP16-освещения, LRZ glow и устранение перегрева CPU 106 °C (`opt27b`, `SonicXShadowGenerations-shadow120-1080-opt27b.apk`, `versionCode=13`):**
  - **Свет колец, лазеров и декораций с чистыми текстурами (`gfx_vk_shader.c`, `DM_VK_FP16=1`, `front_android.c`):** `spv_fp16_relax()` возвращён в `opt26`-режим на ALU освещения/шейдинга (`127..148`, `GLSL.std.450` `Pow/Exp2/Log2/Sqrt/Mix/Clamp` и др.), но сохранена полная двунаправленная защита UV-координат (`OpImageSample*`/`Fetch`/`Gather`/`QueryLod`/`Read`/`Write`), производных (`DPdx..FwidthCoarse`), `FragCoord`, `OpBitcast`, `ConvertFToU/S`, `StorageBuffer`, `OpFunctionCall` и атомарных операций через `OpVariable`/`OpStore`/`OpLoad`/`OpAccessChain`/`OpIsNan`/`OpSelect`/`OpPhi` — текстуры больше не багаются, а свет остаётся таким же, как в `opt26`. Также из `front_android.c` убран `DM_VK_LRZ_TOUCH=0`, чтобы Adreno Turnip LRZ не отбрасывал свечение колец и лазеров.
  - **Устранение перегрева CPU до 106 °C в хабе (`perf_android.c`, `front_android.c`):** в GPU-упоре (`GPU 9–12 ms` > `target 8.33 ms`, `CPU ~3 ms`) `hint_report()` теперь не передаёт в ADPF завышенное время (`cap = 90%`), добавлено 3-ступенчатое термо-снижение (`68 / 75 / 82 °C`: `10.4 / 13.3 / 16.67 ms` + ограничение репортируемых длительностей и запрет `notifyWorkloadIncrease` выше `68 °C` для Shadow / `74 °C` для Sonic), а для Shadow (`g_program_index == 0`) `DM_SVC_SPIN_US` снижен до `"0"` даже на флагманах.

---

## 3. Дорожная карта (Roadmap)

- [x] **Этап 1:** Dual-program запуск Sonic + Shadow, темы геймпадов, 1080p render targets + 1024 MiB GPU pool.
- [x] **Этап 2:** Базовый 120 FPS frame-pacing (`T0`) + энергосберегающий sleep (`0x007e4a7c`) + Turnip + Mali/Vulkan `opt1..opt11`.
- [x] **Этап 3:** Исправление залипания движения в хабе White Space (`CPathController::StepAlongPath` `0x01890d28/2c`).
- [x] **Этап 4:** Полное исправление физики и камеры на 120 FPS (`T1` в `checkSupport` + `0x01b9912c` в `CheckGround`) — подтверждено пользователем и логом `opt19`.
- [x] **Этап 5 (`opt20`):** Исправление бесконечного цикла на уровне Модерн Соника (`0x01890da4/a8` возвращён к стоку `0.001f`) и удаление временной диагностики `T2`/`T3`.
- [x] **Этап 6 (`opt21`):** Синхронное исправление задержки управления ходьбой/поворотами Classic + Modern Sonic (`UpdateYaw` + `BrakeHelper` + 5× `CheckBrake` `0.1f -> 0.05f`, удаление рассинхрона `0.02f` на `0x1c4f944`) и затухания 2D-ввода в воздухе (`CCorrectOnAir` `0.98f -> 0.99f`).
- [x] **Этап 7 (`opt22`):** Удаление полос на геймпаде в обоих играх (`redraw_sxsg_themes.py`), снижение задержки ввода (`DM_VK_SWAP_IMAGES=3`, `DM_VK_PQ_MAX=1`, `0.00826f`), и оптимизации под 30/60/120 FPS (`0x12e40d0`).
- [x] **Этап 8 (`opt23` + `opt23b` + `opt23c` + `opt23d`):** Фикс управления в воздухе (Classic + Modern 2D/3D: воздушный `CheckAirBrake` `0x01c485a0` / `0x01c51498` -> `0.05f`, `CCorrectOnAir` `0.99f -> 0.90f`), фикс 103 °C перегрева и возврат `FIFO` (`opt23b`), `opt23c` (parked-gated `DM_SVC_SPIN_US=16/8`, 8-поточный ADPF + 60 FPS headroom для Sonic, быстрый re-poll `vkGetRefreshCycleDurationGOOGLE`), и `opt23d` (`DM_NVN_ACQ_REPLAYED=1`, `DM_VK_PQ_MAX=1`, `0.00831f`, slerp `0x01c5a694`).
- [x] **Этап 9 (`opt24` + `opt24b` — Лаунчер первого запуска):**
  - Экран первого запуска (`LauncherActivity`: выбор `.nsp`, выбор `prod.keys`, кнопка «Распаковать» — нативная распаковка Shadow + Sonic NCA/BKTR-LZ4, реконструкция `mods/` через `SXMP`, установка вшитых `shaders.dmsv`, автозапуск `GameActivity`); при наличии данных лаунчер сразу переходит в игру. В `opt24b` добавлен `libc++_shared.so` в APK для корректной загрузки Turnip на Adreno 6xx и др. устройствах без системного `libc++_shared.so`.
- [x] **Этап 10 (`opt25` + `opt25b` + `opt25c` + `opt26` + `opt26b` + `opt26c` + `opt27` + `opt27b` — Крупный релизный патч производительности, памяти, термоконтроля и освещения):**
  - UV-безопасный `DM_VK_FP16=1` (`spv_fp16_relax` в `opt26`-режиме с двунаправленной защитой UV/Deriv/`FragCoord`/`Bitcast`), возврат `lrz_touch on`, загрузка 3D Light Field и 2D LUT (`cpu_content_tex`), `DM_VK_ZEROCOPY_LAZY=1` и вытеснение холодных read-only текстур при `> 512 MiB`, `DM_VK_FAST_LOAD=1`, усиленный `DM_VK_NARROW_BAR=1`, прямая пре-ротация в Present без `g_rot.img`, **AMD FSR 1.0 (`EASU 12-tap + RCAS`)** + меню `FSR: Off/Low/High`, защита 2+6 SoC и 3-ступенчатый ADPF-термоконтроль (`68/75/82 °C`) + `DM_SVC_SPIN_US=0` для Shadow против перегрева 106 °C.
- [x] **Этап 11 (`opt28`, `versionCode=14` — Глубокая кросс-девайсная термо- и CPU/GPU/RAM оптимизация без поломки света/текстур):**
  - **Термоконтроль и CPU idle:** возвращён `DM_VK_LRZ_TOUCH=0` для SXSG (убирает десятки `LRZ_ALL` стадий `vkCmdCopyImageToBuffer` + `vk_img_barrier_all` за кадр, сохраняя чистый свет как в `opt26`), `DM_SVC_SPIN=0` / `DM_SVC_SPIN_US=0` + `DM_QOS_MAP=1` для Shadow (убран busy-spin 30 потоков и `G_lock` ужат `1024 -> 64`), фоновый prewarm снижен до `2/1` потоков (`nice 15`, термо-пауза `12/40 ms`), исправлен баг 60 FPS в `perf_android.c` (теперь 3-ступенчатый ADPF термо-бэкофф + гистерезис + откат по батарее работают на `30/40/60/120 FPS`, плюс `hot_lo/mid/hi` clamp, GPU-bound clamp для Shadow и Sonic, и обрезка `max_extra=1` в `hint_threads_scan` при нагреве).
  - **GPU-барьеры, fast-load и Present CAS:** узкий `vk_img_barrier_lrz()` для `lrz_touch()`, расширен `try_fast_load()` на 4-вершинные полноэкранные triangle-strip проходы, в `shaders/cas.frag` + `gfx_vk_present.c` добавлена specialization constant `FSR_MODE` (`blit / RCAS / EASU+RCAS`) и `mediump`-арифметика цвета/EASU/RCAS при `highp` UV.
  - **Кросс-кадровое кэширование дескрипторов и L1-кэш пайплайнов:** 4-слотовое кольцо пулов дескрипторов (`g_psetc` / `DM_VK_PERSIST_DESC=1`), кросс-кадровый `g_tvc`, статический read-only `vk_drv0_const_buffer()`, `64×4` `g_smemo` (с поддержкой packaged и не-packaged текстур под `nvn_dirty_now()` + `g_pkg_rel_gen`, инкрементальной проверкой слотов, `img_w0_mask` и обновлением `used`/`last_use`/`pkg_used`/`vk_watch`), а также 64-входовой lock-free L1-кэш пайплайнов `g_pipe_l1`.
- [x] **Этап 12 (`opt29`, `versionCode=15` — Устранение перегрева Shadow Generations на 1080p без FSR):**
  - **Compute FP16 (`DM_VK_FP16_CS`):** `spv_fp16_relax_ex(..., int is_cs)` в `gfx_vk_shader.c` и флаг `DM_VK_FP16_CS` в `settings.tsv` перевели ALU-арифметику 84 image-writing compute-шейдеров Shadow (включая `tiled_deferred_rendering.ncs`) на `RelaxedPrecision` / FP16 при защите BuiltIn (`26/27/28/29/41/4420`), Workgroup/SSBO, координат и `OpBitcast`.
  - **Узкие compute-барьеры, persistent `c0` и 6-vertex FSQ:** в `gfx_vk_core.c` + `gfx_vk_exec_xfb.inc` тяжёлый `vk_img_barrier_all` вокруг `dispatch()` заменён узкими `vk_barrier_compute_before()` / `vk_barrier_compute_after()` (`tl_bar_state == 4`), добавлено кольцо persistent `c0` UBO-буферов `vk_pdrv_get()` (256×4 KiB) для `drv_shared()` / `g_smemo` с динамическим смещением даже при наличии SSBO, а `try_fast_load()` в `gfx_vk_exec_draws.inc` расширен на 6-вершинные неиндексированные полноэкранные проходы.
  - **ADPF-бэкофф и термо-пейсинг `DM_THERMAL_PACE=1`:** в `perf_android.c` добавлен `hot_lo` GPU-clamp (`<= target * 88 / 100`), ужесточены `hot_mid` (`75%/55%/72%`), `hot_hi` (`55%/40%/55%`) и GPU-bound CPU cap `65%`, ограничен `H.increase` (`soc_lim=64`, `bat_lim=37`), и добавлен предохранительный термо-пейсинг `DM_THERMAL_PACE` с гистерезисом (`78/84/89 °C` -> `60/40/30 fps`, остывание `72/77/82 °C`).
- [x] **Этап 13 (`opt31`, `versionCode=16` — Поддержка старых/бюджетных устройств, Android 10+ AThermal и узкие transfer/present-барьеры):**
  - **Android 10+ `AThermal` API и расширенный sysfs (`front_android.c`, `perf_android.c`, `gfx_vk_exec_pipelines.inc`):** добавлен `dm_android_thermal_status()` (динамическая загрузка `AThermal_acquireManager`/`AThermal_getCurrentThermalStatus` через `dlopen("libandroid.so")`, работает без root/sysfs под SELinux), расширен фильтр sysfs-зон (`soc`, `mtktscpu`, `tsens`, `g3d`, `big`, `little`, `cluster`, `ap_ntc` с исключением батареи/модема/trip), исправлен ранний `if (!g_hint) return;` в `dm_perf_frame()`, чтобы `DM_THERMAL_PACE=1` (и prewarm-паузы) работали на Android 10–12 без ADPF, а `hint_threads_scan()` пропускал обход `/proc/self/task` без `H.set_threads`.
  - **Vulkan 1.1 / 1.2 single-pass Pre-Rotation + CAS/FSR (`gfx_vk_present.c`):** для старых GPU/драйверов без `VK_KHR_dynamic_rendering` добавлены `cas_rp(clear)` и `cas_fb()`, что позволяет объединить CAS/FSR 1.0, прямую пре-ротацию (`g_pre`) и наложение оверлея в один render pass без отдельной рендер-цели поворота и без композиторского «CLIENT ROT_90».
  - **Узкие transfer/upload/present-барьеры (`gfx_vk_core.c`, `gfx_vk_exec_copies.inc`, `gfx_vk_tex.c`, `gfx_vk_present.c`):** добавлены состояние `tl_bar_state == 5` и `vk_barrier_transfer_before`/`vk_barrier_transfer_after`/`vk_barrier_upload`/`vk_barrier_present`; убраны глобальные `VK_PIPELINE_STAGE_ALL_COMMANDS_BIT` из `mtl_sub_copy`/`mtl_sub_fill`/`vk_ubd_land`/копий текстур/`lin_copy`/`present_window` и `vk_cmd_split_`/`mtl_sub_commit` upload-буферов, а пропущенные невалидные/self-копии больше не создают барьеры.
  - **RAM-лимиты для 4–6 ГБ устройств и учёт реального объёма GPU (`gfx_vk_core.c`, `gfx_vk_tex.c`, `gfx_vk_present.c`, `gfx_vk_exec_pipelines.inc`):** добавлен `vk_sys_ram_mb()`, масштабирующий лимит `zcf_max_bytes()` (`64/128/192/384 MiB`), `SCRATCH_BLOCK` (`4 MiB` при `<= 6.5 GiB` RAM), `IMG_BLOCK` (`16 MiB`), `want_n` swapchain-буферов (`3`), число потоков prewarm (`1`) и пороги вытеснения холодных текстур (`256/384/512 MiB`, idle `900/1200/1800` кадров) по фактическому `im->gpu_bytes` (учитывает 4–8× размер CPU-декодированных BC-текстур), плюс возврат лишних пустых `imgblk` блоков в ОС через `vkFreeMemory`.
- [x] **Этап 14 (`opt31`, `versionCode=17` — Redmi / Adreno 618: 10–20 FPS на 540p+FSR при холодном SoC):**
  - **GPU turbo при отказе ADPF (`perf_android.c`, `front_android.c`, `android.tsv`, `nsp_extract_jni.c`):** при `ADPF session refused` `DM_GPU_TURBO=0` автоматически заменяется термо-защищённым `auto` (выкл. при SoC>=72 / bat>=39 / AThermal>=2, вкл. при <=64/<=37/0 и пропуске кадров); убран ложный выключатель `g_gpu_mean > 30 ms`; на mid/low SoC дефолт `auto`; `DM_VK_CB_DRAWS=0` вместо `128`.
  - **Быстрый FSR на слабых GPU (`gfx_vk_present.c`, `DM_VK_FSR_EASU=auto`):** Adreno <650, Mali T/G5x/G6x/G71/72/76/77, PowerVR используют билинейный+RCAS (5 tap) вместо 12-tap EASU (было +7–8 мс/кадр).
  - **FP16 для G-Buffer (`gfx_vk_shader.c`):** одноканальный `OpImageFetch` (глубина) остаётся FP32, многоканальные fetch'и не блокируют FP16: у `tiled_deferred_rendering` (25 мс/кадр на Adreno 618) доля FP16-операций 7.6% -> 24.5%.
- [x] **Этап 15 (`opt32`, `versionCode=36` — Восстановление и кросс-девайсная оптимизация для старых и мощных устройств):**
  - **Восстановлены ключевые GPU/термо-оптимизации (`gfx_vk_shader.c`, `gfx_vk_exec_xfb.inc`, `perf_android.c`, `front_android.c`, `settings.tsv`):** возвращены `DM_SXS_FAST_AO=1` (ранний выход тяжёлых 261-tap HBAO шейдеров), `DM_SXS_FAST_SSSS=1` (прямой расчёт diffuse+specular в compute без 2× полноэкранного `ssss_blur.ps`), термо-пейсинг `DM_THERMAL_PACE=1` (`78/84/89 °C`), а на mid/low SoC (`< 2600 MHz`) при отказе ADPF сохраняется авто-турбо даже с legacy `DM_GPU_TURBO=0` в `env.txt` (для флагманов выставляется явный `off`).
  - **Обобщённая оптимизация подгрупп и ускорение CPU-реплея (`gfx_vk_core.c`, `gfx_vk_exec_descriptors.inc`, `gfx_vk_exec_pipelines.inc`, `gfx_vk_exec_draws.inc`, `front_android.c`, `build.py`):**
    - `vk_sxs_tile_sg_pin()` обобщён на **любые Adreno 6xx/7xx GPU с `subgroupSize == 128`** (включая Redmi Adreno 618), фиксируя `subgroup 64` для 8×8 compute-шейдеров `tiled_deferred_rendering` (`DM_SXS_TILE_SUBGROUP=0` выключает), без влияния на Adreno 830 (`subgroupSize 64`).
    - Расширен `MEMO_REFS` (`32 -> 48`) в `g_smemo` для кэширования большего числа PBR-фрагментных шейдеров Shadow; оставлены 4-аккумуляторные хэши `set_hash()`/`driver_hash()`, 4× `memcpy` в `drv_segment()`, линейно-пробуемая prehashed таблица `pipe_map_get`/`pipe_map_put`, MRU-поиск `g_smemo_last`, защита `g_pset_safe` при нехватке пула и `-fomit-frame-pointer` в release-сборке.
    - В `zone_is_soc()` отфильтрована служебная строка Qualcomm `"socd"` (процент батареи не принимается за °C чипа), в `task_ticks()` потоки `vk prewarm`/`vk compute warm` исключены из ADPF, исправлена гонка `g_frame_gpu_mu`, а `try_fast_load()` пропускает клиппируемые Shadow VS без `depth_clamp`.
- [x] **Этап 16 (`opt33`, `versionCode=37` — Снижение CPU-пробуждений, стартового нагрева и мьютексов реплея):**
  - **Отключение неиспользуемого 200 Гц гироскопа и акселерометра SXSG (`front_android.c`, `01005EA01C0FC000/android.tsv`, `settings.tsv`):** добавлена поддержка полного отключения IMU (`DM_MOTION=0` + `DM_SHAKE_G=0`), убирающая ~400 пробуждений `input_thread`/сек, питание датчиков и опрос `Display.getRotation` через JNI (вкл. обратно через `env.txt`); скоуп `DM_MOTION` и `DM_SHAKE_G` в `settings.tsv` переведён в `profile`.
  - **Термо-троттлинг и точечный прогрев `compute_warm()` (`gfx_vk_exec_xfb.inc`, `settings.tsv`):** снижен приоритет потока прогрева (`nice 15`), добавлены термо-паузы (12/40 мс при `soc >= 70/78`, `bat >= 39/41`, `ts >= 2/3`), запись реально использованных compute-ключей в `vk_cpipes[_pN].bin` (на повторных запусках компилируются только нужные движку шейдеры вместо 246 бандловых, настройка `DM_VK_COMPUTE_WARM_ALL=1` отключает отбор) и L1-кэш `g_cpipe_l1[16]` в `dispatch()`.
  - **Беcблокировочные L1-кэши горячего пути реплея (`gfx_vk_exec_passes.inc`, `gfx_vk_exec_pipelines.inc`, `gfx_vk_exec_descriptors.inc`):** добавлены `t_rp_l1[64]` и `g_fb_l1[64]` через `driver_hash` для `rp_get()`/`fb_get()` (снятие ~240 блокировок `g_rp_mu` за кадр), `g_sh_l1[256]` и точный дифф `g_pipe_gen` в `bind_program()`, а также per-stage снимок `g_tex_snap` в `stage_set()` (убраны повторные атомики и вызовы `nvn_dirty_now()`/`mtl_last_fence()` на каждую текстуру).
  - **Тесты и релизная сборка (`opt33`, `versionCode=37`):** 84/84 тестов в 16 наборах (`tests/test_opt28_perf_thermal.py`, `test_android_motion.py`, `test_settings.py`, `test_vk_indirect_compute.py` и др.) пройдены; `libdmhost.so` (2137 KB) собран, APK `.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt33.apk` (SHA-256 `b9a3bad275dbf24664cf2ef8bbc2df5e1c37fa8578cde8dbd51f48f86064482a`) проверен и установлен.
- [x] **Этап 17 (`opt34`, `versionCode=38` — Профиль `Diagnostics`, фикс артефактов/чёрной модели, анти-нагрев CPU/GPU и 900p):**
  - **NaN/Inf-безопасный FP16 и рост покрытия compute PBR (`gfx_vk_shader.c`, `gfx_vk_pipeline_cache.inc`):** из FP16 исключены `OpFDiv` (`136`) и трансцендентные/нормализующие GLSL-операции (`Pow`, `Exp`, `Log`, `Exp2`, `Log2`, `Sqrt`, `InverseSqrt`, `Length`, `Normalize`, `Reflect`), дававшие переполнение (`> 65504`) при взрывах пушки в Space Colony ARK и андерфлоу (`NaN`/чёрная модель Shadow в выборе актов); в compute-шейдерах с `OpImageWrite` снята ложная FP32-блокировка чтения `StorageBuffer`, поднят `PCACHE_ABI=2` для пересборки кэша.
  - **Снятие рабочих потоков Shadow с Prime-ядер 4.32 ГГц (`perf_android.c`, `hle_thread.c`, `front_android.c`, `settings.tsv`):** добавлен `DM_PIN_GUEST=perf` (`dm_perf_guest_thread()`), привязывающий гостевые потоки Shadow на флагманах (`lo >= 3000 MHz && hi > lo`) к производительному не-Prime кластеру (на Redmi/слабых SoC не ограничивает ядра; для Sonic 120 FPS выключен).
  - **Мульти-материальный кэш дескрипторов и пресет `900p` (`gfx_vk_exec_descriptors.inc`, `loader.c`, `front_android.c`, `gfx_vk_present.c`):** `MEMO_WAYS` расширен с `4` до `8` со слотом по паре `(shader, hash)` без затирания материалов uber-шейдеров; добавлен режим `900p` (`1600×900`, `was[24]` в `loader.c`).
  - **Тесты и релизная сборка (`opt34`, `versionCode=38`):** 88/88 тестов в 17 наборах пройдены (`OK`); `libdmhost.so` (`2139 KB`) собран, APK `.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt34.apk` (SHA-256 `353b1067fe742668c498097c310e4ca608413228ebd55c68bf746cae9e55dc86`) проверен и установлен.
- [x] **Этап 18 (`opt35`, `versionCode=39` — Живой профиль графики `Quality: High / Performance` и адаптивный старт для слабых/средних GPU):**
  - **Нативные пресеты Shadow (`nxnative/dm/host/loader.c`, `dm.h`, `settings.tsv`):** добавлена функция `dm_game_quality_patch(int perf)` (для verified Shadow `29245e5bfa9bc355b168da16e9346b2a`, 18 проверенных AArch64-слов, `DM_SXS_QUALITY`), на лету переключающая нативные Needle RenderJobs (`BloomJob`, `FXAAJob`, `DOF2Job`, `ChromaticAberrationJob`, `DirectionalRadialBlurJob`, `VignetteJob`) через `BaseJob::SetEnabled(false)`, ограничивающая каскады теней с `4` до `2` (`ShadowMapRenderJob::Execute` `0x1738960/64`) и снижающая разрешение теневых карт `1024x1024 -> 512x512` в конструкторе/создании/сеттере/коллбэке `FxRenderTargetSetting` (`0x128f044/4c`, `0x520740/48`, `0x520684..90`, `0x166bc1c/2c`) без разрыва UVs, геймплея, освещения и HUD; в режиме `High` все 18 инструкций атомарно восстанавливаются в сток.
  - **Пункт `Quality` в меню Graphics и дефолты для слабых SoC (`overlay_layout.h`, `front_android.c`, `gfx_vk_present.c`):** во вкладку Graphics добавлена живая кнопка `Quality` (`High` / `Performance`, `OVM_PER_TAB=8`, безопасный бит `OVM_QUALITY_BIT=11`, сохранение `quality=` в `settings.txt`), авто-включающаяся в `Performance` (и `540p` при отсутствии `resolution=`) на средне-бюджетных SoC (`sxsg_cpu_max_mhz() < 2600`, например Redmi Adreno 618), оставляя `High` по умолчанию на флагманах с возможностью ручного переключения на обоих классах устройств.
  - **Тесты и релизная сборка (`opt35`, `versionCode=39`):** 107/107 тестов в 18 наборах пройдены (`OK`, включая `TestOpt35QualityPreset`); `libdmhost.so` (`2142 KB`) собран, APK `.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt35.apk` (SHA-256 `68945656daf1957b28f3292959fe1c681a3e07de7605788654a2efffcad3ba30`) проверен, скопирован в `/sdcard/` и установлен.
- [x] **Этап 19 (`opt36`, `versionCode=40` — Фикс зависания картинки в `Quality: Performance`, исправление артефактов ARK/выбора актов, отмена теплового троттлинга и реальное снижение нагрева CPU):**
  - **Починённый пресет `Quality: Performance` (`nxnative/dm/host/loader.c`):** убрано отключение цепочечных джобов `FXAAJob`/`ChromaticAberrationJob`/`VignetteJob` (дававшее замирание кадра без переключения выходного буфера `0x35/0x36`), добавлен живой обход чтения `FxBloomParameter->enable` в Tonemap (`0x16fc234`); в итоге `Performance` безопасно отключает `Bloom` + `DOF2` + `RadialBlur` и урезает тени до `512x512x2` (16 проверенных слов).
  - **Чистая графика флагманов и удаление артефактов (`nxnative/dm/android/front_android.c`, `gfx_vk_pipeline_cache.inc`):** на флагманах (`!low_clock`) по умолчанию возвращены точный FP32 (`DM_VK_FP16=0`, `DM_VK_FP16_CS=0`), стоковый `LRZ touch` и полная отрисовка `SSSS` кожи (`DM_SXS_FAST_SSSS=0`, на слабых SoC `< 2600 MHz` сохраняется быстрый режим), а `PCACHE_ABI=3` автоматически пересобирает кэш пайплайнов (убирает артефакты взрыва пушки в Space Colony ARK и чёрную модель Shadow при выборе актов).
  - **Снятие искусственного теплового троттлинга (`nxnative/dm/android/perf_android.c`, `settings.tsv`):** `DM_THERMAL_PACE` выключен по умолчанию (`0`, опционально включается через `env.txt`), удалены искусственное растягивание целевого периода `ADPF thermal tier 1/2/3`, занижение `hint_report` (`40-90%` `hot_lo/mid/hi`) и срез рабочих потоков (`max_extra=1`), игнорируются всплески загрузочных экранов (`>= 2.5x` периода), убрав плавающий FPS на 60/120 Гц.
  - **Снижение реального нагрева CPU в хабе и уровнях (`nxnative/dm/android/front_android.c`, `gfx_vk_exec_pipelines.inc`, `gfx_vk_exec_xfb.inc`):** `DM_PIN_GUEST=perf` теперь удерживает рабочие потоки обоих режимов (Shadow и Sonic), а также фоновую компиляцию `vk prewarm` и `vk compute warm` вне 4.32 ГГц Prime-ядер; `temp_watch()` при наличии подсистемных датчиков (`cpuss`/`gpuss`) читает их вместо скачущих одиночных ядер.
  - **Тесты и релизная сборка (`opt36`, `versionCode=40`):** 107/107 тестов в 18 наборах пройдены (`OK`); `libdmhost.so` (`2140 KB`) собран, APK `.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt36.apk` (SHA-256 `1bcea6c5fa2389754f78c7971b935c20d9a1bb9359dbde89aed91fa0a10237bf`) проверен, скопирован в `/sdcard/` и установлен.
- [ ] **Этап 20 (Опционально):**
  - Перенести оффсеты Sonic Generations v0 (`cf18321e388fe490cdf35e548c70716f`) на Sonic v1 (`d91c67509c6aed8d949e33c6b1aee307`), подтягивать при необходимости обновления из `upstream`.

---

## 4. Критичные ограничения (грабли)
1. **НЕ снижать `0x01890da4/a8` ниже стоковых `0.001f`:** это условие выхода из безлимитного цикла `CPathController::StepAlongPath` (`while`); на больших координатах `1e-5f < ULP(float32)` вешает игру намертво под 100% CPU. Снижать нужно ТОЛЬКО входную проверку `0x01890d28/2c`!
2. **НЕ менять `0x00e7d1b8`** (`input.m_minDeltaTime` в `checkSupport` должен оставаться `1/60.0f`): в `hkSimplexSolverSolve` это верхний предел `elapsed_time`, его уменьшение ломает солвер раньше времени.
3. **НЕ менять `0x01b99130`** (`CheckGround` `60.0f`): уменьшает глубину притягивания к земле вдвое.
4. **НЕ допускать рассинхрона порога входа в торможение (`CheckBrake` callers, напр. `0x01c4f944/48`) и порога выхода по скорости в `BrakeHelper` (`0x01c5f818/1c`)**, и **НЕ менять `0x01c5f858`** в `BrakeHelper` (там `0.1f` — мёртвая зона стика, а не скорость).
5. В APK нативные библиотеки (`libvulkan_freedreno.so`, `libdmhost.so`) и `classes.dex` **должны** храниться без сжатия (`ZIP_STORED`, `compress=0`).
6. **Не запускать** игру из скриптов агента и **не менять** `/sdcard/Android/data/org.nx2a.t01005ea01c0fc000/files/settings.txt` автоматически.
7. **Что не хранится в Git (только локально):** `.work/` (APK, сборки `libdmhost.so`, `sxsg_mods.bin`, распакованные NSO `main.patched.bin`, `shaders.dmsv`) и ключ подписи `/data/data/com.termux/files/home/.config/nx2android/signing-key.json`.

---

## 5. Рабочие команды для продолжения

### Сборка `libdmhost.so`, `libadrenotools` и шейдеров
```bash
cd /data/data/com.termux/files/home/nx2android && \
python3 nxnative/dm/android/build.py --game 01005EA01C0FC000 \
  --ndk /data/data/com.termux/files/home/Android/Sdk/ndk/29.0.14206865 \
  --release --adrenotools --out .work/shadow1080-opt36
```

### Сборка APK `opt36` (с лаунчером первого запуска, шейдерами, `sxsg_mods.bin` и `libc++_shared.so`)
```bash
cd /data/data/com.termux/files/home/nx2android && \
python3 nxnative/dm/android/tools/pack_sxsg_apk.py \
  --libdmhost .work/shadow1080-opt36/libdmhost.so \
  --adrenotools-dir .work/shadow1080-opt36 \
  --sxmp .work/sxsg-opt24/sxsg_mods.bin \
  --shadow-shaders .work/sxsg-input/01005EA01C0FC000_build/android/shaders.dmsv \
  --sonic-shaders .work/sxsg-sonic-input/01005EA01C0FC001_build/android/shaders.dmsv \
  --version-code 40 \
  --out .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt36.apk
```

### Проверка целостности и подписи APK
```bash
cd /data/data/com.termux/files/home/nx2android && \
/data/data/com.termux/files/home/Android/Sdk/build-tools/36.0.0/apksigner verify \
  .work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt36.apk
```

### Установка APK на устройство (без автозапуска)
```bash
su -c 'cp /data/data/com.termux/files/home/nx2android/.work/final-artifacts/SonicXShadowGenerations-shadow120-1080-opt36.apk /data/local/tmp/opt36.apk && chmod 644 /data/local/tmp/opt36.apk && pm install -r /data/local/tmp/opt36.apk && rm -f /data/local/tmp/opt36.apk'
```

### Чтение лога игры (`log.txt`)
```bash
su -c '/data/data/com.termux/files/usr/bin/python3 -' <<'EOF'
with open("/sdcard/Android/data/org.nx2a.t01005ea01c0fc000/files/log.txt", "r", errors="replace") as f:
    for line in f:
        if any(k in line for k in ("[fps]", "[nvn]", "[vk]", "[RED]")):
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
