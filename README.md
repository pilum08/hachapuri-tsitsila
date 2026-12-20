# Хачапури Цицила

Уютный 2D-симулятор грузинского ресторана на **Godot 4.7.2** (GDScript, рендерер **GL Compatibility**).  
Игрок называет свой ресторан, принимает заказы, готовит грузинские блюда по этапам пальцем, наливает напитки, получает звёзды и деньги, а потом шаг за шагом превращает облезлую забегаловку в роскошный зал.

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
- **Автотесты:** 221 проверка логики, мини-игр, сохранения и экранов.

### Текущий статус графики

Сейчас в игре ещё используется первая версия графики. Идёт согласование нового **уникального стиля «Тифлисские открытки»**: тонкая сепийная линия, гладкие цветовые переходы без видимых мазков, тёплая книжная палитра, сдержанные (не карикатурные) пропорции персонажей, фактурная еда.

Новая графика рисуется **только в Adobe Photoshop**: слои, выделения, обтравочные маски, градиенты и родные фильтры Photoshop. Скрипты-исходники и примеры для согласования лежат в [art-source/photoshop](art-source/photoshop).

- Общий лист стиля: [example_day.png](art-source/photoshop/out/example_day.png), многослойный исходник [example_day.psd](art-source/photoshop/out/example_day.psd).
- Крупные фрагменты: [персонажи](art-source/photoshop/out/example_day_characters.png), [зал и еда](art-source/photoshop/out/example_day_hall_food.png), [лица](art-source/photoshop/out/example_day_faces.png).
- План полной перерисовки всех 79 игровых PNG: [ASSET_PLAN.md](art-source/photoshop/ASSET_PLAN.md).

После утверждения стиля вся графика игры будет перерисована в Photoshop, подключена в проект, проверена скриншотами и APK пересобран.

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
tools/                   build_apk.ps1, publish_github.ps1, setup_android_env.py
art-source/              исходники графики в Adobe Photoshop (JSX-скрипты, PSD, PNG-примеры), скриншоты, генератор звука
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
# Автотесты (221 проверка: данные, оценки, сохранение, все мини-игры, экраны, полный цикл кухни)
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
| GitHub CLI | не было, авторизации нет | Скачан портативный `gh` в `.tools/gh/`; **в GitHub не выполнен вход** — публикацию нужно завершить после `gh auth login` |
| Git | установлен | Локальный репозиторий создан, коммиты сделаны |
| Adobe Photoshop 2021 | установлен | Вся новая графика рисуется только в Photoshop; исходники — многослойные `.psd` и JSX-скрипты в `art-source/photoshop` |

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

Ожидается: `package: com.tsitsila.hachapuri`, `application-label: Хачапури Цицила`, `minSdkVersion 24`, `targetSdkVersion 36`, `native-code: arm64-v8a armeabi-v7a`, подпись `Verifies`, `screenOrientation=0` (альбомная). В APK не попадают `art-source/`, `tests/`, `tools/`.

## GitHub: репозиторий и релиз

Локальный git-репозиторий `hachapuri-tsitsila` (ветка `main`) уже создан, коммиты сделаны. **С этого компьютера push не выполнялся:** GitHub CLI установлен, но вход в GitHub не выполнен, а придумывать обходные пути и запрашивать пароль в чате нельзя.

Чтобы опубликовать (приватный репозиторий, затем релиз с APK):

```powershell
# 1. Один раз авторизуйтесь сами в своём терминале
.tools\gh\bin\gh.exe auth login

# 2. Создайте приватный репозиторий hachapuri-tsitsila, отправьте main и опубликуйте релиз v1.0.0 с APK
powershell -ExecutionPolicy Bypass -File tools\publish_github.ps1
```

Если `gh` не используется: создайте пустой приватный репозиторий `hachapuri-tsitsila` на github.com, затем:

```powershell
git remote add origin https://github.com/<ваш-логин>/hachapuri-tsitsila.git
git push -u origin main
# APK прикрепите к релизу v1.0.0 вручную (файл build/hachapuri-tsitsila.apk в git не хранится)
```

Сделать репозиторий публичным можно в Settings → General → Danger Zone → Change visibility.

## Лицензии и авторство

Список сторонних компонентов и лицензий — в [CREDITS.md](CREDITS.md).  
Исходники графики и звука — в [art-source](art-source).
