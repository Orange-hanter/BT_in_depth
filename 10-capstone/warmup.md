# Warmup — Capstone

## Чек-лист подготовки

- [ ] Пройдены все 9 предыдущих модулей.
- [ ] Свободно владею `btmon`, `btmgmt`, BlueZ D-Bus, kernel BT subsystem.
- [ ] Имею стабильную BT-лабораторию.
- [ ] Есть минимум 3 разных BT-устройства для тестов.

## Выбор проекта

Выбирай по:
- Личной боли (у меня _конкретно_ не работает X).
- Доступности железа.
- Уровню готовности писать kernel-код.

| Проект                    | Скилл                  | Время  | Risk         |
| ------------------------- | ---------------------- | ------ | ------------ |
| 28 Fix real device        | Debugging, kernel-side | 60+    | Низкий       |
| 29 Custom host stack      | Системное программирование | 80+ | Средний (много кода)|
| 30 Vendor dongle support  | RE + kernel + firmware | 60+    | Высокий (если не повезёт с device) |

## Структура

```
mycapstone/
├── README.md            # problem, success criteria, demo
├── ARCHITECTURE.md      # diagrams, components
├── RUNBOOK.md           # how to use, recover from failures
├── BENCHMARKS.md        # measurements
├── CHANGELOG.md
├── docs/
│   ├── protocol.md      # для vendor-proto reverse
│   └── images/
├── src/
└── tests/
```

## Mindset

- Документация — половина проекта.
- Если на 30% времени видишь, что цели недостижимы — пересмотри scope, не таски.
- Регулярно delete-y код, который не работает. Не комментарь — удаляй.
- Регулярно commit. Маленькие чёткие коммиты.

## Готов?

Идём в выбранный проект из [README.md](README.md).
