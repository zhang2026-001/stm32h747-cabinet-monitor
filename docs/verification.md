# 构建与固件镜像

固件工程保留 CubeMX 配置和生成代码，常规构建直接使用仓库中的 Makefile。以下命令适用于 Windows PowerShell，运行前将 GNU Arm Embedded GCC、GNU Make 和 Python 加入 `PATH`。

## 构建固件

```powershell
mingw32-make -C Bootloader/Makefile/CM7
mingw32-make -C Bootloader/Makefile/CM4
mingw32-make -C stm32h7-machine-controller/Makefile/CM4 all-images
mingw32-make -C stm32h7-machine-controller/Makefile/CM7 all-slots
```

| 镜像 | Flash 起始地址 | 容量 |
| --- | ---: | ---: |
| CM7 Bootloader | `0x08000000` | 128 KiB |
| CM7 A | `0x08020000` | 384 KiB |
| CM7 B | `0x080A0000` | 384 KiB |
| CM4 stub | `0x08100000` | 128 KiB |
| CM4 A | `0x08120000` | 384 KiB |
| CM4 B | `0x081A0000` | 384 KiB |

CM4 Bootloader 工程和应用工程各有一个同址的 CM4 入口镜像，烧录清单只能选择一个。每个核的 A、B 应用镜像按不同起始地址链接。

## 构建 Qt 上位机

将 Qt 6（含 Qt Serial Port）及匹配的 MinGW 工具链加入 `PATH`。从仓库根目录运行：

```powershell
New-Item -ItemType Directory -Force OTA/build | Out-Null
Push-Location OTA/build
qmake ../OTA.pro -spec win32-g++ CONFIG+=release
mingw32-make release
Pop-Location
```

输出为 `OTA/build/release/OTA_Host.exe`。需要将上位机复制到另一台 Windows 主机时，使用同一套 Qt 的 `windeployqt` 为 Release 产物准备运行时依赖。

## 镜像检查和打包

从仓库根目录运行：

```powershell
python tools/check_images.py `
  cm7-boot=Bootloader/Makefile/CM7/build/GPIO_CM7.bin `
  cm7-a=stm32h7-machine-controller/Makefile/CM7/build_A/GPIO_CM7_A.bin `
  cm7-b=stm32h7-machine-controller/Makefile/CM7/build_B/GPIO_CM7_B.bin `
  cm4-stub=stm32h7-machine-controller/Makefile/CM4/build_stub/GPIO_CM4_STUB.bin `
  cm4-a=stm32h7-machine-controller/Makefile/CM4/build_A/GPIO_CM4_A.bin `
  cm4-b=stm32h7-machine-controller/Makefile/CM4/build_B/GPIO_CM4_B.bin `
  --output cabinet-monitor.hex
```

`--output` 生成带 Flash 绝对地址的 Intel HEX。不传该选项时可单独检查任意一个或多个 BIN。只需 CM7 Bootloader 与 A/B 应用的镜像时，可运行 `mingw32-make -C stm32h7-machine-controller/Makefile/CM7 pack-ab`，输出为该工程下的 `build/cm7-ab.hex`。

## 工具测试

```powershell
python -m unittest discover -s tests
```
