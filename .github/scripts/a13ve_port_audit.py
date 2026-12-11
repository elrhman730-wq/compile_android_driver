#!/usr/bin/env python3
"""Inventory and compatibility preflight for the A13VE 4.19 -> Android 5.15 port.

This tool never copies vendor drivers into the target tree. It records the source
inventory, checks the pinned source revision, compares path availability against
the target tree, and emits a reviewable report.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

GROUPS = {
    "platform_core": ("drivers/clk/mediatek/", "drivers/pinctrl/mediatek/",
                      "drivers/soc/mediatek/", "drivers/misc/mediatek/base/",
                      "drivers/misc/mediatek/chip/", "drivers/misc/mediatek/cirq/",
                      "drivers/misc/mediatek/emi/", "drivers/misc/mediatek/iommu/"),
    "camera_isp": ("drivers/misc/mediatek/imgsensor/", "drivers/misc/mediatek/cameraisp/",
                   "drivers/misc/mediatek/cam_cal/", "drivers/misc/mediatek/camera_security/",
                   "drivers/misc/mediatek/lens/", "drivers/misc/mediatek/flashlight/"),
    "audio_dsp": ("sound/soc/mediatek/", "sound/soc/samsung/",
                  "drivers/misc/mediatek/audio_ipi/", "drivers/misc/mediatek/adsp/",
                  "drivers/misc/mediatek/scp/", "drivers/misc/mediatek/sspm/"),
    "connectivity_modem": ("drivers/misc/mediatek/connectivity/",
                           "drivers/misc/mediatek/btif/", "drivers/misc/mediatek/conn_md/",
                           "drivers/misc/mediatek/eccci/", "drivers/misc/mediatek/ccci_util/",
                           "drivers/misc/mediatek/ccmni/"),
    "power_pmic_thermal": ("drivers/misc/mediatek/pmic/", "drivers/misc/mediatek/pmic_wrap/",
                           "drivers/misc/mediatek/power/", "drivers/misc/mediatek/thermal/",
                           "drivers/power/supply/mediatek/", "drivers/battery/",
                           "drivers/thermal/mtk_thermal.c"),
    "display_gpu_multimedia": ("drivers/misc/mediatek/lcm/", "drivers/misc/mediatek/mdp/",
                               "drivers/misc/mediatek/m4u/", "drivers/misc/mediatek/cmdq/",
                               "drivers/misc/mediatek/videocodec/", "drivers/misc/mediatek/vdec_fmt/",
                               "drivers/misc/mediatek/jpeg/", "drivers/misc/mediatek/video/"),
    "sensors_input": ("drivers/misc/mediatek/sensor/", "drivers/misc/mediatek/sensors-1.0/",
                      "drivers/input/touchscreen/"),
    "samsung_board_glue": ("drivers/samsung/", "drivers/clk/samsung/",
                           "drivers/pinctrl/samsung/", "drivers/soc/samsung/",
                           "arch/arm64/boot/dts/samsung/"),
    "device_tree_config": ("arch/arm64/boot/dts/mediatek/", "arch/arm64/configs/"),
}
REWRITE_HINTS = (
    "imgsensor/", "cameraisp/", "camera_security/", "audio_ipi/", "adsp/",
    "connectivity/", "btif/", "conn_md/", "eccci/", "ccci_util/", "ccmni/",
    "apusys/", "apu", "m4u/", "iommu/", "cmdq/", "mdp/", "videocodec/",
    "vdec_fmt/", "sspm/", "scp/", "pmic_wrap/", "dramc/", "dvfsrc/",
    "emi/", "dcm/", "geniezone/", "trusted_mem/", "tui/",
)
DIRECT_CANDIDATE_HINTS = (
    "drivers/input/touchscreen/", "drivers/clk/mediatek/",
    "drivers/pinctrl/mediatek/", "drivers/thermal/mtk_thermal.c",
    "drivers/power/supply/mediatek/", "drivers/leds/",
    "drivers/misc/mediatek/vibrator/",
)

def git(path: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()

def classify(path: str) -> tuple[str, str]:
    p = path.lower()
    if any(h in p for h in REWRITE_HINTS):
        return "rewrite-or-deep-port", "Tightly coupled vendor subsystem or private kernel interfaces"
    if p.startswith("arch/arm64/boot/dts/") or p.startswith("arch/arm64/configs/"):
        return "device-specific-rework", "DTS/defconfig must be reconciled with 5.15 bindings and boot layout"
    if p.startswith("drivers/samsung/") or "/samsung/" in p:
        return "compatibility-review", "Samsung board glue; audit dependencies and upstream equivalents"
    if any(p.startswith(h) or p == h for h in DIRECT_CANDIDATE_HINTS):
        return "upstream-match-candidate", "Potentially reusable after API, Kconfig and runtime review"
    if p.startswith("drivers/misc/mediatek/") or p.startswith("sound/soc/mediatek/"):
        return "compatibility-review", "MediaTek vendor driver; inspect private headers, symbols and framework APIs"
    return "supporting-source", "Header, build glue, firmware interface or supporting platform code"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", required=True, type=Path)
    ap.add_argument("--expected-commit", required=True)
    ap.add_argument("--target-path-list", required=True, type=Path)
    ap.add_argument("--json-out", required=True, type=Path)
    ap.add_argument("--markdown-out", required=True, type=Path)
    args = ap.parse_args()

    ref = args.reference.resolve()
    if not (ref / ".git").exists() and not (ref / ".git").is_file():
        raise SystemExit(f"Reference source is not checked out: {ref}")
    actual = git(ref, "rev-parse", "HEAD")
    if actual != args.expected_commit:
        raise SystemExit(f"Pinned source mismatch: expected {args.expected_commit}, got {actual}")

    source_paths = git(ref, "ls-files").splitlines()
    target_paths = set(args.target_path_list.read_text(encoding="utf-8").splitlines())
    records = []
    group_counts = Counter()
    status_counts = Counter()
    for path in source_paths:
        group = next((name for name, prefixes in GROUPS.items()
                      if any(path.startswith(prefix) for prefix in prefixes)), None)
        if not group:
            continue
        status, reason = classify(path)
        counterpart = path in target_paths
        record = {
            "path": path,
            "group": group,
            "classification": status,
            "reason": reason,
            "same_path_exists_in_5_15": counterpart,
        }
        records.append(record)
        group_counts[group] += 1
        status_counts[status] += 1

    if not records:
        raise SystemExit("No A13VE/MediaTek/Samsung source paths were discovered; refusing empty inventory.")

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps({
        "schema": 1,
        "device": "SM-A137F / a13ve / MT6768",
        "source_commit": actual,
        "target": "Android Common Kernel 5.15",
        "source_file_count": len(records),
        "group_counts": dict(sorted(group_counts.items())),
        "classification_counts": dict(sorted(status_counts.items())),
        "files": records,
        "build_policy": "No 4.19 vendor source is copied into 5.15 by this audit. Compile and runtime validation are required after each reviewed port patch.",
    }, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# A13VE 4.19 → Android Common 5.15 source inventory",
        "",
        f"- Pinned 4.19 commit: `{actual}`",
        f"- Discovered relevant tracked files: **{len(records)}**",
        "- Target: Android Common 5.15.216",
        "- This is a source inventory and compatibility preflight, not proof of a completed driver port.",
        "",
        "## Group counts",
        "",
        "| Group | Files |",
        "|---|---:|",
    ]
    lines += [f"| {name} | {count} |" for name, count in sorted(group_counts.items())]
    lines += ["", "## Classification counts", "", "| Classification | Files |", "|---|---:|"]
    lines += [f"| {name} | {count} |" for name, count in sorted(status_counts.items())]
    lines += [
        "", "## Porting rules", "",
        "- Same-path presence in 5.15 is only a comparison hint; it does not establish API or ABI compatibility.",
        "- Candidate files still require diffing against the 5.15 implementation, Kconfig/Makefile integration and compile tests.",
        "- Vendor-coupled camera/ISP, audio DSP, connectivity/modem, memory/media and PMIC stacks require deep porting or redesign.",
        "- DTS, defconfig, boot image layout and reserved-memory definitions must be reconciled as a device integration set.",
        "- No flashable image is produced by this workflow.",
        "", "## File inventory", "",
        "| Group | Classification | 5.15 path exists | Source path |",
        "|---|---|---:|---|",
    ]
    lines += [f"| {r['group']} | {r['classification']} | {'yes' if r['same_path_exists_in_5_15'] else 'no'} | `{r['path']}` |"
              for r in records]
    args.markdown_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Inventory complete: {len(records)} files across {len(group_counts)} groups.")
    print("Classification: " + json.dumps(dict(status_counts), sort_keys=True))
    print("No vendor source was copied or falsely marked as ported.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
