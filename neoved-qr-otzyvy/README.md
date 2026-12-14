# QR-коды для отзывов neoved

Страница для дизайнера: `neoved-qr-otzyvy.html` (taksa1973.github.io/results/neoved-qr-otzyvy.html).

- `qr-otzyv-google.*` — официальная ссылка на отзыв из профиля компании в Google:
  `https://g.page/r/CaWVZ6LHdVpyEAE/review` (в ней CID `0x725a75c7a26795a5` — та же карточка, что `maps.app.goo.gl/PW7zwV4Cb1JzsKgD9` на /o-nas/keysy-i-otzyvy; открывает карточку с окном отзыва).
  Прежний вариант без кабинета: `https://search.google.com/local/writereview?placeid=ChIJAV0CqmNLtUYRpZVnosd1WnI`.
- `qr-otzyv-yandex.*` — официальная короткая ссылка из QR Яндекс Бизнеса («Промоматериалы»):
  `https://ya.cc/t/837q4pZNBpDiNM` → `yandex.ru/maps/org/175160083981/reviews?utm_source=qr&utm_medium=qr_image&utm_campaign=v1` (карточка «Нэовэд», вкладка «Отзывы», кнопка «Написать отзыв»).
  Прежний вариант без кабинета: `https://yandex.ru/maps/org/175160083981/reviews/?add-review=true` — сразу окно отзыва, но параметр нигде не описан.
- `*-pod-znachok.*` — те же ссылки с коррекцией H, если в центр ставят значок.
- Коррекция основных кодов M, белое поле 4 модуля, цвет `#110000`; SVG — один залитый контур с viewBox, PNG ≈1200 px на белом.

Пересборка: `python neoved-qr-otzyvy/build.py` (segno, zxing-cpp, Pillow) — каждый PNG распознаётся и сверяется со ссылкой, иначе скрипт падает.
