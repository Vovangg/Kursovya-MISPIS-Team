# Связь моделей с программой

Пути к модулям приведены от backend/farm. Страница журнала и форма находятся в frontend/src/main.jsx.

| Элемент | Где описан | Что его реализует |
|---|---|---|
| М1. Роли и доступ | project-description.md, ФТ-01 | views.session, FarmMember, форма входа |
| A1 | idef0.md, ФТ-02 | seed_demo, GET /api/catalog/ |
| A2, A21 | idef0.md, ФТ-03 | views.harvests, HarvestSerializer, проверка площади и массы |
| A22 | idef0.md, ФТ-04 | validate, Season.closed, ограничение one_harvest |
| A23 | idef0.md, ФТ-03 | serializer.save, строка журнала |
| A3 | idef0.md, ФТ-05..08 | reports.summary, seasons.close, таблица и график |
| E1. Поле | data-model.md | models.Field, farm_field |
| E1. Культура | data-model.md | models.Crop, farm_crop |
| E1. Сезон | data-model.md | models.Season, farm_season |
| E1. Урожай | data-model.md | models.Harvest, farm_harvest |
| D0, 1.1. Данные и ответ | dfd.md | POST /api/harvests/, проверка, строка либо ошибка |
| D0, 1.2. Фильтры и отчёт | dfd.md | GET /api/harvests/ и /api/summary/, фильтры в React |
| D0, 1.3. Запрос и статус | dfd.md | POST /api/seasons/{id}/close/ |
| D1. Названия и площадь | dfd.md | farm_field и farm_crop, catalog и select_related |
| D2. Новая запись, поле и сезон | dfd.md | INSERT в farm_harvest и проверка повтора |
| D2. Сборы, площади и записи сезона | dfd.md | агрегаты Sum, проверка harvest_set.exists |
| D3. Годы, статус и его изменение | dfd.md | farm_season, catalog, serializers, seasons.close |
| B1. Ввести и исправить значения | bpmn.md | Агроном сверяет ведомость, повторно отправляет форму |
| B1. Проверить и сохранить | bpmn.md | POST /api/harvests/, серверная валидация и запись |
| B1. Сверить итоги и подтвердить | bpmn.md | Руководитель проверяет журнал и подтверждает операцию |
| B1. Закрыть сезон | bpmn.md | seasons.close, запрет последующего ввода |

Пункты 6–10 из plan.md относятся к продолжению. Операции изменения и удаления через API, создание справочников и пользователей в интерфейсе пока не реализованы.
