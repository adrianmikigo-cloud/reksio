---
name: photo-retouch-master
description: >-
  Retusz i wykańczanie zdjęć: korekcja koloru, jasności i kontrastu, wyrównanie horyzontu, usuwanie drobnych niedoskonałości, maski do portretów i zdjęć RAW, wersje przed/po. Używaj przy retuszu zdjęć klubowych, obróbce fotografii, korekcji koloru, selekcji i wykańczaniu materiału do publikacji. Also matches: photo retouch, colour correction, photo editing, RAW development, portrait retouching, before/after.
  Oryginalny opis źródłowy: 【被动触发·哈苏徕卡色彩科学修图】提及“修图”、“调色”、“精修照片”、“选片”、“照片后期”时激活。含几何地平线调平、线性光 HNCS 高光软肩、徕卡 3D Pop 微反差、YIQ 肤色校准、进阶 RAW/人像遮罩与 1:1 对比图验收。

---

# Photo Retouch Master — 色彩科学修图、几何调平与批量精修（被动触发）

> **触发属性：被动触发（Passive / Command-Triggered）**
> 收到“修图”、“精修”、“调色”、“选片”指令时激活。用确定的色彩科学管线与脚本直接处理并交付，不套廉价高饱和滤镜，不做塑料磨皮涂抹。

## 1. 端到端色彩科学管线

### 第 0 步：选片与几何调平（批量活动原片）
- 面对大量活动原片，先初筛剔除闭眼、失焦废片；
- 存在建筑歪斜或水面倾斜时，先用 Apple Vision（`VNDetectHorizonRequest`）或 OpenCV 霍夫直线检测倾角并自动旋转裁切校正。

### 第 1 步：16-bit RAW 解算与线性高光软肩（HNCS 思路）
- **常规快速路径**：`.ARW` / `.CR3` / `.NEF` / `.DNG` 先解算为 16-bit 线性 TIFF（macOS 可用 `sips` 或 `CIRAWFilter`，跨平台可用 `rawpy` / LibRaw）；
- **大光比 RAW 进阶**：高光严重过曝或阴影死黑时，优先用 16-bit 线性 RAW 解码（如 macOS CoreImage `CIRAWFilter` 或 `rawpy` 线性输出）拉回高光、校白平衡与镜头畸变，避免 8-bit 阶段硬裁切细节。
- 在线性光空间做曝光补偿后，对高光区（$x \ge t$，默认 $t = 0.70$）用双曲正切软肩平滑滚降，保留云层与高光皮肤层次：
  $$f(x) = t + (1 - t) \cdot \tanh\left(\frac{x - t}{1 - t}\right)$$

### 第 2 步：YIQ 肤色校准与逆光人像局部遮罩
- 在 YIQ 空间将皮肤区域 $Q$ 轴（品红-绿偏移）向 $I$ 轴（橙-青肤色线，约 $22^\circ \sim 25^\circ$）温和收拢，去除树荫绿反光与室内荧光灯杂色。
- **环境光保护底线**：以下区间仅作标准日光/亮调人像参考；遇到**夜景、暖钨丝灯、日落逆光或暗调伦勃朗布光**时，优先保留现场环境色温与影调氛围，严禁机械硬拉亮度毁掉光影层次：
  - 东亚肤色（`asian`）：日光通透参考 Zone VI（8-bit 亮度约 $145 \sim 168$），压低多余绿偏，保持 $R > G + 15$ 且 $G > B + 10$；
  - 深肤色（`dark_skin`）：保持深棕/黑肤色饱和与润泽（严禁强拉暗部发灰 Ashy），高光过渡呈暖琥珀色；
  - 白皙肤色（`caucasian`）：压平局部泛红斑块，过渡呈暖桃粉色，额头高光控在 `235` 以下保留真实毛孔质感。
- **逆光 / 大光比进阶**：若主体脸部欠曝而背景天空过亮、全局曲线无法兼顾时，生成羽化人像遮罩（macOS 可用 Vision `VNGeneratePersonSegmentationRequest`，跨平台可用 `rembg` / MediaPipe 分割加高斯羽化），对主体提亮校肤色、对背景压高光。

### 第 3 步：徕卡 3D Pop 梯度加权微反差与风格预设
- 微反差增益与局部 Scharr 梯度幅值成反比：
  $$\text{Gain}(x, y) = \text{MidToneMask}(x, y) \cdot \frac{1}{1 + (|\nabla L| / \sigma)^2}$$
  增强中灰平滑纹理的立体浮雕感，硬轮廓边缘自动衰减防白边（Halo）；黑位定在 RGB `2–6` 防止死黑断层，暗部与中灰可按需加极细微胶片颗粒。
- **6 套起点预设**（按现场光线自由微调，不强套单一滤镜）：
  `hasselblad_hncs`（默认自然真实色） | `leica_m_classic`（微光高反差） | `kodak_portra`（Portra 400 暖胶片） | `editorial_clean`（通透高调） | `leica_monochrom`（质感黑白） | `morandi_art`（克制低饱和）

## 2. 性能与交付红线

1. **高速滤波与查表**：连续单通道曲线合并为 256 阶 LUT 查表；保边平滑采用 $O(N)$ **Fast Guided Filter**，避免在大图上跑慢速 $O(N \cdot d^2)$ 双边滤波。
2. **多核批处理**：批量导出使用 `ProcessPoolExecutor(max_workers=max(1, os.cpu_count() - 2))`，保留相机原始文件名（如 `DSC06217.jpg`）并汇报单张处理耗时（ms/张）。
3. **1:1 前后对比图验收**：输出成品的同时生成 **1:1 局部/全图 Before vs After 左右拼接对比图**，必须亲眼查看核对肤色自然度、高光滚降、暗部噪点与裁切边缘无误后再交付。
