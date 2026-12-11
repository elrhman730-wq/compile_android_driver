# A13VE 4.19 → Android Common 5.15 driver matrix

The file-level inventory is generated in CI from the pinned `reference/4.19` submodule. The matrix below records the integration strategy; it deliberately does not mark any driver as ported before code review, compilation and runtime validation.

| Group | 4.19 source areas | Initial portability decision | Required 5.15 work |
|---|---|---|---|
| SoC / platform core | `drivers/clk/mediatek`, `drivers/pinctrl/mediatek`, `drivers/soc/mediatek`, `drivers/misc/mediatek/base`, `chip`, `cirq` | Compatibility review; reuse only where 5.15 has matching framework APIs | Clock/reset, pinctrl, IRQ, power-domain, regulator and provider API mapping |
| Camera / ISP | `imgsensor`, `cameraisp`, `cam_cal`, `camera_security`, `lens`, `flashlight` | Rewrite / deep port | V4L2/media-controller, I2C, DMA/IOMMU, clocks, runtime PM and vendor ISP interfaces |
| Audio / DSP | `sound/soc/mediatek`, `sound/soc/samsung`, `audio_ipi`, `adsp`, `scp`, `sspm` | Rewrite / deep port for vendor IPC; ASoC pieces reviewed individually | ASoC component/DAI APIs, firmware loading, mailbox/IPC and codec integration |
| Connectivity / modem | `connectivity`, `btif`, `conn_md`, `eccci`, `ccci_util`, `ccmni` | Rewrite / deep port | cfg80211/mac80211 or vendor WLAN interface, HCI, rpmsg/IPC, netdev and modem transport |
| Power / PMIC / thermal | `pmic`, `pmic_wrap`, `power`, `drivers/power/supply/mediatek`, `drivers/battery`, `thermal` | Compatibility review; vendor PMIC internals likely need deep port | MFD/regmap/regulator/power-supply/thermal/cpufreq APIs and board constraints |
| Display / GPU / multimedia | `lcm`, `mdp`, `m4u`, `cmdq`, `videocodec`, `vdec_fmt`, `jpeg`, `video` | Rewrite / deep port for proprietary pipelines | DRM/panel, DMA-BUF, IOMMU, sync fences, media and vendor GPU interfaces |
| Sensors / input | `sensor`, `sensors-1.0`, `drivers/input/touchscreen`, vibrator | Upstream-match candidates mixed with vendor framework code | Input/IIO APIs, threaded IRQ, regulator/pinctrl, firmware and device-tree bindings |
| Samsung board glue | `drivers/samsung`, Samsung clock/pinctrl/SoC and DTS trees | Compatibility review / device-specific rework | Samsung class, reboot/power hooks, board interfaces and upstream binding review |
| Device tree / boot config | `arch/arm64/boot/dts/mediatek`, `arch/arm64/boot/dts/samsung`, `arch/arm64/configs/a13ve*_defconfig` | Device-specific rework | Reconcile all bindings, reserved memory, regulators, clocks, GPIOs, boot DTB/DTBO and config symbols |

## Meaning of classifications

- **upstream-match-candidate**: likely has a framework equivalent; still requires source diff, API review and compile/runtime tests.
- **compatibility-review**: vendor-specific code must be mapped against 5.15 interfaces before deciding reuse or rewrite.
- **rewrite-or-deep-port**: tightly coupled to vendor-only frameworks or private kernel internals; do not copy wholesale.
- **device-specific-rework**: DTS, defconfig and boot integration must be ported as a consistent hardware description.
- **supporting-source**: headers, build glue and related platform code; follow dependencies of the parent driver.

A same-path file in 5.15 is not proof of compatibility. The CI report records path presence only, not semantic equivalence.
