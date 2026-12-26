# 开发与复现

## 最小构建

使用 Python 3.12 和虚拟环境，依赖见 `cad/requirements.txt`。仓库已包含可直接使用的 STL、STEP、预览和报告。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/check_release.py
python cad/build_design.py
python cad/check_printability.py
```

`check_release.py` 仅依赖标准库，验证发布清单和证据，适合首次构建前运行。构建会覆盖相应导出；STEP 元数据时间可能变化，需重跑必要检查后刷新文件清单。

Windows 使用 `.venv\Scripts\activate`。Linux 可能需要 `libgl1 libegl1 libopengl0`；离屏渲染还依赖可用的 VTK/OpenGL 后端。CI 执行模型构建与逐层检查，不运行依赖原厂文件的装配检查或 macOS Bambu 切片。

## 原厂配合检查

从 [Waveshare 原厂资源入口](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/Resources-And-Documents) 获取 `ESP32-P4-WIFI6-Touch-LCD-7B_3d-20251108.stp`，放入根目录。SHA-256：

```text
f2104dc257ee8575459ddf74404e32faf81e4bcda23a8bfec23b6604c089986c
```

原厂附件可能更新；无法获取此日期文件时请联系厂商。不要直接替换成其他文件：当前坐标和元件检查依赖此文件的组件编号。脚本校验原文件哈希，不改写原件。

```sh
python cad/analyze_board.py
python cad/verify_design.py
```

也可用 `python cad/analyze_board.py /path/to/reference.stp` 指定相同文件。缓存位于 `design/reference/`，不进入 Git 或发布包。`fit_reference.py` 只应用整体坐标平移，完整保留玻璃、LCD、PCB、元件及两根 FPC，不再局部排除排线。`screen_geometry.py` 按 STEP 的两级玻璃轮廓定义前口，并在原排线位置定义两个局部避让；真实排线应力和任意折叠形状仍未仿真。

当前实物反馈已确认屏幕尺寸合适，长短边及台阶配合尺寸保持不动。触摸和 LCD 缺口都必须开到屏幕面；LCD 原有斜顶虽能避开原厂静态排线，却阻挡真实装入，因此禁止恢复该斜顶。`verify_design.py` 使用独立的前端通路包络检查这两个入口，不能只检查最终装配位置。不能只修改玻璃外包尺寸而忽略其 0.25 mm 前沿与后部的不同轮廓。挂钩需检查六组真实接头的双向轴向自由行程，不能仅以远距离拉脱阻挡作为松紧判据。板端插头本体不在原厂模型中，`wire_route.py` 中的 10 × 6.5 × 5.5 mm 插头包络属于待实测预留值；PH 参考外形来源见打印说明，不能当作用户插头的实测值。凹位距内壁必须保留 1.5 mm 实心边。

附件前后翘动反馈对应紧配接口：模块贴合面改为 Z=22.03 mm，名义前后总余量 0.06 mm、贴合间隙 0.03 mm。喇叭盒的框边支点保留在 Z=47 mm，卡扣移到短边。主壳挂槽、左右间距和挂接行程不改。六组接头的双向自由行程须符合目标值，三个完整附件另外在五个法向位置、两个倾转方向采样翘动角，要求采样值不超过 0.30°。采样不等于连续运动包络或材料受力仿真；0.06 mm 是尚待实物验证的紧配试配值。

双翼底座由 `stand.py` 定义。底盘厚 3.8 mm，开口 104 × 84 mm，两侧立臂高 52.3 mm。与原底座相比，底盘向后移动 6 mm，触屏受力方向上的后支点离屏幕更远。立臂侧面按打印高度收腰，需复查喇叭盒、两条麦克风声路、挂槽外扩 1 mm 遮挡及逐层承托。

桌面挂钩单独使用平肩，喇叭和壁挂保留斜肩。为便于无支撑打印，平肩从前斜面长到承托深度后才向两侧展开。左右自由行程测量使用整个接头，体积判定阈值为 0.000001 mm³。在剩余 6、3、1 mm 行程处各偏置 ±0.09 mm，检查导入。落座基准处钩根在宽口与直槽交界的宽度为 4.77 mm，继续向上移动底座 0.18 mm 应先触及渐宽面。实际压力和摩擦力取决于打印结果。额外用局部布尔切除模拟直槽宽 5 mm 的情况，验证前后分别偏置 0.029 mm 可动、0.031 mm 受阻。模拟不改动交付主壳。

`check_printability.py` 从交付网格抽取每侧 88 个截面，估算立臂名义弯曲与轴向应力。以 1.6 mm 理想连续周壁近似四圈墙，忽略填充，假定单臂承受 5 N 竖向力、30 mm 偏心和 2 N 横向力、120 mm 力臂。按各截面的面积 A 和抗弯截面系数 W 计算 5/A + 390/W，单位 MPa。当前最大值为 1.46 MPa，位于打印高度 38.9 mm，见 [逐层报告](../output/current/verification/support_free_geometry.json)。该假设不含钩根、层间结合、材料蠕变、局部应力集中或倾覆，不能据此标称承重。

## 喇叭盒减薄与验收

`cad/speaker.py` 生成一体开口盒、短挂耳、分段格栅和四片卡扣。安装面 Z=22.03 mm，支点面 Z=47 mm，格栅内面 Z=48.4 mm，外面 Z=49.8 mm。最大厚度 21.1 mm 的喇叭装入后背面位于 Z=25.9 mm，距主壳 3.9 mm，保留原来的 3 mm 线束路径。左端局部线槽止于 Z=48.6 mm，外皮厚 1.2 mm。安装后总凸出为 27.8 mm，STL 包围高度另含钩头。

长边壁厚由 4 mm 减至 1.8 mm，卡扣移至两端以保留连续长壁。两端共四片 6.2 × 1.2 mm 的弹臂，原来两片为 10 × 1.2 mm。弹臂直段总截面积从 24 增至 29.76 mm²。每片卡扣背后留 1.7 mm 空间，最大喇叭框边压入需要让开约 0.8 mm。`verify_design.py` 复查每片背后至少 1 mm 的退让空间、四个支点、上下排挂槽外扩 1 mm 的遮挡，以及三个滑动位置的线束与最大喇叭包络。截面积和刚体避让不能证明层间强度、回弹或拆装寿命。

格栅出声区有两条贯通的纵向连接筋，格栅厚度由 2.4 mm 减到 1.4 mm。使用居中 94 × 38 mm 的测量区域，在格栅内对原 STEP 和新实体测得通孔面积分别约 1192.36 和 1665.97 mm²。框边平面至格栅的间隙由 2.6 mm 减至 1.4 mm。实际振膜形状与振幅未知，需试听检查擦碰、共振和异响。

同配置原喇叭盒 STL 的 SHA-256 为 `6dadbdea757b6aed2c411c7c072baad42c2e2e131ead15658f23b298177cb46e`，上次 X2D 切片为 56.14 g / 16968 s。新件为 32.67 g / 11588 s。四件当前输入的哈希和切片估值见[切片记录](../output/current/verification/slice_validation.json)。

## 逐层几何与切片

摄像头实物反馈显示官方 OV5647 小模组位于屏幕前沿，实测头部约 8.5 × 8.5 mm。当前顶部缺口保持正中宽 10 mm、深 10 mm、圆角收口，后方保留 12 mm 深壳壁；顶边正中圆弧脊外罩收窄至外高 8 mm、罩宽 14 mm、均匀壁厚 2 mm（外圆角 3 mm / 内圆角 1 mm），内腔净空 10 × 6 × 12 mm 与 10 mm 缺口平齐无台阶，后方以约 51° 斜坡收回到 Z=22 mm 壳沿以保持免支撑打印。不要沿用原后置排线孔坐标，也不保留后置独立通孔。`screen_geometry.py` 定义局部切除与外罩；`verify_design.py` 独立检查前沿入口、出线、外罩轮廓、内腔与后方实体连续性。

`check_printability.py` 以 0.20 mm 水平截面分析上一层承托、孤岛和两端承托短桥，目标为喇叭盒、底座与壁挂底板（`wall_mount.py`）；还对主壳 STL 顶边摄像头缺口局部独立检查逐层承托，这个局部不允许用桥接通过。主壳侧面接口仍包含桥接。

参考切片使用 Bambu Studio 内置 X2D 0.4 mm、0.20mm Standard 和 Bambu PLA Basic 配置。当前验证版本为 Windows 02.09.02.65。

```sh
python cad/check_slice.py
```

可用 `BAMBU_APP` 指向 Windows 安装目录或 macOS 的 `.app`。脚本在临时目录使用独立配置，关闭支撑，保持交付方向，核对刀路中的机型、材料类型、层高、墙数和填充参数，记录输入哈希、支撑刀路和警告。添加 `--stand-only` 可对照单个底座，不改写四件的报告。添加 `--p1s-petg` 可使用历史 P1S / Generic PETG 配置。

同机对照使用 Bambu Studio 02.09.02.65，原菱形底座 STL 的 SHA-256 为 `f0defc0fc596321e1d069d77f77f824db5c5b2d2f8e1f6219eafedf03e1b3752`。改动前实切估计 69.25 g / 22241 s，新底座 32.19 g / 10315 s。旧挂钩以相同局部实体、判交阈值及名义位置测得左右总行程约 0.0485 mm。新挂钩约 0.0314 mm。直槽单独放宽为 5 mm 的模拟中，旧斜肩前后总行程约 0.187 mm，平肩约 0.060 mm。两版没有改变前后名义总余量。

## 渲染

先完成模型构建与原厂缓存分析，再运行 `python cad/render_design.py`。脚本尝试寻找系统中文字体；也可用 `CAD_CJK_FONT` 指定 `.ttf` / `.ttc`，例如 Linux 安装 Noto CJK 后：

```sh
CAD_CJK_FONT=/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc python cad/render_design.py
```

预览直接渲染实际 BREP。正式图片包括整体、正面、背面、分解、底座、喇叭盒、挂槽遮挡、打印方向、配合细节、摄像头缺口和壁挂底板十一张。摄像头缺口图只显示真实主壳与屏幕局部，不虚构相机实体。安装图解另用 `python cad/render_assembly.py` 生成三张 `assembly_speaker.png`、`assembly_screen.png`、`assembly_mounts.png`，使用同一坐标及已有装配变换，标注接线、斜放屏幕、四颗螺丝和上下排不同挂接方向。喇叭没有独立原厂 3D 模型，图中用明确标注的尺寸占位表示，不将其当作真实振膜或框架模型。

其余裁切和 `assembly_detail_*.png` 为本地中间文件，不进入正式清单。面向 MakerWorld 的图文说明位于 [MAKERWORLD.md](MAKERWORLD.md)，配图使用相对路径，三张安装图可单独上传。

## 发布流程

模型变更后完成相应检查和渲染，本地只刷新发布清单，不创建 ZIP：

```sh
python cad/prepare_release.py --manifest-only
python cad/check_release.py
```

提交并推送源码、导出和检查报告后，打 tag 并推送即可：

```sh
git tag 20261021
git push origin 20261021
```

标签名自行选择，不要求日期或固定前缀。Release 标题直接使用 tag 名。也可在 Actions 中手动运行 **Release models**，填写已有 tag 重新构建发布。

CI 先验证提交的文件和证据，再从该 tag 重建 CAD 并做逐层检查。不同平台的 Open CASCADE 可能产生不同三角划分，因此 `check_rebuild.py` 直接对照提交中的六个 STEP，要求实体数相同、包围边界偏差不超过 0.000001 mm，双向布尔差和体积差均不超过 0.0001 mm³。发布的 STL 保留已实际切片的原始字节和哈希；STEP 使用本次重建结果，不将云端的新 STL 冒充为已经切片的输入。发布任务直接上传：

- `shell.stl` / `shell.step`：主壳。
- `speaker.stl` / `speaker.step`：喇叭盒。
- `stand.stl` / `stand.step`：底座。
- `wall_mount.stl` / `wall_mount.step`：贴墙薄型壁挂底板。
- `assembly.step`：桌面装配。
- `expansion_adapter.step`：扩展接口模板。
- `ESP32-P4-7B_X2D_*.3mf`：由 `cad/export_3mf.py` 生成的 4 套拓竹 X2D 开箱即打工程文件（PLA 四件/桌面/壁挂，PETG 四件）。
- `SHA256SUMS.txt`：以上十四个文件的校验值。

不生成额外 ZIP。源码使用 GitHub 自带的 Source code 下载入口。STEP 由该次构建生成，元数据时间可能变化，校验值按实际发布文件计算。仓库文件清单仍用于核对已提交的源码、模型和检查证据。

几何改动后必须重新生成对应证据。CI 不下载原厂文件，也不假称在 Linux 复跑了完整板卡检查或 macOS Bambu 切片。普通构建只读取仓库；上传 Release 的任务拥有仓库内容写入权限。

## 坐标与接口

单位 mm，装配 +Y 向上、+Z 向背后；主壳背面 Z=22、模块贴合面 Z=22.03，前玻璃约为 Z=0。STL 经变换后贴床，STEP 保留装配位置。

挂点 X=±62.5，上排 Y=20，下排 Y=−28。上下排方向相反，分别让上挂模块和下托底座由重力落座。`interface.py` 的 `flat_adapter()` 为设计模板，不是额外必打印件；新附件应单独验证承载与安装运动。
