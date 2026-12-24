# HCI commands & events cheatsheet

Опорный справочник по самым нужным opcodes. Полный список — Volume 4 Part E Core spec.

## Структура opcode

```
OPCODE (16-бит, little-endian) = OGF (6 бит) << 10 | OCF (10 бит)
```

Часто записывают как `(OGF|OCF)`: `0x08|0x000d` = LE Create Connection.

## OGF группы

| OGF  | Группа                                |
| ---- | ------------------------------------- |
| 0x01 | Link Control                          |
| 0x02 | Link Policy                           |
| 0x03 | Controller & Baseband                 |
| 0x04 | Informational Parameters              |
| 0x05 | Status Parameters                     |
| 0x06 | Testing                               |
| 0x08 | LE Controller                         |
| 0x3F | Vendor Specific                       |

## Самые употребимые команды

### Controller & Baseband (0x03)

| OCF    | Команда                          | Описание                          |
| ------ | -------------------------------- | --------------------------------- |
| 0x0001 | HCI_Set_Event_Mask              | Какие events получать             |
| 0x0003 | HCI_Reset                       | Сброс контроллера                 |
| 0x0005 | HCI_Set_Event_Filter            |                                   |
| 0x0013 | Write_Local_Name                |                                   |
| 0x0014 | Read_Local_Name                 |                                   |
| 0x0016 | Write_Connection_Accept_Timeout |                                   |
| 0x0024 | Write_Class_Of_Device           |                                   |
| 0x0033 | Host_Buffer_Size                | Размеры буферов хоста             |
| 0x0035 | Host_Number_Of_Completed_Packets|                                   |

### Informational (0x04)

| OCF    | Команда                  |
| ------ | ------------------------ |
| 0x0001 | Read_Local_Version       |
| 0x0002 | Read_Local_Supported_Commands |
| 0x0003 | Read_Local_Supported_Features |
| 0x0009 | Read_BD_ADDR             |

### Link Control (0x01) — BR/EDR

| OCF    | Команда                       |
| ------ | ----------------------------- |
| 0x0001 | Inquiry                       |
| 0x0002 | Inquiry_Cancel                |
| 0x0005 | Create_Connection             |
| 0x0006 | Disconnect                    |
| 0x0009 | Accept_Connection_Request     |
| 0x000a | Reject_Connection_Request     |
| 0x0011 | Authentication_Requested      |
| 0x0013 | Set_Connection_Encryption     |
| 0x0019 | Remote_Name_Request           |
| 0x0028 | Setup_Synchronous_Connection  |
| 0x002b | IO_Capability_Request_Reply   |
| 0x002c | User_Confirmation_Request_Reply|
| 0x002e | User_Passkey_Request_Reply    |

### LE (0x08)

| OCF    | Команда                                  |
| ------ | ---------------------------------------- |
| 0x0001 | LE_Set_Event_Mask                        |
| 0x0002 | LE_Read_Buffer_Size                      |
| 0x0003 | LE_Read_Local_Supported_Features         |
| 0x0005 | LE_Set_Random_Address                    |
| 0x0006 | LE_Set_Advertising_Parameters            |
| 0x0008 | LE_Set_Advertising_Data                  |
| 0x0009 | LE_Set_Scan_Response_Data                |
| 0x000a | LE_Set_Advertising_Enable                |
| 0x000b | LE_Set_Scan_Parameters                   |
| 0x000c | LE_Set_Scan_Enable                       |
| 0x000d | LE_Create_Connection                     |
| 0x000e | LE_Create_Connection_Cancel              |
| 0x0011 | LE_Add_Device_To_Filter_Accept_List      |
| 0x0013 | LE_Connection_Update                     |
| 0x0016 | LE_Read_Remote_Features                  |
| 0x0018 | LE_Rand                                  |
| 0x0019 | LE_Enable_Encryption                     |
| 0x001a | LE_Long_Term_Key_Request_Reply           |
| 0x001b | LE_Long_Term_Key_Request_Negative_Reply  |
| 0x0022 | LE_Set_Data_Length                       |
| 0x0030 | LE_Read_PHY                              |
| 0x0032 | LE_Set_PHY                               |
| 0x0036 | LE_Set_Extended_Advertising_Parameters   |
| 0x0037 | LE_Set_Extended_Advertising_Data         |
| 0x0039 | LE_Set_Extended_Advertising_Enable       |
| 0x0041 | LE_Set_Extended_Scan_Parameters          |
| 0x0042 | LE_Set_Extended_Scan_Enable              |
| 0x0043 | LE_Extended_Create_Connection            |
| 0x0062 | LE_Set_CIG_Parameters                    |
| 0x0064 | LE_Create_CIS                            |
| 0x0068 | LE_Create_BIG                            |
| 0x006e | LE_Setup_ISO_Data_Path                   |

Команды до 0x000e — legacy (BT 4.x), 0x0036–0x0043 — extended (BT 5.0+). После первой extended-команды контроллер отвечает на legacy-команды advertising/scan `Command Disallowed (0x0c)` до сброса, и наоборот.

## События (Event Codes)

| Code | Event                               |
| ---- | ----------------------------------- |
| 0x01 | Inquiry_Complete                    |
| 0x02 | Inquiry_Result                      |
| 0x03 | Connection_Complete                 |
| 0x04 | Connection_Request                  |
| 0x05 | Disconnection_Complete              |
| 0x06 | Authentication_Complete             |
| 0x07 | Remote_Name_Request_Complete        |
| 0x08 | Encryption_Change                   |
| 0x0e | Command_Complete                    |
| 0x0f | Command_Status                      |
| 0x13 | Number_Of_Completed_Packets         |
| 0x23 | Read_Remote_Extended_Features_Complete |
| 0x2c | Synchronous_Connection_Complete     |
| 0x30 | Encryption_Key_Refresh_Complete     |
| 0x3e | LE_Meta                             |
| 0xff | Vendor                              |

### LE_Meta subevents

| Subevent | Описание                              |
| -------- | ------------------------------------- |
| 0x01     | LE_Connection_Complete                |
| 0x02     | LE_Advertising_Report                 |
| 0x03     | LE_Connection_Update_Complete         |
| 0x04     | LE_Read_Remote_Features_Complete      |
| 0x05     | LE_Long_Term_Key_Request              |
| 0x0a     | LE_Enhanced_Connection_Complete       |
| 0x0d     | LE_Extended_Advertising_Report        |
| 0x14     | LE_Channel_Selection_Algorithm        |
| 0x19     | LE_CIS_Established                    |

## Status коды (наиболее частые)

| Code | Значение                                  |
| ---- | ----------------------------------------- |
| 0x00 | Success                                   |
| 0x01 | Unknown HCI Command                       |
| 0x02 | Unknown Connection Identifier             |
| 0x03 | Hardware Failure                          |
| 0x04 | Page Timeout                              |
| 0x05 | Authentication Failure                    |
| 0x06 | PIN or Key Missing                        |
| 0x07 | Memory Capacity Exceeded                  |
| 0x08 | Connection Timeout                        |
| 0x09 | Connection Limit Exceeded                 |
| 0x0c | Command Disallowed                        |
| 0x0d | Connection Rejected due to Limited Resources |
| 0x0e | Connection Rejected Due To Security Reasons |
| 0x10 | Host Timeout                              |
| 0x12 | Invalid HCI Command Parameters            |
| 0x13 | Remote User Terminated Connection         |
| 0x16 | Connection Terminated by Local Host       |
| 0x22 | LMP Response Timeout                      |
| 0x3e | Connection Failed to be Established       |
| 0x3f | MAC Connection Failed                     |

## Кадр HCI на UART (H4)

H4 — это UART-транспорт: тип пакета передаётся первым байтом. На USB (H2) этого байта нет, тип определяет endpoint: команды идут через control, события — через interrupt, ACL — через bulk, SCO — через isochronous. Сокет `HCI_CHANNEL_RAW` отдаёт пакеты с байтом типа при любом транспорте.

- 0x01 — Command
- 0x02 — ACL data
- 0x03 — SCO data
- 0x04 — Event
- 0x05 — ISO data (LE Audio)

Структура command: `[01][opcode_lo][opcode_hi][plen][params...]`.
Структура event: `[04][event_code][plen][params...]`.

## Полезные вычисления

```python
# OGF/OCF из opcode
opcode = 0x200b      # LE_Set_Scan_Parameters
ogf = opcode >> 10
ocf = opcode & 0x3ff
# ogf = 0x08, ocf = 0x000b
```

```bash
# в btmon вывод opcode уже разбит на (OGF|OCF)
```

## ACL handle

`Connection_Handle` (12-бит) + PB Flag (2 бит) + BC Flag (2 бит) = 16-битное поле в начале ACL пакета.

`Number_Of_Completed_Packets` event — обязательная связка для flow control: контроллер сообщает, сколько пакетов он переслал в эфир, чтобы хост знал, можно ли слать ещё.
