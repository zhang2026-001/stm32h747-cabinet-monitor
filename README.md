# STM32H747 工业机柜监测与远程维护

嵌入式工程复现记录。项目由双核固件、Bootloader 和 Qt 上位机组成，覆盖温湿度与水浸采集、触控显示、Modbus、告警日志和以太网 OTA。这里提供架构说明、镜像检查和合包工具，以及可重复的本地验证记录。

```mermaid
flowchart LR
    S[温湿度仪表与水浸传感器] --> M4[CM4 · RS485 与 ADC 采集]
    M4 -->|OpenAMP / RPMsg| M7[CM7 · FreeRTOS 应用]
    M7 --> HMI[LVGL 与触控显示]
    M7 --> Storage[FatFs 告警日志]
    M7 <-->|USB CDC · Modbus RTU| PC[Qt 上位机]
    M7 <-->|W5500 TCP · OTA 与日志| PC
    M7 -->|写入非活动槽| AB[CM7 与 CM4 A/B 固件]
    BL[Bootloader 与 EEPROM 元数据] -->|选槽与试启动| AB
```

## 镜像检查与合包

工具使用 Python 3.9 或更高版本的标准库。它核对镜像容量、向量表中的初始栈指针格式，以及 Reset_Handler 是否落在对应槽内，并可生成包含绝对地址的 Intel HEX。

```powershell
python tools/check_images.py cm7-a=path/to/GPIO_CM7_A.bin cm7-b=path/to/GPIO_CM7_B.bin
```

合包需提供 `cm7-boot`、`cm7-a`、`cm4-stub` 和 `cm4-a`，两核的 B 槽可按需加入。两个 CM4 stub 入口同址，每份合包选择一个。输出是静态 Flash 镜像，板卡启动选项和 EEPROM 初始状态由实际部署流程确认。

| 镜像 | Flash 起始地址 | 容量 |
| --- | ---: | ---: |
| CM7 Bootloader | `0x08000000` | 128 KiB |
| CM7 A | `0x08020000` | 384 KiB |
| CM7 B | `0x080A0000` | 384 KiB |
| CM4 stub | `0x08100000` | 128 KiB |
| CM4 A | `0x08120000` | 384 KiB |
| CM4 B | `0x081A0000` | 384 KiB |

[查看构建命令、镜像地址和验证结果](docs/verification.md)

## 项目来源

固件与上位机参考 STM32H747 工业控制仪表配套工程。公开内容为本次整理的架构、离线工具及复编记录。配套源码、教程和固件产物由原提供方分发。
