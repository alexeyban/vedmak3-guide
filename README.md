# Ведьмак 3: полное руководство и интерактивная карта

## Описание

Это сайт-руководство по игре «Ведьмак 3: Дикая Охота» с интерактивной картой. Он охватывает базовую игру и дополнения «Каменные сердца» и «Кровь и вино», работает на русском и английском языках, онлайн и без интернета.

- **Прохождение.** 504 страницы: сюжетные и дополнительные задания, ведьмачьи заказы, поиски сокровищ, снаряжение, достижения, «Новая игра +».
- **Интерактивная карта.** Задания, Места Силы, указатели и отметки из руководства на картах всех областей. Есть фильтры и поиск, от отметки можно перейти к прохождению.
- **Список заданий** по уровням и **коллекция карт для гвинта** с местами получения.
- **Отметки о прохождении.** Пройденные задания и собранные карты можно отмечать, счёт хранится в вашем браузере.

Вся информация взята из руководства, которое составил Sooll3, ссылки на него [в конце страницы](#оригинал-руководства--original-guide). Английская версия сделана машинным переводом с доработкой, официальные английские названия заданий и мест сверены с вики witcher.fandom.com. На картинках и самой карте надписи остались русскими.

| Главная | Интерактивная карта |
| --- | --- |
| ![Главная страница](docs/screenshots/ru-home.webp) | ![Интерактивная карта](docs/screenshots/ru-map.webp) |
| **Прохождение задания** | **Карты для гвинта** |
| ![Страница задания](docs/screenshots/ru-quest.webp) | ![Коллекция карт для гвинта](docs/screenshots/ru-gwent.webp) |

## Description

This is a guide website for The Witcher 3: Wild Hunt with an interactive map. It covers the base game and the Hearts of Stone and Blood and Wine expansions, and works in Russian and English, online and without an internet connection.

- **Walkthrough.** 504 pages: main and secondary quests, witcher contracts, treasure hunts, gear, achievements, New Game +.
- **Interactive map.** Quests, Places of Power, signposts and markers from the guide on maps of every region. It has filters and search, and a marker can take you to the walkthrough.
- **Quest list** by level and a **Gwent card collection** showing where to get each card.
- **Progress tracking.** You can tick off completed quests and collected cards; the count is stored in your browser.

All information comes from the guide compiled by Sooll3, linked [at the end of this page](#оригинал-руководства--original-guide). The English version is a machine-assisted translation, with the official English names of quests and places checked against the witcher.fandom.com wiki. Pictures and the map itself still carry Russian labels.

| Home page | Interactive map |
| --- | --- |
| ![Home page](docs/screenshots/en-home.webp) | ![Interactive map](docs/screenshots/en-map.webp) |
| **Quest walkthrough** | **Gwent cards** |
| ![Quest page](docs/screenshots/en-quest.webp) | ![Gwent card collection](docs/screenshots/en-gwent.webp) |

## Онлайн-версия / Online version

- Русский: https://alexeyban.github.io/vedmak3-guide/
- English: https://alexeyban.github.io/vedmak3-guide/en/index.html

## Офлайн-версия / Offline version

### Русский

1. Скачайте [ZIP-архив](https://github.com/alexeyban/vedmak3-guide/archive/refs/heads/main.zip) (больше 100 МБ). Его же можно получить на странице репозитория: зелёная кнопка **Code**, затем **Download ZIP**.
2. Распакуйте архив целиком. Прямо из архива сайт работать не будет.
3. Для использования интерактивной карты совместно с гайдом запустите файл `index.html` из папки `site`. Английская версия открывается файлом `site/en/index.html` или ссылкой **English** в шапке сайта.

Запуск происходит через ваш браузер и не расходует трафик интернета. Устанавливать ничего не нужно. Интернет понадобится только для ссылок на другие сайты.

Чтобы перенести сайт в другое место, копируйте папку `site` целиком.

### English

1. Download the [ZIP archive](https://github.com/alexeyban/vedmak3-guide/archive/refs/heads/main.zip) (over 100 MB). You can also get it from the repository page: the green **Code** button, then **Download ZIP**.
2. Extract the whole archive. The site will not work from inside the archive.
3. To use the interactive map together with the guide, open `index.html` in the `site/en` folder. The Russian version opens from `site/index.html` or through the **Русский** link in the site header.

The site runs in your browser and does not use any internet traffic. There is nothing to install. You only need a connection for links to other websites.

To move the site elsewhere, copy the whole `site` folder.

## Пересборка сайта из исходного документа / Rebuilding the site from the source document

### Русский

Этот раздел нужен только тем, кто хочет изменить сайт. Для чтения руководства пересборка не требуется.

1. Скачайте [full_vedmak3.docx](https://github.com/alexeyban/vedmak3-guide/releases/download/source-doc/full_vedmak3.docx) (329 МБ) и положите в корень проекта. В сам репозиторий он не помещается из-за ограничения GitHub.
2. Установите pandoc и Python 3 с библиотеками Pillow, beautifulsoup4, lxml, opencv-python и numpy.
3. Выполните в корне проекта по порядку:

```sh
python3 tools/1_prepare.py   # docx -> HTML, с обрезкой картинок и цветом текста
python3 tools/2_tiles.py     # сшивка карт областей и нарезка тайлов
python3 tools/3_site.py      # страницы, картинки, данные
python3 tools/5_english.py   # английская версия site/en из русской
python3 tools/4_check.py     # полнота текста, ссылки, картинки, обе версии
```

Дополнительные данные:

- `tools/mapdata.py`: координаты номеров, Мест Силы и указателей.
- `tools/placements.json`: привязка снимков к картам областей.
- `tools/en/`: перевод (`names.json` названия, `text.json` текст, `ui.json` и `js.json` интерфейс). Если русский текст изменился, `5_english.py` перечислит фрагменты без перевода.

### English

This section is only for those who want to change the site. You do not need to rebuild anything to read the guide.

1. Download [full_vedmak3.docx](https://github.com/alexeyban/vedmak3-guide/releases/download/source-doc/full_vedmak3.docx) (329 MB) and put it in the project root. It is too large for the repository itself because of GitHub's file size limit.
2. Install pandoc and Python 3 with the Pillow, beautifulsoup4, lxml, opencv-python and numpy libraries.
3. Run these in the project root, in this order:

```sh
python3 tools/1_prepare.py   # docx -> HTML, with picture cropping and text colours
python3 tools/2_tiles.py     # stitch the region maps and cut them into tiles
python3 tools/3_site.py      # pages, pictures, data
python3 tools/5_english.py   # English version, site/en, from the Russian one
python3 tools/4_check.py     # text completeness, links, pictures, both versions
```

Additional data:

- `tools/mapdata.py`: coordinates of the numbers, Places of Power and signposts.
- `tools/placements.json`: placement of the screenshots on the region maps.
- `tools/en/`: translation (`names.json` names, `text.json` text, `ui.json` and `js.json` interface). If the Russian text has changed, `5_english.py` lists the fragments that have no translation.

## Оригинал руководства / Original guide

- Ветка в Steam / Steam guide: https://steamcommunity.com/sharedfiles/filedetails/?id=2072242349
- Автор / Author: [Sooll3](https://steamcommunity.com/profiles/76561198105336725), knon_20@mail.ru
- Файл в Google Документах / Google Docs file: https://docs.google.com/document/d/102AveBOOlhD4TqdnqkaY9ZfcK3f2GBOB/edit?usp=drive_link&rtpof=true&sd=true
- Google Диск / Google Drive: https://drive.google.com/drive/folders/1ZgpYmpDCZGMfiRQ2_AP1O-M3RvoW7RiX
- Яндекс Диск / Yandex Disk: https://disk.yandex.ru/d/cmqZ-vVNA2Sxyw?w=1

Источники, которыми пользовался автор, перечислены на сайте в разделе «Благодарность». Это неофициальный фанатский материал. «Ведьмак», изображения и карты из игры принадлежат CD PROJEKT RED.

The sources the author used are listed on the site under "Acknowledgements". This is unofficial fan material. The Witcher, its images and its maps belong to CD PROJEKT RED.

## Лицензия / License

### Русский

Весь сайт распространяется под [лицензией MIT](LICENSE). Дорабатывайте, кто хочет: копируйте, меняйте, публикуйте свои версии. Нужно только сохранить текст лицензии.

Лицензия не распространяется на чужие материалы: права на текст исходного руководства остаются у его автора, на изображения и карты из игры у CD PROJEKT RED, а у библиотеки Leaflet и шрифтов свои открытые лицензии.

### English

The whole site is released under the [MIT License](LICENSE). Anyone is welcome to develop it further: copy it, change it, publish your own version. Just keep the license text.

The license does not cover third-party material: rights to the text of the original guide remain with its author, rights to the game's images and maps with CD PROJEKT RED, and the Leaflet library and the fonts have their own open licenses.
