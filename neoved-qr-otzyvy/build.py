# QR-коды для сбора отзывов neoved в Google Картах и Яндекс Картах.
# Собирает SVG и PNG в эту папку, проверяет распознавание каждого PNG и кладёт всё в ZIP.
# Запуск: python neoved-qr-otzyvy/build.py  (нужны segno, zxing-cpp, Pillow)
import pathlib
import zipfile

import segno
import zxingcpp
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent

# Официальная ссылка на отзыв из профиля компании в Google (Get more reviews).
# В ней зашит CID 0x725a75c7a26795a5 — карточка neoved, та же, что у «Открыть профиль»
# (maps.app.goo.gl/PW7zwV4Cb1JzsKgD9) на /o-nas/keysy-i-otzyvy. Открывает карточку с окном отзыва.
# Прежний вариант без кабинета: search.google.com/local/writereview?placeid=ChIJAV0CqmNLtUYRpZVnosd1WnI
GOOGLE = 'https://g.page/r/CaWVZ6LHdVpyEAE/review'
# Официальная короткая ссылка из QR Яндекс Бизнеса («О компании» → «Промоматериалы»).
# 302 → yandex.ru/maps/org/175160083981/reviews?utm_source=qr&utm_medium=qr_image&utm_campaign=v1:
# карточка «Нэовэд» на вкладке «Отзывы» с кнопкой «Написать отзыв».
# Прежний вариант без кабинета (сразу окно отзыва, параметр не описан в справке): https://yandex.ru/maps/org/175160083981/reviews/?add-review=true
YANDEX = 'https://ya.cc/t/837q4pZNBpDiNM'

DARK = '#110000'   # цвет текста сайта neoved
CODES = [
    # (имя файла, ссылка, уровень коррекции)
    ('qr-otzyv-google', GOOGLE, 'm'),
    ('qr-otzyv-yandex', YANDEX, 'm'),
    # с запасом коррекции 30 %: можно закрыть центр значком до ~15 % площади
    ('qr-otzyv-google-pod-znachok', GOOGLE, 'h'),
    ('qr-otzyv-yandex-pod-znachok', YANDEX, 'h'),
]
BORDER = 4          # белое поле по стандарту QR, 4 модуля
PNG_TARGET = 1200   # примерный размер PNG в пикселях


def svg_of(qr, border=BORDER, px=480):
    # Один залитый контур из прямоугольников по строкам, viewBox в модулях:
    # в Figma/Illustrator перекрашивается одной заливкой и масштабируется без потерь.
    rows = [list(r) for r in qr.matrix]
    n = len(rows)
    side = n + 2 * border
    parts = []
    for y, row in enumerate(rows):
        x = 0
        while x < n:
            if row[x]:
                start = x
                while x < n and row[x]:
                    x += 1
                parts.append(f'M{start + border} {y + border}h{x - start}v1h-{x - start}z')
            else:
                x += 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" '
            f'viewBox="0 0 {side} {side}" shape-rendering="crispEdges">'
            f'<path fill="{DARK}" d="{"".join(parts)}"/></svg>\n')


def build():
    files = []
    for name, url, ecc in CODES:
        qr = segno.make(url, error=ecc, micro=False, boost_error=False)
        side = qr.symbol_size(scale=1, border=BORDER)[0]
        scale = max(1, round(PNG_TARGET / side))
        svg = HERE / f'{name}.svg'
        png = HERE / f'{name}.png'
        # SVG: прозрачный фон, модули цвета текста сайта
        svg.write_text(svg_of(qr), encoding='utf-8', newline='\n')
        # PNG: белый фон, чтобы код читался на любом фоне
        qr.save(png, kind='png', scale=scale, border=BORDER, dark=DARK, light='#ffffff')
        got = [r.text for r in zxingcpp.read_barcodes(Image.open(png))]
        ok = got == [url]
        print(f'{name}: версия {qr.version}, коррекция {qr.error}, '
              f'{side - 2 * BORDER}x{side - 2 * BORDER} модулей, PNG {side * scale}px, '
              f'распознано: {"OK" if ok else got}')
        if not ok:
            raise SystemExit(f'{png.name} не распознаётся как {url}')
        files += [svg, png]

    zpath = HERE / 'neoved-qr-otzyvy.zip'
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
        z.writestr('ssylki.txt',
                   'Google Карты, отзыв о neoved (официальная ссылка из профиля компании):\n' + GOOGLE + '\n\n'
                   'Яндекс Карты, отзывы «Нэовэд» (официальная ссылка из Яндекс Бизнеса):\n' + YANDEX + '\n')
    print('ZIP:', zpath.name, zpath.stat().st_size, 'байт')


if __name__ == '__main__':
    build()
