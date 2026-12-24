# Проект 07 — Свой Pairing Agent

## Цель

Agent — это объект на твоей стороне, который BlueZ вызывает при pairing, когда нужно UX (показать passkey, ввести passkey, подтвердить). Реализовать собственный с программным выбором ответа.

## Что вы изучите

- `org.bluez.AgentManager1` (на `/org/bluez`): `RegisterAgent`, `UnregisterAgent`, `RequestDefaultAgent`.
- `org.bluez.Agent1` interface — методы, которые ты реализуешь:
  - `Release()`
  - `RequestPinCode(device) -> string`
  - `DisplayPinCode(device, pincode)`
  - `RequestPasskey(device) -> uint32`
  - `DisplayPasskey(device, passkey, entered)`
  - `RequestConfirmation(device, passkey)`
  - `RequestAuthorization(device)`
  - `AuthorizeService(device, uuid)`
  - `Cancel()`
- IO Capability коды и какой метод выбирается при паре каких capability'и.
- D-Bus signal-based event handling.

## Этапы

### 1. Skeleton агента

```python
import asyncio
from dbus_fast.aio import MessageBus
from dbus_fast.service import ServiceInterface, method
from dbus_fast import BusType

AGENT_PATH = "/com/example/agent"

class Agent(ServiceInterface):
    def __init__(self, accept_any_passkey=True):
        super().__init__("org.bluez.Agent1")
        self.accept = accept_any_passkey

    @method()
    def Release(self):
        print("Agent: Release")

    @method()
    def RequestPinCode(self, device: 'o') -> 's':
        print(f"Agent: RequestPinCode for {device}")
        return "1234"

    @method()
    def DisplayPinCode(self, device: 'o', pincode: 's'):
        print(f"Agent: DisplayPinCode {device}: {pincode}")

    @method()
    def RequestPasskey(self, device: 'o') -> 'u':
        print(f"Agent: RequestPasskey {device}")
        return 123456

    @method()
    def DisplayPasskey(self, device: 'o', passkey: 'u', entered: 'q'):
        print(f"Agent: DisplayPasskey {device} = {passkey:06d} entered={entered}")

    @method()
    def RequestConfirmation(self, device: 'o', passkey: 'u'):
        print(f"Agent: RequestConfirmation {device} passkey {passkey:06d}")
        if not self.accept:
            from dbus_fast import DBusError
            raise DBusError("org.bluez.Error.Rejected", "user declined")

    @method()
    def RequestAuthorization(self, device: 'o'):
        print(f"Agent: RequestAuthorization {device}")

    @method()
    def AuthorizeService(self, device: 'o', uuid: 's'):
        print(f"Agent: AuthorizeService {device} {uuid}")
        # raise rejected чтобы запретить

    @method()
    def Cancel(self):
        print("Agent: Cancel")
```

### 2. Регистрация

```python
async def main(capability="KeyboardDisplay"):
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    agent = Agent()
    bus.export(AGENT_PATH, agent)

    intro = await bus.introspect("org.bluez", "/org/bluez")
    obj = bus.get_proxy_object("org.bluez", "/org/bluez", intro)
    mgr = obj.get_interface("org.bluez.AgentManager1")
    await mgr.call_register_agent(AGENT_PATH, capability)
    await mgr.call_request_default_agent(AGENT_PATH)
    print(f"Agent registered with capability={capability}")
    await asyncio.Future()
```

Capability коды (как строки D-Bus): `"DisplayOnly"`, `"DisplayYesNo"`, `"KeyboardOnly"`, `"NoInputNoOutput"`, `"KeyboardDisplay"`.

### 3. Тестирование

В одном терминале — твой агент. В другом — `bluetoothctl`:

```bash
bluetoothctl
> agent off              # иначе pair обслужит агент самого bluetoothctl
> pair AA:BB:CC:DD:EE:FF
```

В логе твоего агента появится: `RequestConfirmation`, `DisplayPasskey`, или другая операция — в зависимости от IO capability обеих сторон.

### 4. Эксперимент: разные capability

Повтори pairing с разными capabilities:

| Твой capability       | Чужой capability     | Ожидаемый метод           |
| --------------------- | -------------------- | ------------------------- |
| NoInputNoOutput       | KeyboardDisplay      | Just Works                |
| DisplayYesNo          | DisplayYesNo         | Numeric Comparison        |
| KeyboardDisplay       | KeyboardDisplay      | Numeric Comparison (LE SC)|
| KeyboardOnly          | DisplayOnly          | Passkey Entry             |

Сравни с матрицей из проекта 02.

### 5. Logging-only agent

Сделай вариант, где Agent _никогда_ не отказывает, но логирует всё подробно в файл с timestamps. Полезно для observing того, что user-level стек ожидает от агента.

### 6. Bonus: программный «yes/no»

Добавь HTTP-endpoint к агенту: при `RequestConfirmation` приостановить, прислать запрос на `localhost:8080/confirm`, ждать GET с `?accept=yes/no`. Это эмулирует UI без UI.

## Критерии успеха

- Агент успешно становится default, заменяя стандартный.
- Pairing проходит с твоим UX'ом.
- Логи всех типов запросов покрыты разными устройствами.
- Можешь _отменить_ pairing программно (raise DBusError).

## Расширения

- Реализуй persistent state (storage уже-paired устройств) и trust policy.
- Сделай policy-engine: «пускать только устройства с определёнными UUID's в `AuthorizeService`».
- Сравни с `bluez/test/simple-agent` — образцовый пример в исходниках.

## Ресурсы

- BlueZ `doc/org.bluez.Agent.rst`, `doc/org.bluez.AgentManager.rst`.
- `bluez/test/simple-agent` (Python).
- Core Spec Vol 3 Part H: что значит каждый pairing method.
