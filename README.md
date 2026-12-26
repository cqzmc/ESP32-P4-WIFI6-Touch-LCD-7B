<div align="center">

# ESP32-P4-WIFI6-Touch-LCD-7B Enclosure

**Modular, support-free 3D-printable enclosure for Waveshare ESP32-P4-WIFI6-Touch-LCD-7B**  
Ready-to-print **Bambu Lab X2D `.3mf`** · Universal **STL / STEP** · Parametric **CadQuery** source

[![CAD checks](https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B/actions/workflows/cad.yml/badge.svg)](https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B/actions/workflows/cad.yml)
[![Release](https://img.shields.io/github/v/release/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B)](https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B/releases/latest)
[![Bambu X2D](https://img.shields.io/badge/Bambu_Lab-X2D_3MF_Ready-00AE42)](output/current/3MF/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[下载打印文件](#quick-download) · [安装手册](docs/INSTALL_GUIDE.md) · [扩展接口](#expansion-interface) · [源码构建](#build-from-source)

</div>

<p align="center">
  <img src="output/current/previews/hero.png" alt="ESP32-P4-WIFI6-Touch-LCD-7B Enclosure Showcase" width="100%">
</p>

<p align="center"><sub>Rendered from actual CAD solids with a studio backdrop &amp; simulated dashboard UI.</sub></p>

---

## Highlights

- **4-Part Support-Free Print** — 一体齐平主壳、弧形格栅喇叭盒（适配 45100 喇叭）、20° 双翼桌面底座、贴墙薄型壁挂底板，均针对 0 支撑直打设计；屏幕沿用原装 4×M2.5×8 mm 螺丝直锁，无需预埋螺母。
- **Bambu Lab X2D Out-of-the-Box** — 提供已排盘切片的 `.3mf` 工程（0.20 mm 层高 / 4 墙 / 15% Gyroid / 0 支撑），Bambu Studio 双击即打，亦兼容后续 Bambu Handy 发布。
- **Gravity-Lock Modular System** — 背部 125 mm 间距、8 mm 行程重力挂槽（名义前后总余量 0.06 mm），桌面底座与壁挂底板可秒换；附 `expansion_adapter.step` 方便自制扩展挂件。
- **Ribbed Lightweight Shell** — 非功能区背板减薄至 1.2 mm + 6.2 mm 通高 T 型内部加强筋，双 FPC 直通屏幕面开放入口，顶置收窄圆弧摄像头外罩（10×6×12 mm 内腔，适配官方 OV5647）。
- **CI-Verified CAD** — 124 项含原厂板卡及完整排线的装配干涉检查、0.20 mm 逐层承托审计与 GitHub Actions 跨平台重建比对。

---

## Quick Download

推荐直接前往 **[Latest Release](https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B/releases/latest)** 打包下载，或按需获取下方文件：

### Bambu Lab X2D `.3mf`（推荐，Bambu Studio 直接打印）

| File | Filament | Plates & Parts | Est. Filament | Est. Time |
|---|---|---|---:|---:|
| [`ESP32-P4-7B_X2D_PLA_all_4parts.3mf`](output/current/3MF/ESP32-P4-7B_X2D_PLA_all_4parts.3mf) | Bambu PLA Basic | P1: Shell + Speaker + Stand<br>P2: Wall Mount | 131.7 g<br>47.3 g | 11h 05m<br>3h 26m |
| [`ESP32-P4-7B_X2D_PLA_desk_kit.3mf`](output/current/3MF/ESP32-P4-7B_X2D_PLA_desk_kit.3mf) | Bambu PLA Basic | P1: Shell + Speaker + Stand | 131.7 g | 11h 05m |
| [`ESP32-P4-7B_X2D_PLA_wall_kit.3mf`](output/current/3MF/ESP32-P4-7B_X2D_PLA_wall_kit.3mf) | Bambu PLA Basic | P1: Shell + Wall Mount | 114.2 g | 8h 23m |
| [`ESP32-P4-7B_X2D_PETG_all_4parts.3mf`](output/current/3MF/ESP32-P4-7B_X2D_PETG_all_4parts.3mf) | Generic PETG | P1: Shell + Speaker + Stand<br>P2: Wall Mount | 128.7 g<br>46.2 g | 10h 44m<br>3h 27m |

### Universal Source Files

| Part | Bounding Box (mm) | Print Orientation (No Support) | STL | STEP |
|---|---|---|:-:|:-:|
| **Shell** 主壳 | 171 × 113.17 × 22 | Rear flat on bed | [`shell.stl`](output/current/STL/shell.stl) | [`shell.step`](output/current/STEP/shell.step) |
| **Speaker Pod** 喇叭盒 | 138.8 × 49.6 × 33.45 | Grille flat on bed | [`speaker.stl`](output/current/STL/speaker.stl) | [`speaker.step`](output/current/STEP/speaker.step) |
| **Desk Stand** 双翼底座 | 146 × 104 × 52.3 | Plinth flat on bed | [`stand.stl`](output/current/STL/stand.stl) | [`stand.step`](output/current/STEP/stand.step) |
| **Wall Mount** 壁挂底板 | 152 × 88 × 15.68 | Wall face on bed, hooks up | [`wall_mount.stl`](output/current/STL/wall_mount.stl) | [`wall_mount.step`](output/current/STEP/wall_mount.step) |

> 装配与扩展：[`assembly.step`](output/current/STEP/assembly.step) · [`expansion_adapter.step`](output/current/STEP/expansion_adapter.step)

---

## Print & Assembly

详细物料清单、拓竹 X2D 打印步骤、四步图文装机流程与微调排错见 **[安装步骤手册 (`docs/INSTALL_GUIDE.md`)](docs/INSTALL_GUIDE.md)**。

1. **切片打印**：0.4 mm 喷嘴 / 0.20 mm 层高 / 4 圈墙 / 15% Gyroid / **关闭支撑** / 保持 100% 原比例与默认朝向（勿缩放或自动摆正）。
2. **先接线再装屏**：装入 45100 喇叭并穿线接好主板、压入内侧走线槽 → USB/开关侧斜放入屏、理顺双 FPC 与摄像头 → 背面拧紧原装 4 颗 M2.5×8 mm 螺丝。
3. **重力挂接**：上排下滑 8 mm 挂喇叭盒；下排主机下放 8 mm 落座桌面底座或贴墙壁挂底板（壁挂使用 4×M4 螺丝固定，90° Type-C 线经右侧导槽从底部 24×7.8 mm 出线口穿出）。

---

## CAD Engineering Views

<table>
  <tr>
    <td width="50%"><img src="output/current/previews/exploded.png" alt="Exploded CAD view"><br><sub>Exploded assembly</sub></td>
    <td width="50%"><img src="output/current/previews/wall_mount.png" alt="Wall mount and ribbed shell"><br><sub>Flush wall mount & ribbed lightweight shell</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="output/current/previews/fit_details.png" alt="Fit and routing details"><br><sub>Step glass fit, open FPC entry, 0.06 mm hook clearance & wire channel</sub></td>
    <td width="50%"><img src="output/current/previews/camera_clearance.png" alt="Camera hood clearance"><br><sub>Narrowed OV5647 camera hood (14×8 mm outer / 10×6×12 mm cavity)</sub></td>
  </tr>
</table>

---

## Expansion Interface

背部机械挂槽规格（[`cad/interface.py`](cad/interface.py) / [`expansion_adapter.step`](output/current/STEP/expansion_adapter.step)）：

| Parameter | Value (mm) | Parameter | Value (mm) |
|---|---:|---|---:|
| Horizontal pitch (X = ±62.5) | 125.0 | Vertical row pitch (Y = +20 / −28) | 48.0 |
| Entry aperture | 10.0 × 9.0 | Straight slot width | 4.8 |
| Hook stem / head | 4.2 × 8.0 / 8.0 × 8.0 | Slide travel | 8.0 |

---

## Repository Layout

```text
.
├── .github/workflows/   # Automated CAD rebuild check & tag-triggered GitHub Release
├── cad/                 # Parametric CadQuery source, fit/layer checks & X2D 3MF exporter
├── docs/
│   └── INSTALL_GUIDE.md # Illustrated print & assembly manual
└── output/current/
    ├── 3MF/             # Ready-to-print Bambu Lab X2D .3mf kits
    ├── STL/             # Watertight printable meshes (Z min = 0)
    ├── STEP/            # Editable B-Rep solids, assembly & expansion adapter
    ├── previews/        # Promotional hero + CAD engineering & assembly renders
    └── verification/    # Machine-readable fit, layer, slice & SHA-256 evidence
```

---

## Build from Source

Requires **Python 3.12** (Linux headless rendering needs `libgl1 libegl1 libopengl0`):

```bash
git clone https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B.git
cd ESP32-P4-WIFI6-Touch-LCD-7B
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r cad/requirements.txt

python cad/check_release.py       # Verify manifest & evidence (stdlib only)
python cad/build_design.py        # Rebuild all 4 solids, STL & STEP
python cad/check_printability.py  # 0.20 mm layer-by-layer support-free audit
python cad/export_3mf.py          # Optional: re-slice X2D .3mf (requires Bambu Studio)
```

> 完整板卡装配检查（`cad/analyze_board.py` + `cad/verify_design.py`）需自行从 [Waveshare 官方资源](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/Resources-And-Documents) 下载 `ESP32-P4-WIFI6-Touch-LCD-7B_3d-20251108.stp` 置于根目录。

### Verification Status

| Check | Result | Notes |
|---|---|---|
| Solid & Mesh | 4/4 valid single solids, watertight | `output/current/verification/print_validation.json` |
| Assembly Fit | 124/124 pass | Includes full vendor FPCs, 6 joints, rocking ≤ 0.30°, wall mount |
| Layer Audit | 3 modules + camera hood pass | 0 bridges, 0 overhangs, 0 islands at 0.20 mm |
| X2D Slicing | 4 parts + 4 `.3mf` kits pass | Bambu Studio 02.09.02.65, 0 support toolpath, 0 warnings |

*Prototype status: glass fit confirmed physically; narrowed camera hood, ribbed shell, swept stand, slim speaker pod and wall mount await physical recheck.*

---

## License

[MIT](LICENSE) — Waveshare board reference files are not redistributed and remain the property of [Waveshare](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/Resources-And-Documents).
