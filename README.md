# STM32H747 工业机柜监测与远程维护终端

面向配电柜和工业机柜的双核嵌入式终端，提供温湿度与水浸监测、触控 HMI、Modbus RTU 接入、告警日志和以太网固件升级。仓库包含 Bootloader、CM4/CM7 应用、Qt 上位机和固件打包工具。

## 系统架构

```mermaid
flowchart LR
    S[RS485 温湿度仪表与水浸传感器] --> M4[CM4 · RS485 与 ADC 采集]
    M4 -->|OpenAMP / RPMsg| M7[CM7 · FreeRTOS 应用]
    M7 --> HMI[LVGL 触控界面]
    M7 --> Storage[FatFs 告警日志]
    M7 <-->|USB CDC / Modbus RTU| PC[Qt 上位机]
    M7 <-->|W5500 TCP / OTA 与日志| PC
    M7 -->|写入非活动槽| AB[CM7 与 CM4 A/B 固件]
    BL[Bootloader / EEPROM] -->|选槽与试启动| AB
```

- **采集与通信**　CM4 通过 RS485 轮询温湿度仪表，并采样水浸输入。采集数据经 RPMsg 送至 CM7，供 HMI 和 USB CDC Modbus 从站读取。
- **远程维护**　Qt 上位机经 W5500 TCP 发送固件分包。固件写入非活动槽，整镜像校验通过后登记试启动。启动状态使用 EEPROM 双副本保存。
- **显示和运行监控**　CM7 使用 LVGL、DMA2D 和 SDRAM 帧缓冲显示数据。告警日志写入 FatFs，可通过独立 TCP 通道导出。任务心跳由 IWDG 监督任务检查。

## 快速开始

固件使用 GNU Arm Embedded GCC 和 GNU Make。上位机使用 Qt 6、Qt Serial Port 和匹配的桌面编译器。镜像工具需要 Python 3.9 或更新版本。

```powershell
mingw32-make -C Bootloader/Makefile/CM7
mingw32-make -C Bootloader/Makefile/CM4
mingw32-make -C stm32h7-machine-controller/Makefile/CM4 all-images
mingw32-make -C stm32h7-machine-controller/Makefile/CM7 all-slots
```

完整的 [构建与固件镜像指南](docs/verification.md) 包含 Qt 构建命令、Flash 分区、镜像检查和两核合包示例。

## 目录

| 目录 | 内容 |
| --- | --- |
| [`Bootloader`](Bootloader/) | CM7 启动、CM4 启动入口、EEPROM 元数据和跳转逻辑 |
| [`stm32h7-machine-controller`](stm32h7-machine-controller/) | CM4 与 CM7 应用、BSP、外设驱动和中间件 |
| [`OTA`](OTA/) | Qt 上位机、网络与串口通信、升级和日志页面 |
| [`tools`](tools/) | BIN 分区检查和 Intel HEX 合包 |
| [`tests`](tests/) | 固件镜像逻辑测试，运行 `python -m unittest discover -s tests` |

## 许可证

组件使用各自的许可证。随代码分发的版权声明及许可文件见 [许可证索引](LICENSES.md)。
