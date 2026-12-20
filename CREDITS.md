# CREDITS — «Хачапури Цицила»

## Шрифты (сторонние, включены в проект)

| Шрифт | Автор | Лицензия | Источник | Файлы |
|---|---|---|---|---|
| **Neucha** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/neucha](https://github.com/google/fonts/tree/main/ofl/neucha) | `fonts/Neucha-Regular.ttf`, `fonts/Neucha-OFL.txt` |
| **Russo One** | Jovanny Lemonad | SIL Open Font License 1.1 | [google/fonts → ofl/russoone](https://github.com/google/fonts/tree/main/ofl/russoone) | `fonts/RussoOne-Regular.ttf`, `fonts/RussoOne-OFL.txt` |

Шрифты используются для всего интерфейса, вывесок, логотипа и иконки. Кириллица поддерживается обоими шрифтами.

## Графика (собственная, без сторонних изображений)

Вся графика в папках `art/` и `art-source/` нарисована специально для этого проекта процедурными растровыми генераторами:

- [art-source/generator/sketchkit.py](art-source/generator/sketchkit.py) — библиотека рисования (суперсэмплинг, штриховка, акварельные пятна, зерно бумаги);
- [art-source/generator/gen_characters.py](art-source/generator/gen_characters.py) — 6 гостей × 3 настроения и 4 позы кошечки Цицилы;
- [art-source/generator/gen_food.py](art-source/generator/gen_food.py) — иконки 6 блюд и 3 напитков;
- [art-source/generator/gen_hall.py](art-source/generator/gen_hall.py) — 30 слоёв декора (6 категорий × 5 уровней), окно с горами и дверь;
- [art-source/generator/gen_ui.py](art-source/generator/gen_ui.py) — логотип, иконка приложения, фон меню, фон кухни, мелкие иконки;
- [art-source/style_lab/brushkit.py](art-source/style_lab/brushkit.py), [gen_characters_lab.py](art-source/style_lab/gen_characters_lab.py), [gen_food_lab.py](art-source/style_lab/gen_food_lab.py), [make_style_cards.py](art-source/style_lab/make_style_cards.py) — экспериментальные примеры нового растрового кистевого стиля (варианты А/Б/В) для согласования.

Сторонние картинки, фотографии, спрайты или звуки не загружались и не использовались.  
В качестве исходников в `art-source/` хранятся скрипты-генераторы, превью, скриншоты и примеры стиля; файлы Paint.NET (`.pdn`) и Photoshop (`.psd`) не велись, так как графика создавалась программно.

## Звук и музыка (собственные, без сторонних сэмплов)

Все 28 WAV-файлов в `audio/` синтезированы скриптом [art-source/generator/gen_audio.py](art-source/generator/gen_audio.py) (Python + numpy): щелчки, «поп», раскатка, «плюх», защип, колокольчик, звёзды, монеты, успех, неудача, левелап, «вжух», рубка, мяу, мурчание, налив, шипение, шумовка, треск яйца, перечница, искры, всплеск, замес, помешивание, циклы кипения/налива/растирания и фоновая мелодия `music_hall.wav`.

## Движок и инструменты (не входят в поставку как ассеты)

- **Godot Engine 4.7.2** — MIT License, © Godot Engine contributors.
- **Python 3.10**, **Pillow**, **numpy** — инструменты генерации графики и звука (не поставляются в APK).
- **Eclipse Temurin JDK 17**, **Android SDK Command-line Tools, Build-Tools 36.0.0, Platform-Tools, Android 35/36** — инструменты сборки APK.
- **GitHub CLI (gh)** — вспомогательный инструмент публикации.

## Игровые данные и тексты

Названия блюд, описания, факты, реплики гостей и тексты интерфейса написаны для этого проекта.  
Игра разработана с помощью AI-ассистента DeepSeek Harness под руководством автора проекта.
