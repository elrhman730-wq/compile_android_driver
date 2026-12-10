#!/usr/bin/env python3
"""Inventory MTK/Samsung/A13VE paths and compare against target 5.15."""
import argparse, csv, json, re, subprocess
from pathlib import Path

GROUPS = [
 ("camera_isp", r"camera|cam_|imgsensor|isp|seninf|mipi.*csi|ccu"),
 ("display_gpu", r"display|drm|dsi|panel|gpu|mali|pvr|mtkfb"),
 ("audio", r"audio|sound|codec|afe|adsp|pcm|aw88"),
 ("connectivity", r"wifi|wlan|bluetooth|btmtk|connac|gps|gnss|fmradio"),
 ("touch_input", r"touch|fingerprint|input|goodix|focaltech|nt36|fts"),
 ("sensors", r"sensor|als|psensor|accelerometer|gyroscope|magnetometer"),
 ("power_thermal_pmic", r"thermal|regulator|pmic|battery|charger|power|gauge|bif"),
 ("iommu_dma", r"iommu|dma|smi|larb|memory.*(protect|secure)"),
 ("storage", r"mmc|ufs|sdhci|nand|flash"),
 ("soc_clock_pinctrl", r"mediatek|mt6768|mtk_|pinctrl|clk|clock|reset|gpio"),
 ("samsung_board", r"samsung|sec_|exynos|a13ve|a137"),
]
RX=[(g,re.compile(p,re.I)) for g,p in GROUPS]
def files(root):
 return subprocess.check_output(["git","-C",str(root),"ls-files","-z"]).decode().split("\0")
def classify(p,target):
 if p.startswith("arch/") and ("dts" in p or "boot" in p):
  return "board-data-or-dts-review"
 if p in target:
  return "5.15-counterpart-exists-review-api"
 return "vendor-only-or-path-moved-port-required"
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--source",required=True); ap.add_argument("--target",required=True)
 ap.add_argument("--out",required=True); a=ap.parse_args()
 src,dst,out=Path(a.source),Path(a.target),Path(a.out); out.mkdir(parents=True,exist_ok=True)
 target=set(files(dst)); rows=[]
 for p in files(src):
  matches=[g for g,rx in RX if rx.search(p)]
  if not matches: continue
  group=matches[0]
  rows.append({"group":group,"path":p,"classification":classify(p,target),"same_path_in_5_15":p in target})
 rows.sort(key=lambda x:(x["group"],x["path"]))
 with (out/"driver-inventory.csv").open("w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=["group","path","classification","same_path_in_5_15"]); w.writeheader(); w.writerows(rows)
 (out/"driver-inventory.json").write_text(json.dumps(rows,indent=2)+"\n")
 counts={}
 for r in rows: counts.setdefault(r["group"],{}).setdefault(r["classification"],0); counts[r["group"]][r["classification"]]+=1
 lines=["# Automated A13VE / MT6768 driver inventory","",f"Files triaged: **{len(rows)}**","",
 "> Path matching is triage only; it does not prove source or ABI compatibility.","",
 "| Group | Files | 5.15 counterpart path | Vendor-only / moved | DTS/board review |","|---|---:|---:|---:|---:|"]
 for g,c in sorted(counts.items()):
  lines.append(f"| {g} | {sum(c.values())} | {c.get('5.15-counterpart-exists-review-api',0)} | {c.get('vendor-only-or-path-moved-port-required',0)} | {c.get('board-data-or-dts-review',0)} |")
 lines += ["","No driver is marked directly portable automatically. Review code, Kconfig, bindings,",
           "firmware, locking, DMA/IOMMU and runtime-PM before integration.",""]
 (out/"driver-inventory.md").write_text("\n".join(lines))
 print(f"Inventoried {len(rows)} tracked files across {len(counts)} groups.")
if __name__=="__main__": main()
