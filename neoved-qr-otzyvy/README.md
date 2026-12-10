# QR-коды для отзывов neoved

Страница для дизайнера: `neoved-qr-otzyvy.html` (taksa1973.github.io/results/neoved-qr-otzyvy.html).

- `qr-otzyv-google.*` — форма отзыва карточки neoved в Google Картах:
  `https://search.google.com/local/writereview?placeid=ChIJAV0CqmNLtUYRpZVnosd1WnI`
  (Place ID собран из feature id `0x46b54b63aa025d01:0x725a75c7a26795a5`, той же карточки, что `maps.app.goo.gl/PW7zwV4Cb1JzsKgD9` на /o-nas/keysy-i-otzyvy).
- `qr-otzyv-yandex.*` — форма отзыва «Нэовэд» в Яндекс Картах:
  `https://yandex.ru/maps/org/175160083981/reviews/?add-review=true` (без `add-review=true` окно отзыва не открывается).
- `*-pod-znachok.*` — те же ссылки с коррекцией H, если в центр ставят значок.
- Коррекция основных кодов M, белое поле 4 модуля, цвет `#110000`; SVG — один залитый контур с viewBox, PNG ≈1200 px на белом.

Пересборка: `python neoved-qr-otzyvy/build.py` (segno, zxing-cpp, Pillow) — каждый PNG распознаётся и сверяется со ссылкой, иначе скрипт падает.
