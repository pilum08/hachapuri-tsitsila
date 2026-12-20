# CREDITS — «Хачапури Цицила»

## Шрифты (сторонние, включены в проект)

| Шрифт | Автор | Лицензия | Источник | Файлы |
|---|---|---|---|---|
| **Neucha** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/neucha](https://github.com/google/fonts/tree/main/ofl/neucha) | `fonts/Neucha-Regular.ttf`, `fonts/Neucha-OFL.txt` |
| **Russo One** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/russoone](https://github.com/google/fonts/tree/main/ofl/russoone) | `fonts/RussoOne-Regular.ttf`, `fonts/RussoOne-OFL.txt` |

Шрифты используются для всего интерфейса, вывесок, логотипа и иконки. Кириллица поддерживается обоими шрифтами.

## Графика (собственная, без сторонних изображений)

Вся графика в папках `art/` и `art-source/` нарисована специально для этого проекта **в Adobe Photoshop 2021**. Сторонние картинки, фотографии, спрайты и готовые кисти не использовались.

Новый стиль «Тифлисские открытки» создаётся только средствами Photoshop: слои, выделения, заливки, обтравочные маски, мягкие растушёвки, родные фильтры (Add Noise, Clouds) и экспорт PNG. Автоматизация рисования ведётся JSX-скриптами, которые выполняются внутри Photoshop:

- [art-source/photoshop/ps_lib.jsx](art-source/photoshop/ps_lib.jsx) — библиотека слоёв, заливок, тонких линий и текста;
- [art-source/photoshop/ps_style.jsx](art-source/photoshop/ps_style.jsx) — палитра стиля;
- [art-source/photoshop/ps_gia.jsx](art-source/photoshop/ps_gia.jsx), [ps_tamara.jsx](art-source/photoshop/ps_tamara.jsx) — персонажи;
- [art-source/photoshop/ps_food.jsx](art-source/photoshop/ps_food.jsx) — хинкали и хачапури по-аджарски;
- [art-source/photoshop/ps_interior.jsx](art-source/photoshop/ps_interior.jsx) — уголок зала с кошечкой Цицилой;
- [art-source/photoshop/ps_card.jsx](art-source/photoshop/ps_card.jsx) — сборка согласовательных листов;
- [art-source/photoshop/out](art-source/photoshop/out) — многослойные `.psd`-исходники и экспортированные `.png`.

## Звук и музыка (собственные, без сторонних сэмплов)

Все 28 WAV-файлов в `audio/` синтезированы скриптом [art-source/audio-generator/gen_audio.py](art-source/audio-generator/gen_audio.py) (Python + numpy): щелчки, «поп», раскатка, «плюх», защип, колокольчик, звёзды, монеты, успех, неудача, левелап, «вжух», рубка, мяу, мурчание, налив, шипение, шумовка, треск яйца, перечница, искры, всплеск, замес, помешивание, циклы кипения/налива/растирания и фоновая мелодия `music_hall.wav`.

## Движок и инструменты (не входят в поставку как ассеты)

- **Godot Engine 4.7.2** — MIT License, © Godot Engine contributors.
- **Adobe Photoshop 2021** — среда рисования всей графики (не входит в APK).
- **Python 3.10**, **numpy** — синтез звука (не поставляются в APK).
- **Eclipse Temurin JDK 17**, **Android SDK Command-line Tools, Build-Tools 36.0.0, Platform-Tools, Android 35/36** — инструменты сборки APK.
- **GitHub CLI (gh)** — вспомогательный инструмент публикации.

## Игровые данные и тексты

Названия блюд, описания, факты, реплики гостей и тексты интерфейса написаны для этого проекта.  
Игра разработана с помощью AI-ассистента DeepSeek Harness под руководством автора проекта.
