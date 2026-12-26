# ESP32-P4 7B 模块化外壳（支持拓竹 X2D 一键打印）

为 **Waveshare ESP32-P4-WIFI6-Touch-LCD-7B** 设计的免支撑 3D 打印模块化外壳，包含一体屏幕主壳、可拆弧形格栅喇叭盒、双翼桌面底座与贴墙薄型壁挂底板。

**MIT 完全开源，不设任何限制，任何人均可无条件自由下载、打印、修改与商用。** 直接提供已针对 **拓竹 Bambu Lab X2D** 排盘切片好的 **`.3mf` 工程文件**（在 Bambu Studio 打开即可直接打印，兼容后续 Bambu Handy 发布），同时开源全部 **STL / STEP 模型与 CadQuery 源码**。

Open-source (MIT, unrestricted) CadQuery enclosure for the Waveshare ESP32-P4-WIFI6-Touch-LCD-7B with a flush display, detachable speaker pod, one-piece desk stand, flush wall-mount backplate, and ready-to-print Bambu Lab X2D `.3mf` files. Dimensions are in millimetres.

![整体预览](output/current/previews/overview.png)

## 快速下载与一键打印（推荐拓竹 X2D 用户）

- **[完整打印与安装步骤手册](docs/INSTALL_GUIDE.md)**：零基础打印设置、物料清单与分步图文装机教程。
- **[GitHub Releases 打包下载](https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B/releases/latest)**：一键下载所有 X2D `.3mf`、`.stl`、`.step`、装配体、扩展模板与校验值。
- **[拓竹 X2D 现成 3MF 工程](output/current/3MF/)**：下载后用 **Bambu Studio** 直接打开即可打印（已设好免支撑、4 圈墙、15% Gyroid 填充、0.20 mm 层高）。
- **[STL 打印文件](output/current/STL/)** / **[STEP 可编辑模型](output/current/STEP/)** / **[装配 STEP](output/current/STEP/assembly.step)**。

### 拓竹 X2D `.3mf` 文件清单（Bambu Studio 直接打开打印）

| 3MF 文件 | 耗材配置 | 包含零件与分盘 | 预计耗材 | 预计耗时 | 适用场景 |
|---|---|---|---:|---:|---|
| [ESP32-P4-7B_X2D_PLA_all_4parts.3mf](output/current/3MF/ESP32-P4-7B_X2D_PLA_all_4parts.3mf) | Bambu PLA Basic | 盘 1：主壳 + 喇叭盒 + 底座<br>盘 2：壁挂底板 | 盘 1：131.69 g<br>盘 2：47.30 g | 盘 1：11h 05m<br>盘 2：3h 26m | 全套打包 / Bambu Handy 按盘选打 |
| [ESP32-P4-7B_X2D_PLA_desk_kit.3mf](output/current/3MF/ESP32-P4-7B_X2D_PLA_desk_kit.3mf) | Bambu PLA Basic | 单盘：主壳 + 喇叭盒 + 底座 | 131.69 g | 11h 05m | 桌面摆放首选（单盘直出） |
| [ESP32-P4-7B_X2D_PLA_wall_kit.3mf](output/current/3MF/ESP32-P4-7B_X2D_PLA_wall_kit.3mf) | Bambu PLA Basic | 单盘：主壳 + 壁挂底板 | 114.15 g | 8h 23m | 贴墙安装首选（单盘直出） |
| [ESP32-P4-7B_X2D_PETG_all_4parts.3mf](output/current/3MF/ESP32-P4-7B_X2D_PETG_all_4parts.3mf) | Generic PETG | 盘 1：主壳 + 喇叭盒 + 底座<br>盘 2：壁挂底板 | 盘 1：128.67 g<br>盘 2：46.22 g | 盘 1：10h 44m<br>盘 2：3h 27m | 耐温 / 更强韧性需求 |

> **打印要点**：使用 **0.4 mm 喷嘴**、**纹理 PEI 板**、**关闭支撑**、**保持 100% 原比例与默认朝向（勿自动摆正）**。桌面底座与壁挂底板共用下排重力挂槽，按需选择打印即可。

### 单个零件 STL 清单（适用于任意 3D 打印机）

| 零件 | 包围尺寸 (mm) | 打印朝向（关闭支撑） | 数量 |
|---|---|---|---:|
| [主壳 shell.stl](output/current/STL/shell.stl) | 171 × 113.17 × 22 | 背面贴床，屏幕口朝上 | 1 |
| [喇叭盒 speaker.stl](output/current/STL/speaker.stl) | 138.8 × 49.6 × 33.451 | 弧形格栅贴床，开口朝上 | 1 |
| [底座 stand.stl](output/current/STL/stand.stl) | 146 × 104 × 52.3 | 平整底盘贴床 | 1 |
| [壁挂底板 wall_mount.stl](output/current/STL/wall_mount.stl) | 152 × 88 × 15.681 | 墙面底贴床，挂钩朝上 | 1 |

## 三步快速安装（详细图文请看[安装步骤手册](docs/INSTALL_GUIDE.md)）

1. **装喇叭与理线**（壁挂可跳过）：先将 45100 喇叭振膜朝格栅卡入喇叭盒，引线穿过主壳背面居中孔接上主板并压入壳内走线槽；此时暂不挂喇叭盒。
2. **斜放装屏与锁螺丝**：先斜放开关 / USB 一侧再放下按键一侧，让触摸、LCD 排线与可选摄像头从开放缺口自然落位，最后从背面拧紧原装 4 颗 **M2.5 × 8 mm** 螺丝（无需预埋螺母）。
3. **挂接桌面底座 / 壁挂底板**：上排向下滑 **8 mm** 挂喇叭盒；下排主机向下滑 **8 mm** 落座双翼桌面底座或贴墙壁挂底板（壁挂使用 4 颗 M4 螺丝固定，90° Type-C 线可经右侧导槽从底部 `24 × 7.8 mm` 口隐藏穿出）。

![装喇叭与壳内理线](output/current/previews/assembly_speaker.png)

![屏幕斜放与背面紧固](output/current/previews/assembly_screen.png)

![模块挂接与拆卸方向](output/current/previews/assembly_mounts.png)

向上提主机是拆卸底座/壁挂的动作，移动整机时请同时托住底座。当前无防提脱锁定结构。

## 结构设计特点

- **屏幕齐平落座**：边框与后盖一体，开口侧设两级玻璃台阶（前沿 99.17 mm、后部 98.77 mm，长边保持原尺寸）；触摸与 LCD 排线均设直通屏幕面的开放缺口。
- **接口全通与收窄摄像头外罩**：电源、USB、开关、按键、TF 卡与双麦克风声路完全保留；顶部中央为 `10 × 10 mm` 开放槽与收窄圆弧脊外罩（外宽 14 mm、外高 8 mm、均匀 2 mm 壁厚，内腔 10 × 6 × 12 mm，后方 51° 斜坡免支撑）。
- **主壳减重提速与内部加筋**：非功能区背板内侧减薄至 1.2 mm（保留挂槽区 3.6 mm、螺丝柱与走线区），侧/底壁经 ≥ 48° 自承托内斜面收薄至 2.0 mm，内置通高 6.2 mm 的 T 型加强筋串联四壁，背面 4 条宽散热槽。
- **贴墙薄型壁挂底板**：一体免支撑 [wall_mount.stl](output/current/STL/wall_mount.stl)（152 × 88 × 10 mm），四角 90 × 60 mm M4 沉头孔，内藏 7.8 mm 走线腔，+X（正面左侧 USB 侧）留 90° Type-C 弯头导槽并从底部居中 `24 × 7.8 mm` 穿线口引出，完整遮挡下排挂槽并避让双麦。
- **弧形格栅喇叭盒与双翼底座**：适配标称 99.5 × 44.5 × 20.8 mm 的 45100 喇叭，装机凸出 27.8 mm，两端 4 片内置卡扣；双翼底座后仰 20°、平肩宽头 8.6 mm、渐宽钩根收紧配合，名义前后总余量 0.06 mm。

![弧形格栅喇叭盒](output/current/previews/speaker.png)

![装配分解](output/current/previews/exploded.png)

![配合与走线细节](output/current/previews/fit_details.png)

![顶部摄像头开放缺口](output/current/previews/camera_clearance.png)

![壁挂底板与主壳轻量化加强结构](output/current/previews/wall_mount.png)

## 扩展接口

本项目的背部重力挂槽为**纯机械扩展接口**，源文件在 [cad/interface.py](cad/interface.py)，提供 [空白扩展模板 STEP](output/current/STEP/expansion_adapter.step)。

| 参数 | 数值 (mm) |
|---|---:|
| 左右挂点中心距 | 125 |
| 上下排中心距 | 48 |
| 宽口尺寸 | 10 × 9 |
| 直槽宽 | 4.8 |
| 标准插脚窄根 / 宽头 | 4.2 × 8 / 8 × 8 |
| 挂接行程 | 8 |

## 检查状态

| 检查 | 当前结果 | 边界 |
|---|---|---|
| CAD / STL | 四件均为有效单实体、封闭网格、Z 最低点为 0 | 不验证材料强度 |
| 装配 | 124 项通过，含完整排线、两个前端入口、收窄摄像头外罩、两级玻璃、六组挂钩间隙、三附件翘动采样、走线、壁挂底板与挂槽遮挡 | 离散位置检查，非连续运动或疲劳仿真；未验证摄像头视场与墙面锚栓承载 |
| 逐层几何 | 喇叭盒、底座、壁挂底板及摄像头缺口局部通过 0.20 mm 逐层承托检查 | 不模拟挤出、冷却和变形 |
| 拓竹 X2D 切片与 3MF | 4 个单件与 4 套组合 `.3mf` 均以 0 支撑刀路、0 警告通过切片 | Bambu Studio 02.09.02.65 / X2D / 0.4 mm 喷嘴参考配置 |
| 实物反馈 | **屏幕尺寸已确认合适，摄像头外罩已按真机实拍收窄** | 新喇叭盒、底座、收窄外罩、加筋轻量化主壳与壁挂底板待实物复测 |

详见 [检查报告](output/current/verification/) 与 [技术与试配说明](output/current/README.md)。

## 从源码修改与构建

需要自行修改尺寸或二次开发时，建议使用 Python 3.12：

```sh
git clone https://github.com/cqzmc/ESP32-P4-WIFI6-Touch-LCD-7B.git
cd ESP32-P4-WIFI6-Touch-LCD-7B
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/check_release.py
python cad/build_design.py
python cad/check_printability.py
```

Windows 使用 `.venv\Scripts\activate` 激活环境；已安装 Bambu Studio 时可运行 `python cad/export_3mf.py` 重新导出 4 套 X2D `.3mf` 文件。完整板卡配合检查与渲染说明见 [开发说明](docs/DEVELOPMENT.md)。

## 开源许可与致谢

本项目原创源码、STL / STEP / 3MF 模型与文档均采用 **[MIT License](LICENSE)** 完全开源，不设作者署名或使用限制，任何人均可无条件自由使用、修改、分享与商用。

原厂板卡参考文件（STEP / DWG / PDF）归 Waveshare 所有，不随本仓库分发，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；板卡资料参阅 [Waveshare 官方资源](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/Resources-And-Documents)。推送任意 Git tag 即可由 [GitHub Actions](.github/workflows/release.yml) 自动校验并发布全部模型与 `.3mf` 文件。
