# 复编与验证记录

本地源树包含三个平级目录 `Bootloader`、`stm32h7-machine-controller` 和 `OTA`。复编使用独立副本，保留随附 CubeMX 输出和中间件。CM4 Bootloader Makefile 的目标由 `cortex-m7` 修正为 `cortex-m4`。本地源码副本保有修正前的 Git 基线。

## 构建顺序

将 GNU Arm Embedded 工具链及 GNU Make 加入 `PATH`。以下命令从三个工程所在的目录调用，Windows 也可用 `mingw32-make`。

```powershell
make -C Bootloader/Makefile/CM7
make -C Bootloader/Makefile/CM4
make -C stm32h7-machine-controller/Makefile/CM4 all-images
make -C stm32h7-machine-controller/Makefile/CM7 all-slots
```

Qt 上位机使用 Qt 6.11.1、Qt Serial Port 和匹配的 MinGW 工具链。在 `OTA` 的构建子目录运行：

```powershell
qmake ../OTA.pro -spec win32-g++ CONFIG+=release
mingw32-make release
```

## 合并地址化镜像

交付源码的旧 `pack-ab` 目标引用 `OTA/pack_ab_firmware.py`，现有资料中缺少该脚本。仓库的独立实现接受两核实际链接出的 BIN，可按下面的方式生成新的 Intel HEX。示例从本地工程目录运行，`$imageTool` 是此作品仓库中的脚本路径。

```powershell
python $imageTool `
  cm7-boot=Bootloader/Makefile/CM7/build/GPIO_CM7.bin `
  cm7-a=stm32h7-machine-controller/Makefile/CM7/build_A/GPIO_CM7_A.bin `
  cm7-b=stm32h7-machine-controller/Makefile/CM7/build_B/GPIO_CM7_B.bin `
  cm4-stub=stm32h7-machine-controller/Makefile/CM4/build_stub/GPIO_CM4_STUB.bin `
  cm4-a=stm32h7-machine-controller/Makefile/CM4/build_A/GPIO_CM4_A.bin `
  cm4-b=stm32h7-machine-controller/Makefile/CM4/build_B/GPIO_CM4_B.bin `
  --output cabinet-monitor.hex
```

## 硬件验收

板级验收需分别记录双核启动和 RPMsg 服务发现、传感器到界面的读数、上位机升级前后的版本及槽位，以及试启动确认前复位时的回退。

## 实测结果

2026-12-08，Windows 本地复编，ARM GCC 14.3.1、Qt 6.11.1。四组固件构建目标和 Qt Release 构建均通过。上位机生成 `OTA_Host.exe`（377,856 B）。

| 构建镜像 | 文件大小 | 初始栈指针 | Reset_Handler 向量值 |
| --- | ---: | --- | --- |
| CM7 Bootloader | 28,248 B | `0x20020000` | `0x080058ED` |
| CM7 A | 305,512 B | `0x20020000` | `0x080519ED` |
| CM7 B | 305,512 B | `0x20020000` | `0x080D19ED` |
| CM4 stub（Bootloader 工程） | 1,368 B | `0x10048000` | `0x08100499` |
| CM4 stub（应用工程） | 3,568 B | `0x10048000` | `0x08100D15` |
| CM4 A | 49,900 B | `0x10048000` | `0x0812AC31` |
| CM4 B | 49,900 B | `0x10048000` | `0x081AAC31` |

镜像工具通过了错槽、超容量、Thumb 位和跨 64 KiB 边界的离线检查。合包选用应用工程的 CM4 stub。使用 GNU `objcopy` 反解 Intel HEX 后，六个镜像区间与输入 BIN 逐字节一致。本次结果覆盖本地编译和离线校验，板级验收待记录。
