from PIL import Image, ImageOps
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'portfolio')

# Чистые примеры: только фрагмент исходного макета, без плашек и подписей.
items = [
    ('01-website-audit', 'case-audit.png', 'example-audit.png', (300, 200, 1140, 720)),
    ('02-email-deliverability', 'case-mail.png', 'example-mail.png', (300, 200, 1140, 720)),
    ('03-accessibility-audit', 'case-access.png', 'example-access.png', (60, 200, 1140, 720)),
    ('04-python-data', 'case-python.png', 'example-python.png', (60, 200, 1140, 720)),
    ('05-ai-visibility', 'case-ai.png', 'example-ai.png', (300, 200, 1140, 720)),
    ('06-security-headers', 'case-security.png', 'example-security.png', (300, 200, 1140, 720)),
    ('07-accessibility-statement', 'case-statement.png', 'example-statement.png', (60, 220, 760, 720)),
    ('08-hreflang', 'case-hreflang.png', 'example-hreflang.png', (60, 200, 1140, 560)),
    ('09-iot-robotics', 'case-iot.png', 'example-iot.png', (60, 200, 1140, 700)),
    ('10-android-app', 'case-android.png', 'example-android.png', (60, 230, 700, 720)),
    ('11-linux-automation', 'case-linux.png', 'example-linux.png', (60, 220, 780, 720)),
]

for slug, src, out, box in items:
    p = os.path.join(OUT, slug, 'images', src)
    if not os.path.exists(p):
        print('skip', p)
        continue
    im = Image.open(p).convert('RGB')
    crop = im.crop(box)
    im = ImageOps.fit(crop, (1200, 800), method=Image.LANCZOS)
    im.save(os.path.join(OUT, slug, 'images', out), quality=95)
    print('wrote', out)

# Лендинг: чистый фрагмент без плашек.
landing = os.path.join(OUT, '00-existing-landing', 'images')
src = os.path.join(landing, 'landing_ru.png')
if os.path.exists(src):
    im = Image.open(src).convert('RGB')
    crop = im.crop((600, 120, 1140, 690))
    im = ImageOps.fit(crop, (1200, 800), method=Image.LANCZOS)
    im.save(os.path.join(landing, 'example-landing.png'), quality=95)
    print('wrote example-landing.png')
