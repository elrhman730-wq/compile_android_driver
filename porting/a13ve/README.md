# A13VE platform integration layer (planning scaffold)

This directory is the device-port boundary for the SM-A137F (a13ve). It deliberately contains documentation and validation metadata only; it does not pretend that generic GKI is already a bootable A13VE kernel.

## Fixed clean baseline

- Android Common: `kernel/common`
- Android branch: `android14-5.15-2026-10`
- Release tag: `android14-5.15-2026-10_r3`
- Kernel version: `5.15.216`
- Release date: 2026-12-05
- Source commit: `17cdad94bd846796b838d289b25c1ac3e1c6090a`
- Device source: not imported yet
- KernelSU / SUSFS / KPM: explicitly excluded

The tag and commit are pinned in `kernel-source.lock`. The GKI workflow is a clean upstream baseline build only. The device port will be a separate integration stage.

## Layering plan

1. **Common kernel baseline** — build and archive the pristine Android Common 5.15 result.
2. **MTK platform layer** — add the A13VE-compatible MediaTek platform code from the device's downstream source: SoC support, clocks, pinctrl, regulators/PMIC, power/thermal, IOMMU/DMA, interconnect and required core drivers.
3. **Board/device layer** — board DTS/DTSI, defconfig fragments, reserved memory, boot image/DTB/DTBO layout, and Samsung board configuration.
4. **Peripheral layer** — storage, display, touch, audio, camera/ISP/sensors, Wi-Fi/Bluetooth/GNSS and modem interfaces.
5. **Build and boot validation** — compile each layer, compare configs/symbols, package only after the actual boot chain is understood, then test incrementally.

## Rules

- Do not copy 4.19 driver directories wholesale into 5.15.
- Do not assume vendor drivers can be built as external modules; many depend on downstream internals and must be ported in-tree.
- Do not invent DTS nodes, GPIOs, regulators, clocks, reserved-memory regions or module lists. Extract them from the exact SM-A137F source and device firmware.
- Keep the upstream baseline immutable. Device changes must be isolated in reviewed patches or a dedicated integration branch.
- No KSU, SUSFS, KPM, root hiding, or unrelated kernel modifications during bring-up.
- A successful GKI build is not evidence of device bootability.

## Next operation

Import the exact A13VE downstream kernel repository and record its URL, branch, commit, license and build instructions. Then inventory its `arch/arm64/boot/dts`, `arch/arm64/configs`, `drivers/`, `include/`, `sound/` and vendor-specific trees. Only after that inventory should we decide which platform and board components can be ported to 5.15.
