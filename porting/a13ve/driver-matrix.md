# A13VE 4.19 → Android Common 5.15 port inventory

Status key: `pending-source` means the exact device source has not yet been imported and audited. No driver is marked ported.

| Area | Required evidence from A13VE source | 5.15 integration status |
|---|---|---|
| SoC / machine | MT6768 Kconfig, machine/SoC init, compatible strings | pending-source |
| Device tree | a13ve DTS/DTSI, includes, overlays, reserved memory | pending-source |
| Defconfig | exact A13VE defconfig, fragments, required symbols | pending-source |
| Clocks / reset | clock and reset providers, bindings, consumers | pending-source |
| Pin control / GPIO | pinctrl tables, GPIO mapping, interrupt routing | pending-source |
| Regulators / PMIC | PMIC drivers, regulator constraints, power sequencing | pending-source |
| Power / thermal | cpufreq, devfreq, thermal zones, cooling, battery interfaces | pending-source |
| IOMMU / DMA | IOMMU domains, DMA heaps/buffers, reserved-memory use | pending-source |
| Storage | MMC/UFS controller actually used by board, partition/boot assumptions | pending-source |
| Display / GPU | DSI/panel, framebuffer/DRM path, Mali/vendor GPU interface | pending-source |
| Touch | controller driver, firmware, input configuration | pending-source |
| Audio | ASoC machine, codecs, amplifiers, routing and firmware | pending-source |
| Camera / ISP | sensor drivers, CSI, ISP, EEPROM/actuator and media graph | pending-source |
| Sensors | accelerometer, gyro, proximity, light, fingerprint | pending-source |
| Connectivity | Wi-Fi, Bluetooth, GNSS, modem transport and firmware | pending-source |
| Samsung board glue | board-specific power, USB, charger, MUIC and vendor hooks | pending-source |
| Boot integration | boot.img format, DTB/DTBO placement, cmdline, ramdisk expectations | pending-source |

Do not replace `pending-source` with `ported` until the code has been mapped, built and runtime-tested.
