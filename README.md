# Ведьмак 3: сайт-руководство и интерактивная карта

**Русский:** https://alexeyban.github.io/vedmak3-guide/ | **English:** https://alexeyban.github.io/vedmak3-guide/en/

## In English

A Witcher 3 guide website (504 pages) with an interactive map, quest list and Gwent card tracker, in Russian and English.

All information and the original `full_vedmak3.docx` come from the Steam guide by Sooll3 (knon_20@mail.ru): https://steamcommunity.com/sharedfiles/filedetails/?id=2072242349. The English version is a machine-assisted translation of that guide; official English names of quests and places were matched through the Witcher wiki (witcher.fandom.com). Pictures and the map itself still carry Russian labels.

To use it offline, open `site/en/index.html` in a browser. Unofficial fan material; The Witcher belongs to CD PROJEKT RED.

## Источник

Вся информация на сайте и исходный файл `full_vedmak3.docx` взяты из руководства в Steam:
https://steamcommunity.com/sharedfiles/filedetails/?id=2072242349

Автор руководства: Sooll3, knon_20@mail.ru. Источники, которыми пользовался автор, перечислены на сайте в разделе «Благодарность».

Это неофициальный фанатский материал. «Ведьмак», изображения и карты из игры принадлежат CD PROJEKT RED.

## Как открыть

Сайт онлайн: https://alexeyban.github.io/vedmak3-guide/

Без интернета: откройте `site/index.html` в браузере. Сервер не нужен. Чтобы перенести сайт, копируйте папку `site` целиком.

## Пересборка

Исходный `full_vedmak3.docx` (329 МБ) не помещается в репозиторий из-за ограничения GitHub. Скачайте его из раздела Releases и положите в корень проекта.

Пересборка из `full_vedmak3.docx` (нужны pandoc, Python 3 с Pillow, beautifulsoup4, lxml; для шага 2 ещё opencv-python и numpy):

    python3 tools/1_prepare.py   # docx -> HTML, с обрезкой картинок и цветом текста
    python3 tools/2_tiles.py     # сшивка карт областей и нарезка тайлов
    python3 tools/3_site.py      # страницы, картинки, данные
    python3 tools/5_english.py   # английская версия site/en из русской
    python3 tools/4_check.py     # полнота текста, ссылки, картинки, обе версии

`tools/mapdata.py`: координаты номеров, Мест Силы и указателей. `tools/placements.json`: привязка снимков к картам областей. `tools/en/`: перевод (`names.json` названия, `text.json` текст, `ui.json` и `js.json` интерфейс). Если русский текст изменился, `5_english.py` перечислит фрагменты без перевода.
