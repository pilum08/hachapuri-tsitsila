# -*- coding: utf-8 -*-
"""Вспомогательный скрипт: готовит иконки Android и прописывает пути SDK/JDK в настройки Godot."""
import os, re, shutil
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
art = os.path.join(ROOT, 'art')

# --- Иконки для Android ---
im = Image.open(os.path.join(art, 'icon.png')).convert('RGBA')
im.resize((192, 192), Image.LANCZOS).save(os.path.join(art, 'icon_192.png'))
bg = im.crop((28, 28, 484, 484)).resize((432, 432), Image.LANCZOS)
bg.save(os.path.join(art, 'icon_adaptive_bg.png'))
mask = Image.new('L', im.size, 0)
ImageDraw.Draw(mask).ellipse((48, 42, 464, 458), fill=255)
plate = im.copy()
plate.putalpha(mask)
plate = plate.crop((48, 42, 464, 458)).resize((300, 300), Image.LANCZOS)
fg = Image.new('RGBA', (432, 432), (0, 0, 0, 0))
fg.alpha_composite(plate, (66, 62))
fg.save(os.path.join(art, 'icon_adaptive_fg.png'))
print('launcher icons ok')

# --- Настройки редактора Godot (не коммитятся в репозиторий) ---
settings = os.path.join(os.environ.get('APPDATA', ''), 'Godot', 'editor_settings-4.7.tres')
if os.path.exists(settings):
    if not os.path.exists(settings + '.bak_dsh'):
        shutil.copyfile(settings, settings + '.bak_dsh')
    c = open(settings, encoding='utf-8').read()
    java_path = ''
    jdk_root = os.path.join(ROOT, '.tools', 'jdk')
    if os.path.isdir(jdk_root):
        dirs = [d for d in os.listdir(jdk_root) if os.path.isdir(os.path.join(jdk_root, d))]
        if dirs:
            java_path = os.path.join(jdk_root, dirs[0]).replace('\\', '/')
    sdk_path = os.path.join(ROOT, '.tools', 'android-sdk').replace('\\', '/')
    ks_path = os.path.join(ROOT, '.tools', 'keystores', 'debug.keystore').replace('\\', '/')
    def set_key(text, key, val):
        pat = re.escape(key) + r' = "[^"]*"'
        if re.search(pat, text):
            return re.sub(pat, key + ' = "' + val + '"', text)
        return text.rstrip() + '\n' + key + ' = "' + val + '"\n'
    c = set_key(c, 'export/android/android_sdk_path', sdk_path)
    c = set_key(c, 'export/android/java_sdk_path', java_path)
    c = set_key(c, 'export/android/debug_keystore', ks_path)
    c = set_key(c, 'export/android/debug_keystore_user', 'androiddebugkey')
    c = set_key(c, 'export/android/debug_keystore_pass', 'android')
    open(settings, 'w', encoding='utf-8').write(c)
    print('editor settings updated')
    for line in c.splitlines():
        if line.startswith('export/android/'):
            print(' ', line)
else:
    print('editor settings not found:', settings)
