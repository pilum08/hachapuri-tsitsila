# CREDITS — «Хачапури Цицила»

## Шрифты (сторонние, включены в проект)

| Шрифт | Автор | Лицензия | Источник | Файлы |
|---|---|---|---|---|
| **Neucha** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/neucha](https://github.com/google/fonts/tree/main/ofl/neucha) | `fonts/Neucha-Regular.ttf`, `fonts/Neucha-OFL.txt` |
| **Russo One** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/russoone](https://github.com/google/fonts/tree/main/ofl/russoone) | `fonts/RussoOne-Regular.ttf`, `fonts/RussoOne-OFL.txt` |

Шрифты используются для всего интерфейса, вывесок, логотипа и иконки. Кириллица поддерживается обоими шрифтами.

## Графика (создана специально для проекта)

Вся графика в `art/` создана для «Хачапури Цицила». В версии **v1.2.0** она приведена к единому стилю по референсу заказчика: `art-source/STYLE.md`, файл референса — `art-source/reference/style.png` (предоставлен заказчиком, используется как ориентир).

Как устроена графика v1.2.0:

- **Процедурные иллюстрации и текстуры** — 18 спрайтов гостей (6 персонажей × 3 настроения), 4 позы кошечки Цицилы, 21 основная и 7 дополнительных иконок ингредиентов, окно с Тбилиси и крепостью, обои с облупившейся штукатуркой, 5 стадий виноградной лозы, рисованные печь, чугунная кастрюля, глиняный котёл, пламя, тесто, скалка, хинкали, а также бумажное зерно интерфейса. Исходники — Python-скрипты в [art-source/restyle](art-source/restyle) (Pillow, numpy, OpenCV): любой ассет можно перегенерировать или изменить в коде.
- **Одобренные иллюстрации пробного пакета** — фасад для фона меню (`art-source/preview/menu_facade.png`), угол зала для фона кухни и заставки (`hall_corner.png`), тарелка хинкали (`khinkali_plate.png`) — получены локальной генерацией **Stable Diffusion 1.5** (DreamShaper 8 + LCM-LoRA + IP-Adapter Plus по фрагменту референса) и доработаны цветокоррекцией, зерном и виньеткой. Описание и честные оговорки — в [art-source/preview/README.md](art-source/preview/README.md).
- **Часть слоёв декора прошлой версии** сохранена и приведена к палитре v1.2.0 скриптом [hall_finish.py](art-source/restyle/hall_finish.py).
- **Слоистых `.psd`/`.pdn` для процедурных ассетов v1.2.0 нет:** их исходники — генераторы и промежуточные PNG-листы в `art-source/restyle` и `art-source/preview`. Многослойные `.psd` и JSX-скрипты прошлой версии остаются в [art-source/photoshop](art-source/photoshop).

История: в версии **v1.1.0** все 79 игровых PNG были перерисованы локальным пайплайном Stable Diffusion 1.5 (img2img, DreamShaper 8 + LCM-LoRA) и доработаны в Python/Pillow; скрипты, промпты, seed'ы и манифест — в [art-source/ai-pipeline](art-source/ai-pipeline). В v1.2.0 эти ассеты заменены или приведены к новому стилю перечисленными выше средствами.

Использованные инструменты:
- **Stable Diffusion 1.5 (DreamShaper 8, LCM-LoRA, IP-Adapter Plus)** — локальная генерация одобренных фонов и концептов без внешних API и чужих ключей; веса моделей в репозиторий не входят. Лицензии моделей: DreamShaper 8 — CreativeML OpenRAIL-M (наследует runwayml/stable-diffusion-v1-5); LCM-LoRA — OpenRAIL++; IP-Adapter — Apache 2.0.
- **Python 3.10, Pillow, numpy, OpenCV** — процедурная отрисовка, сборка слоёв, зерно, склейка и цветокоррекция.
- **diffusers 0.32.2, transformers 4.46.3, accelerate 1.2.1, peft 0.13.2, PyTorch 2.5.1+cu124, Compel 2.0.2** — локальный пайплайн генерации (в APK не входят).
- **Adobe Photoshop 2021** — ранние исходники и образцы стиля прошлой версии (в APK не входят).

## Страница игры

Одностраничный сайт в [`docs/`](docs) — оригинальная вёрстка для проекта. Используются шрифты Neucha и Russo One (SIL OFL 1.1, см. выше), оптимизированные копии игровых иллюстраций и скриншотов, а также QR-код, сгенерированный пакетом qrcode (Python). Сторонних изображений, иконок и JS-библиотек на странице нет; сборка веб-ассетов — [tools/build_site_assets.py](tools/build_site_assets.py).

## Звук и музыка (собственные, без сторонних сэмплов)

Все 28 WAV-файлов в `audio/` синтезированы скриптом [art-source/audio-generator/gen_audio.py](art-source/audio-generator/gen_audio.py) (Python + numpy): щелчки, «поп», раскатка, «плюх», защип, колокольчик, звёзды, монеты, успех, неудача, левелап, «вжух», рубка, мяу, мурчание, налив, шипение, шумовка, треск яйца, перечница, искры, всплеск, замес, помешивание, циклы кипения/налива/растирания и фоновая мелодия `music_hall.wav`.

## Движок и инструменты (не входят в поставку как ассеты)

- **Godot Engine 4.7.2** — MIT License, © Godot Engine contributors.
- **Adobe Photoshop 2021** — ранние исходники и образцы стиля прошлой версии (не входит в APK).
- **Stable Diffusion 1.5 (DreamShaper 8 + LCM-LoRA + IP-Adapter Plus), diffusers, transformers, PyTorch, Compel, Pillow, numpy, OpenCV** — локальная генерация одобренных фонов и процедурная отрисовка/постобработка итоговой графики (не входят в APK).
- **Python 3.10**, **numpy** — синтез звука и процедурная графика (не поставляются в APK).
- **Eclipse Temurin JDK 17**, **Android SDK Command-line Tools, Build-Tools 36.0.0, Platform-Tools, Android 35/36** — инструменты сборки APK.
- **GitHub CLI (gh)** — вспомогательный инструмент публикации.

## Игровые данные и тексты

Названия блюд, описания, факты, реплики гостей и тексты интерфейса написаны для этого проекта.  
Игра разработана с помощью AI-ассистента DeepSeek Harness под руководством автора проекта.