# Checkpoint — Модуль 01

## Вопросы

Сверка — [answers.md](answers.md).

1. Какая граница между controller и host? Через что они общаются?
2. Назови 5 опкодов HCI, которые обязательны для любого pairing'а BR/EDR.
3. Почему LE Secure Connections безопаснее LE Legacy?
4. Что такое L2CAP CID? Назови 3 фиксированных CID и их назначение.
5. Что такое профиль GATT? Какие у него обязательные сервисы?
6. Где живёт `bluetoothd`, и что он делает между ядром и приложениями?
7. Чем `agent NoInputNoOutput` отличается от `agent KeyboardDisplay` по выбору pairing-метода?
8. Что такое sniff mode в BR/EDR и зачем он нужен мыши/клавиатуре?
9. Где Linux хранит persistent ключи (LTK, LinkKey)?
10. Почему один BT-чип может работать одновременно как BR/EDR и LE — это один радио или два?

## Задачи

- [ ] Сделал stack-map.md (project-01).
- [ ] Описал connect-flow.md для наушников и keystroke-flow.md для клавиатуры.
- [ ] Описал pair-bredr.md и pair-le.md с разбором каждого пакета.
- [ ] Заполнил IO capabilities матрицу.
- [ ] Прочёл хотя бы Vol 1 Part A и Vol 3 Part C Core Spec.

## Мини-задача

Без подсматривания нарисуй sequence-диаграмму pairing'а LE SC (между host A и host B). Включи: connect → SMP Pairing Req/Resp → public keys exchange → Confirm/Random → DHKey Check → LTK store → encrypt change. Сравни с Core Spec Vol 3 Part H Section 2.3.5.
