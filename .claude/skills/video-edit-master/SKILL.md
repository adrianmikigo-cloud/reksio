---
name: video-edit-master
description: >-
  Montaż i obróbka wideo z dźwiękiem: przycinanie klipów, rolki/Reels/Shorts/Vlog, dobór kadru pod format 9:16 i 16:9, płynne cięcia, przejścia, wyrównanie głośności i eksport. Używaj przy montażu filmów, rolek, przycinaniu wideo, poprawie koloru i dźwięku w klipach. Also matches: video editing, cut a clip, reels editing, vlog, montage, colour grade, loudness.
  Oryginalny opis źródłowy: 【被动触发·视频剪辑与声音处理】提及“剪辑”、“短视频”、“Reel”、“Vlog”、“视频处理”、“拟音”时激活。按平台适配画幅与原生帧率、硬件编码、HDR→Rec.709 映射、防切头裁切、4x 矢量角标与 `-14 LUFS` 响度标准。

---

# Video Edit Master — 视频剪辑、色彩映射与声音处理（被动触发）

> **触发属性：被动触发（Passive / Command-Triggered）**
> 收到“剪辑”、“短视频处理”、“Reels/Shorts/Vlog/横屏成片制作”或“拟音混音”任务时激活。主动完成探源、选镜、防切头构图、HDR 色彩映射、口播闪避混音与抽帧验收，不机械按文件名硬拼。

## 1. 画幅、帧率、色彩与声音规范（按片型适配，不写死单一规格）

- **画幅与无黑边**：按目标平台选择画幅——竖屏 Reels / Shorts / TikTok / 抖音用 **9:16 (`1080×1920`)**，横屏 YouTube / B站 / 纪录片保持 **16:9 (`1920×1080` 或 `3840×2160`)**；无论何种画幅均满屏无黑边。
- **遵循源片原生帧率**：先用 `ffprobe` 查看素材原生帧率（24 / 30 / 60fps），优先按主素材原生帧率导出；**不要把 24/30fps 素材强行插帧升到 60fps**（会产生重复帧卡顿），仅当源片本身为 60fps 或慢动作升格时输出 60fps。
- **跨平台编码与快起播**：
  - Apple Silicon（macOS）：`-c:v h264_videotoolbox -b:v 12M -pix_fmt yuv420p -movflags +faststart`（4K 提至 `25M–35M`；HEVC 用 `hevc_videotoolbox -tag:v hvc1`）；
  - 通用 CPU / Linux / Windows：`-c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart`（NVIDIA GPU 可用 `h264_nvenc`）。
- **手机 HDR（HLG / Dolby Vision）正确转 SDR Rec.709**：
  若 `ffprobe` 显示 `color_transfer=arib-std-b67` 或 `smpte2084`，严禁直接导出（会发灰或高光死白），先做色调映射再定标 Rec.709：
  ```bash
  -vf "...,tonemap=hable,colorspace=all=bt709:iall=bt2020:fast=1" -color_primaries bt709 -color_trc bt709 -colorspace bt709
  ```
- **声音处理（按片型分流）**：
  1. **纯动作 / 运动 / 旅行短片**：用“音乐节奏 + 真实动作拟音”，不硬加鸡汤旁白；风声与动作音效先过 `highpass=f=200` 滤除低频浑浊，去掉贴麦口水声与违和低频轰鸣。
  2. **口播 / Vlog / 访谈 / 活动回顾**：人声清晰优先，背景音乐通过 `sidechaincompress` 随人声自动闪避（Ducking），不让 BGM 盖过说话声。
  3. **响度标准**：社交媒体短片 **`-14 LUFS`**（±1 LUFS），真峰值 `<= -1.0 dBFS`。

## 2. 剪辑四步流程

### 第一步：素材探针、路径断言与初筛镜头
1. **源素材存在性与规格预检**：写任何长耗时渲染脚本前，先在脚本开头对全部输入视频、独立分轨音频、BGM 与字体路径执行 `assert os.path.exists(p)`（防跑完长片在片尾爆 `No such file`），并用 `ffprobe` 批量获取时长、分辨率、帧率、关键帧间隔与色彩空间（SDR vs HDR）。
2. 剔除失焦、出戏表情、无效准备动作与重复废镜，将高冲击力或信息核心镜头放在开场前 2 秒抓住注意力；会议录屏需按缩放倍率算清原生黑框名牌的实际像素高度（如 540p 放大 2x 后名牌高度翻倍至 `56px`），彻底裁净零残留。

### 第二步：节奏控制与防抖检查
1. **保留铺垫自然节奏**：过渡与叙事铺垫保持自然速度，慢动作（Slow-Mo）或变速（Speed Ramp）只用在真正的高潮卡点处。
2. **检查防抖副作用**：使用 `vidstabdetect` / `vidstabtransform` 防抖后必须抽帧对比前后效果；若出现果冻扭曲或更晃，立刻回退原片配合轻微裁切。

### 第三步：智能防切头裁切与混音
横屏转竖屏时，**先抽帧确认主体水平位置**（人物偏左/偏右时计算实际 `crop_x` 偏移，必要时用 OpenCV / Vision 检测人脸框定中心，严禁机械居中把人物切掉半边脸）：
```bash
# 按主体中心 offset_x 裁切至 9:16 满屏无黑边（仅当横转竖需要裁切时）
ffmpeg -y -i input.mp4 -vf "scale=w=-2:h=1920,crop=1080:1920:<offset_x>:0" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart output_cut.mp4

# 动作拟音高通 (>=200Hz) + EBU R128 响度标准化
ffmpeg -y -i raw_audio.wav -af "highpass=f=200,loudnorm=I=-14:TP=-1.0:LRA=11" master_audio.wav

# 口播 + BGM 自动闪避混音（人声轨 [0:a] 触发压缩 BGM 轨 [1:a]）
ffmpeg -y -i voice.wav -i bgm.mp3 \
  -filter_complex "[1:a]volume=0.35[bg];[bg][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=250[ducked];[0:a][ducked]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11" \
  mixed_audio.wav
```

### 第四步：UI 浮层角标、字幕同步、封面纪实边界与验收
1. **角标/信息卡强制 `4x` 超采样矢量绘制**：视频叠加的卡片、链接弹窗、LOGO 角标一律在 **`4x` 分辨率画布上用纯矢量曲线或高分透明 PNG 绘制后再 `LANCZOS` 缩回 `1x`**，严禁直接裁切低清截图贴进视频（会产生锯齿虚边与白底色差）；全量渲染前必须先导出 1 张 **`1:1` 局部放大图**肉眼过目。
2. **干声先剪定、烧录字幕与音频字词同步**：
   - 配合 [`podcast-audio-master`](../podcast-audio-master/SKILL.md) 先在纯干声层完成口癖精剪并过耳核验，最后再铺连续 BGM；
   - **删词必刷字幕文本**：二次剪掉口播中的 `"and / like"` 或整句废话时，不仅要重算 `.srt` 时间戳，**必须从无字幕干净片底重新烧录对应时间段的画面字幕并同步删掉被剪字词**，严禁画面字幕还留着音频里已删掉的词。
3. **真人访谈/Vlog 封面禁擅自 AI 换景加假道具**：模仿参考封面风格时，默认 **100% 采用原片真实人物帧**，只通过构图位置、曝光反差压暗、过渡与大字排版还原视觉冲击力；未经用户明确要求，严禁调用生图模型把真人换进假演播室或无中生有添加麦克风等道具。
4. **片尾卡点与全面验收**：片尾收束或卡在人声起唱前停拍时，单独导出片尾音频亲耳听检确认零歌词渗入；交付前跑 `ffprobe`（核对音画时长差 $|\Delta t| < 0.04\text{s}$ 与 `PTS` 零跳帧）、`ebur128` 响度检查及 `4x2` 跨时间轴抽帧核验。
