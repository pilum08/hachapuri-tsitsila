# AI-пайплайн графики v1.1.0

Скрипты, промпты, seed'ы и манифест, которыми перерисованы все 79 игровых PNG для версии 1.1.0. Генерация шла **локально** (Windows 11, NVIDIA GeForce GTX 1650 Ti 4 ГБ) через Diffusers; внешние API, платные сервисы и чужие ключи не использовались. Веса моделей в репозиторий не входят.

## Модели и библиотеки

- **DreamShaper 8** (Lykon) — <https://huggingface.co/Lykon/dreamshaper-8>, лицензия CreativeML OpenRAIL-M.
- **LCM-LoRA SDv1.5** — <https://huggingface.co/latent-consistency/lcm-lora-sdv1-5>, лицензия OpenRAIL++.
- Python 3.10, PyTorch 2.5.1+cu124, diffusers 0.32.2, transformers 4.46.3, accelerate 1.2.1, peft 0.13.2, Compel 2.0.2 (MIT), Pillow, numpy — см. `requirements.txt`. Compel использован для длинных промптов.
- Заголовок, заставка, иконка 192 и адаптивные иконки собираются скриптами на Python/Pillow из сгенерированных изображений и шрифтов проекта.

## Исходники

- `art-source/legacy/art_v1/` — 79 PNG первой версии графики: их силуэты и композиции служили init-картинками для img2img.
- `sources/hachapuri_yolk_cut.png` — вырезанный хачапури с одним желтком (из `art-source/photoshop`), использованный при сборке инициализации для `dishes/khachapuri_adjar`.
- `art-source/photoshop/out/example_one.png` — согласованный образец стиля (используется в заставке). Файл стилевого референса заказчика в репозиторий не включён.
- `manifest_all.json` — 74 генерируемых ассета: промпт, негативный промпт, seed, strength, размер генерации, маска, целевой размер. Ещё 5 PNG (title, splash, icon_192, adaptive fg/bg) — производные.

## Подготовка окружения

1. Создайте виртуальное окружение Python 3.10 и установите зависимости:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124
   .\.venv\Scripts\python.exe -m pip install -r art-source\ai-pipeline\requirements.txt
   ```
2. Скачайте в `.tools/models/dreamshaper-8` fp16-файлы DreamShaper 8 (variant fp16): `model_index.json`, `scheduler/scheduler_config.json`, `text_encoder/config.json`, `text_encoder/model.fp16.safetensors`, `tokenizer/*`, `unet/config.json`, `unet/diffusion_pytorch_model.fp16.safetensors`, `vae/config.json`, `vae/diffusion_pytorch_model.fp16.safetensors`, `feature_extractor/preprocessor_config.json`.
3. Скачайте `pytorch_lora_weights.safetensors` из LCM-LoRA в `.tools/models/lcm-lora-sdv1-5`.

## Воспроизведение

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py art-source\ai-pipeline\build_inputs.py                 # init-картинки и маски из legacy/art_v1
& $py art-source\ai-pipeline\generate_batch.py               # 74 изображения (при необходимости --ids, --force, --steps)
& $py art-source\ai-pipeline\build_guest_fixes.py            # 10 «настроений» гостей из базового портрета
& $py art-source\ai-pipeline\generate_batch.py --manifest .tools\prod\manifest_guest_fixes.json
& $py art-source\ai-pipeline\apply_fixes.py                  # заменить базовые PNG исправленными
& $py art-source\ai-pipeline\build_title.py
& $py art-source\ai-pipeline\build_splash.py
& $py art-source\ai-pipeline\finalize_art.py                 # тёплый грейд, кадрирование, сборка в .tools/prod/final/art
& $py art-source\ai-pipeline\derive_icons.py                 # icon_192 и адаптивные иконки
& $py art-source\ai-pipeline\validate_final.py
```

Готовые файлы лежат в `.tools/prod/final/art` (в репозиторий они уже скопированы в `art/`). Для хачапури по-аджарски init собирается из старого блюда и `sources/hachapuri_yolk_cut.png`; промпт и негативный промпт запрещают белок и масло, а в готовом PNG остаётся один желток.

## Технические особенности

- **LCM-LoRA** подключена и «вплавлена» в UNet (`fuse_lora`), расписание — `LCMScheduler`, 8 шагов, guidance 1.5 (у части ассетов strength ниже 0.5).
- На этой GTX 1650 Ti обычный classifier-free guidance одним батчем давал NaN в fp16, поэтому `generate_batch.py` делает **два отдельных прохода UNet** (условный и безусловный) на шаг; VAE декодирует во **float32**.
- Портретные ассеты генерируются в 384×480 и затем увеличиваются до 360×450: на 512×640 эта связка давала NaN.
- Для прозрачных ассетов маска берётся из альфа-канала legacy-версии; фоны и полосы зала кадрируются и масштабируются в `finalize_art.py`.
- `strength` и seed'ы зафиксированы в манифесте; при повторной генерации на другом драйвере/видеокарте возможны небольшие отличия.

## Порядок и происхождение

- Персонажи: 6 гостей × neutral/happy/angry; для единообразия одежды и причёски 10 настроений догенерированы из базового портрета при strength 0.42.
- Еда и напитки: 6 блюд + 3 напитка; хинкали — сливочно-белые, хачапури по-аджарски — сыр и один желток.
- Зал: 32 слоя (обои, пол, потолок, шторы, люстры, мебель × 5 уровней + окно и дверь).
- UI: `menu_bg`, `kitchen_bg`, `sign_plank`, 7 иконок, иконка приложения; `title`, `splash`, `icon_192`, адаптивные иконки — скриптами.
- Ранние PSD/JSX-исходники и образец стиля: `art-source/photoshop`.
