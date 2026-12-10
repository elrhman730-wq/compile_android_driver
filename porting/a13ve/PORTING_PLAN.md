# A13VE 4.19 -> Android common 5.15 port plan

Inputs are pinned in `kernel-source.lock`. CI fetches both exact commits.
The source repository's own Actions workflows are never executed.

## Sequence
1. Fetch and verify both source commits.
2. Inventory MT6768, MediaTek and Samsung code, DTS, Kconfig, Makefiles,
   firmware references and board glue.
3. Compare source paths against 5.15 and classify: existing counterpart
   (review/adapt, not assumed drop-in), vendor-only (port required),
   board data/binding (translate/validate), obsolete/duplicate (exclude).
4. Add narrowly scoped compatibility wrappers only for proven API changes.
5. Port and compile one subsystem group at a time.
6. Build the full target and validate on physical A13VE hardware.

## Groups
SoC/clock/reset, pinctrl/GPIO, PMIC/regulators, power/thermal, IOMMU/DMA,
storage, display/GPU, touch/input, audio, camera/ISP, sensors, Wi-Fi/BT/GNSS,
Samsung board glue, DTS/DTBO and boot integration.

A matching path in 5.15 is only a triage signal; it does not prove that the
4.19 implementation can be copied. API/ABI and runtime semantics need review.

The clean ACK build is only a baseline, not an A13VE boot image. Driver-group
builds remain blocked until reviewed 5.15 port sources exist. Boot, display,
touch, charging, storage, audio, camera, connectivity, suspend/resume and
thermal validation require the real device and a recovery path.
