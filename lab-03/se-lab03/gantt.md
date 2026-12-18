# Діаграма Ганта

```mermaid
gantt
    title Облік лабораторного обладнання (CPM 35.67 дн., дедлайн 50 дн.)
    dateFormat YYYY-MM-DD
    excludes weekends

    section 1. Аналіз і дизайн
    1.1 Вимоги, БД та UI (Dev1)             :crit, p11, 2026-09-07, 4d
    1.2 Середовище та CI (Dev2)             :crit, p12, after p11, 3d

    section 2. Каталог та імпорт
    2.1 Каталог приладів (Dev1)             :crit, p21, after p12, 5d
    2.2 Імпорт таблиці без втрат (Dev2)     :p22, after p11, 6d

    section 3. Видача й повернення
    3.1 Реєстрація видачі/повернення (Dev1) :crit, p31, after p21, 6d
    3.2 Історія операцій (Dev2)             :p32, after p31, 4d

    section 4. Нагадування
    4.1 Планувальник строків (Dev2)         :crit, p41, after p31, 4d
    4.2 Шаблони нагадувань (Dev1)           :crit, p42, after p41, 3d

    section 5. Звіт інвентаризації
    5.1 Агрегація залишків (Dev1)           :p51, after p31, 4d
    5.2 Експорт PDF/XLSX (Dev2)             :p52, after p51, 3d

    section 6. Друк QR-наліпок
    6.1 Генератор QR-кодів (Dev2)           :p61, after p21, 3d
    6.2 Шаблон друку наліпок (Dev1)         :p62, after p61, 3d

    section 7. Якість і запуск
    7.1 Тести, звірка імпорту (QA)          :crit, p71, after p42, 6d
    7.2 Деплой та приймання (PM)            :crit, p72, after p71, 3d
```
