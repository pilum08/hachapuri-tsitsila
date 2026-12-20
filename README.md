# Хачапури Цицила

Уютный 2D-симулятор грузинского ресторана на **Godot 4.7.2** (GDScript, рендерер **GL Compatibility**).  
Игрок называет свой ресторан, принимает заказы, готовит грузинские блюда по этапам пальцем, наливает напитки, получает звёзды и деньги, а потом шаг за шагом превращает облезлую забегаловку в роскошный зал.

**Страница игры:** <https://pilum08.github.io/hachapuri-tsitsila/> · **Скачать APK:** [v1.2.0, 73,3 МБ](https://github.com/pilum08/hachapuri-tsitsila/releases/download/v1.2.0/hachapuri-tsitsila.apk)

![Главное меню](art-source/screenshots/02_menu_main.png)
![Зал ресторана](art-source/screenshots/06_restaurant_luxury.png)
![Хинкали — защипывание](art-source/screenshots/15_khinkali_pinch.png)

## Что уже работает

- **Главное меню** с названием игры, вводом названия ресторана, продолжением сохранённой игры и кнопкой выключения звука.
- **Полный цикл заказа:** гость → пузырь с заказом (1–2 блюда + напиток + капризы) → готовка → налив напитка → подача → оценка 1–5 звёзд → деньги и чаевые.
- **6 блюд:** хачапури по-аджарски и хинкали (доступны сразу), харчо (2 уровень), хачапури по-имеретински (3), лобио (4), пхали (5).
- **3 напитка:** вино (бокал), чача (маленькая рюмка), тархун (высокий стакан).
- **6 гостей с характерами:** Гия, Тамара, Лука, Нино, Бадри, Манана — у каждого терпение, щедрость, любимые/нелюбимые ингредиенты и склонность к капризам.
- **Мини-игры:** раскатка теста, выбор начинки, защипывание хинкали пальцем по кругу, бросок в кипяток, большой таймер и шумовка, перец; замес теста, выбор сыра, лепка лодочки/лепёшки по пунктиру, печь с таймером, масло и яйцо; выбор ингредиентов, закладка по порядку, помешивание/толкушка, таймер; рубка, лепка шариков, гранат; налив с удержанием и зелёной зоной.
- **Оценка:** точность заказа, вкус ингредиентов, таймеры, аккуратность, напиток, скорость подачи; неверный напиток не даёт получить выше 3 звёзд.
- **Оформление зала:** 6 категорий × 5 уровней (мебель, шторы, обои, пол, потолок, люстры), покупка сразу видна в зале; уют повышает чаевые, терпение и поток гостей.
- **Кошечка Цицила** на подоконнике: мурлычет и радуется, когда гости довольны; её можно погладить нажатием.
- **Сохранение** в `user://hachapuri_tsitsila_save.json` (деньги, декор, блюда, название, уровень, звук).
- **24 коротких звука, 3 цикла (кипение, налив, растирание) и фоновая музыка** — всего 28 WAV, процедурно сгенерированных; кнопка звука в меню и в зале.
- **Управление только касанием/мышью:** крупные кнопки, адаптивная вёрстка, зафиксирована **альбомная ориентация**.
- **Автотесты:** 237 проверок логики, мини-игр, сохранения и экранов.

### Графика

В версии **v1.2.0** вся игровая графика приведена к единому стилю по референсу заказчика: плотный тёмно-коричневый живой контур, гуашево-акварельная фактура с бумажным зерном, тёплая охристо-терракотовая палитра и грузинский колорит. Гайд стиля — [art-source/STYLE.md](art-source/STYLE.md), референс — [art-source/reference/style.png](art-source/reference/style.png).

- **Гости:** 6 персонажей × 3 настроения перерисованы как карикатуры с характерами — папаха и чоха с газырями у Гии, красный платок и очки у Тамары, кудри и рюкзак у Луки, пучок и бокал у Нино, жилет и усы у Бадри, шляпа с пером и веер у Мананы.
- **Зал:** старт остался бедным и обшарпанным — тёплая штукатурка с потёками, трещинами и облупившейся краской, старое окно с видом на Тбилиси и крепость, редкая и тощая виноградная лоза, пластиковые стулья. С каждым купленным уровнем декора лоза становится всё пышнее (5 стадий, art/hall/vine_0…4.png), а 30 улучшений (6 категорий × 5 уровней) заметно преображают зал.
- **Мини-игры:** рисованная печь с живым пламенем, чугунная кастрюля и глиняный котёл, хинкали с защипами, тесто и скалка; все ингредиенты в выборе, закладке и топпингах получили рисованные иконки (21 основная + рис, лук, чеснок, зелень, масло, яйцо, гранат).
- **Интерфейс:** макет, размеры и читаемость сохранены; добавлены тёплая палитра, бумажное зерно общим слоем и тёмно-коричневые контуры.
- **Как сделано:** гости, кошечка, иконки, окно с Тбилиси, обои, лоза, текстуры мини-игр и фактуры выполнены процедурными скриптами Python (Pillow/OpenCV) — исходники в [art-source/restyle](art-source/restyle). Одобренные в пробном пакете иллюстрации (фасад для меню, угол зала для фона кухни и заставки, тарелка хинкали) получены локальным Stable Diffusion 1.5 + IP-Adapter и доработаны скриптами — концепты и описание в [art-source/preview](art-source/preview). Часть старых слоёв зала сохранена и приведена к палитре скриптом [hall_finish.py](art-source/restyle/hall_finish.py). Пайплайн, промпты и Photoshop-исходники предыдущей версии — в [art-source/ai-pipeline](art-source/ai-pipeline) и [art-source/photoshop](art-source/photoshop).
- Все 32 экрана — в [art-source/screenshots](art-source/screenshots); список ассетов, инструментов и лицензий — в [CREDITS.md](CREDITS.md).

## Блюда и открытие

| Уровень | Блюдо | Этапы | Таймер |
|---|---|---|---|
| 1 | Хачапури по-аджарски | замес → сыр → лодочка → печь → масло и яйцо → подача | 14 с, идеально 7.0–10.5 с |
| 1 | Хинкали (4 шт.) | раскатка → начинка → 4 защипа → кипяток → варка → шумовка → перец → подача | 14 с, идеально 6.5–10.5 с |
| 2 | Харчо | мясо и характер → закладка 5 продуктов → помешивание 2 оборота → варка → подача | 13 с, идеально 6.0–9.5 с |
| 3 | Хачапури по-имеретински | замес → сыр → круглая лепёшка → печь → масло → подача | 14 с, идеально 7.0–10.5 с |
| 4 | Лобио | фасоль и добавка → закладка 5 продуктов → 12 нажатий толкушкой → варка → подача | 12 с, идеально 5.5–9.0 с |
| 5 | Пхали | основа и орехи → рубка → 3 шарика круговыми движениями → гранат → подача | без огня |

Порог опыта для уровней 1–6: `0, 10, 24, 44, 70, 105`.

## Как открыть и запустить

1. Установите **Godot 4.7.2** (или совместимую 4.x): [godotengine.org/download](https://godotengine.org/download/).
2. Импортируйте папку проекта: в менеджере проектов Godot нажмите «Импорт», выберите `project.godot`.
3. Нажмите **F5** (Запуск проекта). Главная сцена — `scenes/menu.tscn`.
4. На компьютере мышь работает как палец; на Android — касание.

Проверено: Godot 4.7.2 stable, Windows 11, рендерер GL Compatibility.

## Структура проекта

```
project.godot            настройки проекта (1280×720, canvas_items/expand, альбомная ориентация, GL Compatibility)
export_presets.cfg       пресет Android (APK, debug-подпись, arm64-v8a + armeabi-v7a)
scenes/                  menu.tscn, restaurant.tscn, kitchen.tscn
scripts/
  autoload/              DataRegistry, GameState, AudioManager
  data/                  DishData, DrinkData, DecorItemData, GuestData (классы ресурсов)
  logic/                 RatingCalculator — подсчёт звёзд, счёта, чаевых
  screens/               menu.gd, restaurant.gd, kitchen.gd
  ui/                    UiKit, HallView, UpgradeShop, RecipesBook
  minigames/             MinigameBase, khinkali.gd, hachapuri.gd, pot_dish.gd, pkhali.gd, drink.gd
resources/
  dishes/                6 .tres-блюд
  drinks/                3 .tres-напитка
  decor/                 30 .tres-предметов декора (6 категорий × 5 уровней)
  guests/                6 .tres-гостей
art/                     PNG-графика: зал (слои по уровням), гости, кошечка, блюда, напитки, UI, иконки
audio/                   28 WAV-файлов (24 звука, 3 цикла + музыка)
fonts/                   Neucha, Russo One (OFL) + тексты лицензий
tests/                   test_runner — автотесты; screenshot_runner — скриншоты
tools/                   build_apk.ps1, publish_github.ps1, verify_release.ps1, build_site_assets.py, setup_android_env.py
art-source/              исходники: STYLE.md и референс, preview (одобренные концепты), restyle (генераторы v1.2.0), ai-pipeline и photoshop (прошлая версия), скриншоты, генератор звука
docs/                    одностраничный сайт игры для GitHub Pages (HTML/CSS/JS, WebP-ассеты, шрифты, иконки)
build/                   готовый APK (не коммитится в git)
```

## Как добавить новый контент без правки логики

Все данные читаются `DataRegistry` из папок `resources/` при старте. Достаточно создать новый `.tres` с нужным скриптом:

- **Новое блюдо:** файл в `resources/dishes/` со скриптом `DishData`. Укажите `flow_type` (`khinkali`, `hachapuri`, `pot`, `pkhali`), `unlock_level`, `base_price`, `ingredient_groups` и `flow_params` (таймер, форма, порядок продуктов, действие). Мини-игра подхватится автоматически.
- **Новый напиток:** `.tres` в `resources/drinks/` (`DrinkData`: сосуд `wine_glass`/`shot`/`tall_glass`, цвет, цена, иконка).
- **Новый гость:** `.tres` в `resources/guests/` (`GuestData`: терпение, характер, любимые ингредиенты, шанс каприза, уровень открытия). Спрайты `art/guests/<prefix>_neutral|happy|angry.png`.
- **Новый декор:** `.tres` в `resources/decor/` (`DecorItemData`: категория, уровень, цена, уют, путь к PNG-слою). Категория и уровень появляются в магазине автоматически.

Пример `flow_params` для блюда в котле:

```gdscript
flow_params = {
    "choose_groups": [0, 1],
    "add_sequence": [{"id": "meat", "name": "Мясо", "color": "#8a4b36"}, ...],
    "action": "stir",             # или "mash"
    "action_goal": 2.0,           # оборотов или нажатий
    "timer_total": 13.0, "perfect_start": 6.0, "perfect_end": 9.5,
    "ok_start": 4.5, "ok_end": 11.2
}
```

## Тесты и проверка

```powershell
# Автотесты (237 проверок: данные, оценки, сохранение, все мини-игры, экраны, полный цикл кухни)
.tools\godot\Godot_v4.7.2-stable_win64_console.exe --headless --path . res://tests/test_runner.tscn --quit-after 900

# Скриншоты всех экранов в art-source/screenshots (нужен реальный рендер, не --headless)
.tools\godot\Godot_v4.7.2-stable_win64_console.exe --path . res://tests/screenshot_runner.tscn --resolution 1280x720
```

## Сборка APK для Android

### Что было проверено в окружении и чего не хватало

| Компонент | Было | Что сделано |
|---|---|---|
| Godot 4 | exe не в PATH, лежал zip в «Загрузках» | Распакован в `.tools/godot/Godot_v4.7.2-stable_win64_console.exe` |
| Шаблоны экспорта Android | в `%APPDATA%/Godot/export_templates/4.7.2.stable` были только web-шаблоны | Скачан `Godot_v4.7.2-stable_export_templates.tpz`, извлечены `android_debug.apk`, `android_release.apk`, `version.txt` |
| JDK 17 | не было (только JRE 8) | Скачан портативный Temurin JDK 17.0.21.1 в `.tools/jdk/` |
| Android SDK | отсутствовал | Скачаны cmdline-tools, установлены `platform-tools`, `platforms;android-35`, `platforms;android-36`, `build-tools;35.0.0`, `build-tools;36.0.0` в `.tools/android-sdk/` |
| Debug-keystore | отсутствовал | Создан `.tools/keystores/debug.keystore` (alias `androiddebugkey`, пароль `android`) |
| GitHub CLI | не было | Скачан портативный `gh` в `.tools/gh/`; репозиторий и релизы опубликованы (используется сохранённый Windows Git Credential Manager; токен в файлы не записан) |
| Git | установлен | Локальный репозиторий создан, коммиты сделаны |
| Adobe Photoshop 2021 | установлен | Ранние исходники прошлой версии: многослойные `.psd` и JSX-скрипты в `art-source/photoshop`. Графика v1.2.0 — процедурные скрипты Python (Pillow/OpenCV) и одобренные локальные SD 1.5 + IP-Adapter концепты фонов |

> Секреты и keystore в репозиторий не попадают: `.tools/`, `build/`, `*.keystore`, `*.jks`, `*.apk` в `.gitignore`.

### Быстрая сборка

```powershell
powershell -ExecutionPolicy Bypass -File tools\build_apk.ps1
```

Скрипт сам находит Godot, JDK и Android SDK в `.tools/`, проверяет шаблоны и запускает экспорт. Результат: `build/hachapuri-tsitsila.apk`.

### Ручная сборка

```powershell
$env:JAVA_HOME   = "C:\Games\hachapuri\.tools\jdk\jdk-17.0.21.1+2"
$env:ANDROID_HOME = "C:\Games\hachapuri\.tools\android-sdk"
$env:Path = "$env:JAVA_HOME\bin;$env:ANDROID_HOME\platform-tools;$env:Path"
.\tools\godot\Godot_v4.7.2-stable_win64_console.exe --headless --path . --export-debug "Android" build\hachapuri-tsitsila.apk
```

Параметры пресета `Android` в `export_presets.cfg`: формат **APK**, `use_gradle_build=false` (готовая шаблонная сборка), архитектуры `arm64-v8a` и `armeabi-v7a`, `package/unique_name="com.tsitsila.hachapuri"`, имя приложения «Хачапури Цицила», иконки `art/icon_192.png` и адаптивные `art/icon_adaptive_fg.png` / `icon_adaptive_bg.png`, подпись debug-ключом, без лишних разрешений.

### Настройка окружения с нуля

1. **Godot 4.7.2:** скачать `Godot_v4.7.2-stable_win64.exe.zip` со страницы релизов Godot и распаковать в `.tools/godot`.
2. **Шаблоны экспорта:** скачать `Godot_v4.7.2-stable_export_templates.tpz` и извлечь из `templates/` файлы `android_debug.apk`, `android_release.apk`, `version.txt` в `%APPDATA%\Godot\export_templates\4.7.2.stable\`.
3. **JDK 17:** `winget install EclipseAdoptium.Temurin.17.JDK` или распаковать портативный Temurin 17 в `.tools/jdk/`.
4. **Android SDK:** скачать `commandlinetools-win-*_latest.zip`, распаковать в `.tools/android-sdk/cmdline-tools/latest`, затем:
   ```powershell
   sdkmanager --sdk_root=.tools/android-sdk --licenses
   sdkmanager --sdk_root=.tools/android-sdk "platform-tools" "platforms;android-36" "build-tools;36.0.0" "platforms;android-35" "build-tools;35.0.0"
   ```
5. **Debug-keystore:**
   ```powershell
   keytool -keyalg RSA -genkeypair -alias androiddebugkey -keypass android -keystore .tools/keystores/debug.keystore -storepass android -dname "CN=Android Debug,O=Android,C=US" -validity 9999 -deststoretype pkcs12
   ```
6. **Настройки редактора Godot** (`%APPDATA%\Godot\editor_settings-4.7.tres`): можно прописать скриптом `python tools/setup_android_env.py` или вручную в «Editor Settings → Export → Android»: `android_sdk_path`, `java_sdk_path`, `debug_keystore`, `debug_keystore_user=androiddebugkey`, `debug_keystore_pass=android`. Эти же пути в командной строке берутся из переменных `ANDROID_HOME` и `JAVA_HOME`.

### Проверка готового APK

```powershell
$aapt = ".tools/android-sdk/build-tools/36.0.0/aapt2.exe"
& $aapt dump badging build/hachapuri-tsitsila.apk | Select-String "package:|application-label:|minSdk|targetSdk|native-code"
& .tools/android-sdk/build-tools/36.0.0/apksigner.bat verify --verbose build/hachapuri-tsitsila.apk
```

Ожидается: `package: com.tsitsila.hachapuri`, `application-label: Хачапури Цицила`, `minSdkVersion 24`, `targetSdkVersion 36`, `native-code: arm64-v8a armeabi-v7a`, подпись `Verifies`, `screenOrientation=0` (альбомная). В APK не попадают `art-source/`, `tests/`, `tools/`, `docs/`.

## GitHub: репозиторий и релизы

- Репозиторий: <https://github.com/pilum08/hachapuri-tsitsila> (публичный, ветка `main`).
- Страница игры: <https://pilum08.github.io/hachapuri-tsitsila/> — GitHub Pages из папки [`docs/`](docs).
- Релиз **v1.0.0** — первая версия с прежней графикой.
- Релиз **v1.1.0** — первая полностью перерисованная версия графики, обновлённые скриншоты и README. APK: [hachapuri-tsitsila.apk](https://github.com/pilum08/hachapuri-tsitsila/releases/download/v1.1.0/hachapuri-tsitsila.apk) (72,6 МБ).
- Релиз **v1.2.0** — единый стиль по референсу: карикатурные гости, тбилисское окно, облупившаяся штукатурка и растущая виноградная лоза, 30 уровней зала, рисованные мини-игры и иконки всех ингредиентов, бумажная текстура интерфейса. APK: [hachapuri-tsitsila.apk](https://github.com/pilum08/hachapuri-tsitsila/releases/download/v1.2.0/hachapuri-tsitsila.apk) (73,3 МБ).

APK в git не хранится (см. `.gitignore`). Сборка и публикация новой версии:

```powershell
powershell -ExecutionPolicy Bypass -File tools\build_apk.ps1
git tag -a v1.2.0 -m "Хачапури Цицила v1.2.0"
git push origin main --tags
gh release create v1.2.0 build\hachapuri-tsitsila.apk --title "Хачапури Цицила v1.2.0" --notes "Единый стиль по референсу: гости, зал, окно с Тбилиси, лоза, мини-игры, иконки и бумажный интерфейс."
```

Если `gh` не авторизован, используется сохранённый Windows Git Credential Manager: `git push` работает, а для `gh` токен можно взять из `git credential fill` и передать только через переменную окружения. Токены и keystore в репозиторий не попадают.

## Страница игры (GitHub Pages)

[Открыть страницу](https://pilum08.github.io/hachapuri-tsitsila/) — один адаптивный экран о игре: преимущества для телефона, скриншоты, меню, гости, установка APK, вопросы и QR-код. Страница собрана без внешних зависимостей и работает при отключённом JavaScript (скачивание, галерея и FAQ остаются доступны).

- Исходники: [`docs/index.html`](docs/index.html), [`docs/assets/css/style.css`](docs/assets/css/style.css), [`docs/assets/js/main.js`](docs/assets/js/main.js).
- Ассеты: оптимизированные WebP-скриншоты и графика, шрифты Neucha/Russo One (OFL), иконки, OG-обложка и QR; пересборка — `python tools/build_site_assets.py` (нужны Pillow и `qrcode[pil]`).
- Публикация: Settings → Pages → Source `Deploy from a branch`, ветка `main`, папка `/docs`; обновление — обычным коммитом и push.
- Мобильные проверки: 360×740, 390×844, 430×932, 768×1024; десктоп — 1440×900 и 1920×1080; горизонтального переполнения нет.

## Лицензии и авторство

Список сторонних компонентов и лицензий — в [CREDITS.md](CREDITS.md).  
Исходники графики и звука — в [art-source](art-source).
