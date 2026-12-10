# Android 5.15 kernel candidate for a13ve

## Selected upstream baseline

- Repository: https://android.googlesource.com/kernel/common
- Release tag: `android14-5.15-2026-10_r3`
- Kernel version: `5.15.216`
- Release date: 2026-12-05
- Source/release information: https://source.android.com/docs/core/architecture/kernel/gki-android14-5_15-release-builds

This is the best-maintained official Android Common 5.15 baseline found for an Android 14-era GKI experiment. Prefer this fixed release tag over a moving branch so CI builds are reproducible.

## Important a13ve compatibility status

This is an Android Common **GKI** kernel, not an SM-A137F/MT6768 device kernel. The A13VE currently uses a Samsung MediaTek downstream 4.19 non-GKI kernel. Therefore this source is a research/build baseline only; it is **not boot-ready** on the A13VE.

Changing the current `kadeflow.yaml` from 6.1 to 5.15 does not port the device. Before making 5.15 the active build target, the project still needs a compatible MT6768 platform/device implementation: device tree and DTBO integration, MediaTek clock/pinctrl/PMIC/thermal/ IOMMU and DMA plumbing, storage, display, audio, camera/ISP/sensors, modem/connectivity and Samsung board-specific pieces. The existing 4.19 drivers cannot be assumed to compile as external modules or to work against GKI 5.15; many are tightly coupled to vendor kernel internals and must be ported and validated individually.

## Safe integration plan

1. Keep the existing `kadeflow.yaml` unchanged until the target's boot architecture and driver strategy are proven. The current file is configured for GKI 6.1.
2. Use this 5.15 tag as a separate CI experiment, not as a replacement for the known-working 4.19 kernel.
3. First build the unmodified Android Common tree and verify the build system/toolchain.
4. Port MT6768 platform code and board/device-tree support in stages; do not treat a successful generic GKI build as evidence that the phone can boot.
5. Only after a bootable device tree and required vendor modules exist, integrate KernelSU Next, SUSFS 2.4 and the A13VE packaging/AnyKernel3 flow, then test on device.

## Fetch the pinned source

```bash
git clone https://android.googlesource.com/kernel/common android-kernel-5.15
cd android-kernel-5.15
git checkout android14-5.15-2026-10_r3
```

Do not flash a generic GKI artifact on the SM-A137F as-is.
