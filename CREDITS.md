# CREDITS — «Хачапури Цицила»

## Шрифты (сторонние, включены в проект)

| Шрифт | Автор | Лицензия | Источник | Файлы |
|---|---|---|---|---|
| **Neucha** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/neucha](https://github.com/google/fonts/tree/main/ofl/neucha) | `fonts/Neucha-Regular.ttf`, `fonts/Neucha-OFL.txt` |
| **Russo One** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/russoone](https://github.com/google/fonts/tree/main/ofl/russoone) | `fonts/RussoOne-Regular.ttf`, `fonts/RussoOne-OFL.txt` |

Шрифты используются для всего интерфейса, вывесок, логотипа и иконки. Кириллица поддерживается обоими шрифтами.

## Графика (создана специально для проекта)

Вся графика в `art/` создана для «Хачапури Цицила». Исходные силуэты, композиции и персонажи — собственная графика первой версии игры (сохранена в истории Git до v1.1.0). В версии **v1.1.0** все 79 игровых PNG перерисованы в тёплом живописном стиле; согласованный образец стиля — [art-source/photoshop/out/example_one.png](art-source/photoshop/out/example_one.png).

Итоговые иллюстрации получены локальным пайплайном **Stable Diffusion 1.5 (img2img)** без внешних API, платных сервисов и чужих ключей, затем доработаны в **Python/Pillow**:

- базовая модель **DreamShaper 8** (Lykon) — <https://huggingface.co/Lykon/dreamshaper-8>, лицензия **CreativeML OpenRAIL-M** (наследует ограничения runwayml/stable-diffusion-v1-5);
- ускоряющий адаптер **LCM-LoRA SDv1.5** (latent-consistency) — <https://huggingface.co/latent-consistency/lcm-lora-sdv1-5>, лицензия **OpenRAIL++**;
- **diffusers 0.32.2**, **transformers 4.46.3**, **accelerate 1.2.1**, **peft 0.13.2**, **PyTorch 2.5.1+cu124**, **Compel 2.0.2** (MIT, Damian Stewart), **Pillow**, **numpy**.

Веса моделей локальные и в репозиторий не входят. Скрипты генерации, промпты, seed'ы и манифест всех 74 сгенерированных изображений — в [art-source/ai-pipeline](art-source/ai-pipeline); заголовок, заставка и производные иконки собираются там же скриптами на Python. Стилевой референс для согласования предоставлен заказчиком; его файл в репозиторий не включён.

Ранние исходники и образцы стиля выполнены в **Adobe Photoshop 2021** (JSX-скрипты, слои, маски, PSD): [art-source/photoshop](art-source/photoshop) — `ps_lib.jsx`, `ps_style.jsx`, `ps_gia.jsx`, `ps_tamara.jsx`, `ps_food.jsx`, `ps_interior.jsx`, `ps_card.jsx` и многослойные `.psd` в `out/`. В игровой поставке v1.1.0 используется графика из `art-source/ai-pipeline`.

## Страница игры

Одностраничный сайт в [`docs/`](docs) — оригинальная вёрстка для проекта. Используются шрифты Neucha и Russo One (SIL OFL 1.1, см. выше), оптимизированные копии игровых иллюстраций и скриншотов, а также QR-код, сгенерированный пакетом qrcode (Python). Сторонних изображений, иконок и JS-библиотек на странице нет; сборка веб-ассетов — [tools/build_site_assets.py](tools/build_site_assets.py).

## Звук и музыка (собственные, без сторонних сэмплов)

Все 28 WAV-файлов в `audio/` синтезированы скриптом [art-source/audio-generator/gen_audio.py](art-source/audio-generator/gen_audio.py) (Python + numpy): щелчки, «поп», раскатка, «плюх», защип, колокольчик, звёзды, монеты, успех, неудача, левелап, «вжух», рубка, мяу, мурчание, налив, шипение, шумовка, треск яйца, перечница, искры, всплеск, замес, помешивание, циклы кипения/налива/растирания и фоновая мелодия `music_hall.wav`.

## Движок и инструменты (не входят в поставку как ассеты)

- **Godot Engine 4.7.2** — MIT License, © Godot Engine contributors.
- **Adobe Photoshop 2021** — ранние исходники и образцы стиля (не входит в APK).
- **Stable Diffusion 1.5 (DreamShaper 8 + LCM-LoRA), diffusers, transformers, PyTorch, Compel, Pillow, numpy** — локальная генерация и постобработка итоговой графики (не входят в APK).
- **Python 3.10**, **numpy** — синтез звука (не поставляются в APK).
- **Eclipse Temurin JDK 17**, **Android SDK Command-line Tools, Build-Tools 36.0.0, Platform-Tools, Android 35/36** — инструменты сборки APK.
- **GitHub CLI (gh)** — вспомогательный инструмент публикации.

## Игровые данные и тексты

Названия блюд, описания, факты, реплики гостей и тексты интерфейса написаны для этого проекта.  
Игра разработана с помощью AI-ассистента DeepSeek Harness под руководством автора проекта.