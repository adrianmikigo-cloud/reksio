---
name: podcast-audio-master
description: >-
  Mastering i czyszczenie audio mowy: podcasty, wywiady, lektor, usuwanie szumu i trzasków, przycinanie długich pauz i jąkania, wyrównanie głośności do publikacji. Używaj przy obróbce nagrań głosowych, podcastu, lektora do rolek i czyszczeniu dźwięku. Also matches: podcast mastering, voice cleanup, dialogue editing, noise reduction, LUFS loudness.
  Oryginalny opis źródłowy: 【被动触发·播客与口播音频母带精修】提及“播客”、“口播”、“演讲录音”、“人声降噪”、“剪掉停顿”、“剪口癖”时激活。含按声源自适应 EQ、DeepFilterNet3 降噪、160ms 换气保留停顿压缩、80–120ms 弱尾音保护垫、切点串联听检与双遍 `-16 LUFS`。

---

# Podcast Audio Master — 播客、访谈与口播音频精修（被动触发）

> **触发属性：被动触发（Passive / Command-Triggered）**
> 处理播客对谈、演讲录音、课程录屏、访谈干声降噪或口癖/长停顿精剪时激活。核心原则：**按声源调音、保留自然气口、严防切丢英语/汉语弱尾音**。

## 1. 处理原则：“按声源调音，去闷留气口”

严禁使用一刀切的 FFmpeg `silenceremove`（会切碎字头和自然抽气声产生机械掐脖子感），也不要把同一组 EQ 硬套在所有麦克风和声线上。

### 第一步：先听诊声源，再选降噪与 EQ 策略
先用 `ffprobe` + `ebur128` 与短段频谱能量查看录音环境与声线：
- **场景 A：大房间 / 会议室远讲人声**：
  1. 高通 `highpass=f=70:w=0.707` 滤掉空调轰鸣与桌面碰撞；
  2. 轻度稳态降噪 `afftdn=nf=-24:tn=1` 压平底噪；
  3. 减法 `420Hz -2.5dB` 去纸盒闷声 + 加法 `200Hz +2.0dB` 补厚度 + `3.2kHz +2.4dB` 提清晰度；
  4. `speechnorm` 拉平动态 + `deesser` 控齿音 + 轻度高频激励（`aexciter=freq=6500`）。
- **场景 B：近讲动圈播客（如 Shure SM7B）或清晰棚录**：
  近讲本身低频已厚重，**降低 `200Hz` 提升并关闭高频激励器**，防低频轰头与齿音发毛。
- **场景 C：高音域或偏亮声线**：
  高通升至 `90Hz` 净底，收紧 `200Hz` 与 `3.2kHz` 增益幅度，避免尖刺或浑浊。
- **强非稳态噪音进阶（翻纸、车流、风扇杂音）**：
  当 `afftdn` 压不住或产生金属水声时，改用开源 **`DeepFilterNet3`**（`deep-filter -D --atten-lim-db 18`），`18 dB` 衰减上限既能压掉杂音又保留自然房混底色，不会听起来像真空死寂。

### 第二步：保留换气声的长停顿缩短与口癖精剪红线
- **长空白自然压缩**：根据全片 `P20/P60` 能量分位数动态计算静音门限，`<250ms` 正常字间停顿绝不碰；仅把 `>=0.8s` 的翻页/思考长空白缩短到 `0.5s`（叙事段落可放宽到 `1.2s -> 0.7s`）；**每个切点前后强制保留 `160ms` 换气缓冲 + `25ms` 等功率余弦交叉淡化（Cosine Crossfade）**，消除拼接爆音。
- **手工/脚本逐刀剪口癖（`uh / um / and / like / 那个 / 然后`）三条铁律**：
  1. **严禁单靠 `-40 dB` RMS 能量谷底贴词下刀**：英语弱读词尾与清辅音/边音（如 `university` 的 `-ty`、`chill` 的 `-ll`、词尾 `-s / -k / -t`）能量本身就在 `-42 ~ -52 dB`，贴谷底硬切必丢尾音。前词词尾后必须留出 **`80–120ms` 弱尾音保护垫**；紧贴词尾的吸气改用 **`-28 dB` 余弦包络平滑压低（Audio-Only De-Breath）**，绝不硬删帧伤正词。
  2. **句间保留自然呼吸感**：删掉句首 `"and uh"` 后，前后两句之间至少保留 **`140–180ms` 底噪缓冲**，避免两句话零间隔相撞；与前后单词连读黏连的 `"like"` 宁可保留，不硬切破坏元音连贯。
  3. **纯干声层先剪完、最后再铺 BGM**：所有气口与口癖必须在 **Pre-BGM 纯人声干轨**上剪定，再铺入连续完整的背景音乐，严禁在混好 BGM 的成片音轨上抽帧硬切。

### 第三步：Two-Pass 响度标准与输出规格
- 播客 / 演讲 / 访谈分发标准：**`-16.0 LUFS`**，真峰值上限 **`-1.5 dBTP`**（48kHz，使用 FFmpeg 双遍 `loudnorm` 精确校准，导出后用 `ebur128` 回读实测值）；
- 网页/播客分发用 `.mp3`（`192k`）或 `.m4a`（`AAC`）；交下游视频剪辑时输出无损 `.wav` / `.flac`。

## 2. 常用 FFmpeg 实操参考

```bash
# 1. 双遍响度校准（第一遍测参数，第二遍 linear=true 精确校准至 -16 LUFS）
ffmpeg -i input.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null -

# 2. 导出后用 ebur128 回读核验真实响度与真峰值
ffmpeg -i mastered.mp3 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 15

# 3. 多刀口癖精剪后，抽出每处切点前后各 1.0s 拼成串联听检带（Audit Reel）
# 例：对 00:25.4、04:18.2、12:53.1 三处切点快速生成串联音频供逐刀真听
ffmpeg -y -i edited_voice.wav \
  -filter_complex "[0:a]atrim=24.4:26.4,asetpts=PTS-STARTPTS[c0];[0:a]atrim=257.2:259.2,asetpts=PTS-STARTPTS[c1];[0:a]atrim=772.1:774.1,asetpts=PTS-STARTPTS[c2];[c0][c1][c2]concat=n=3:v=0:a=1[out]" \
  -map "[out]" /tmp/cuts_audit_reel.mp3
```

## 3. 交付前硬核验

1. 核对**原始时长 vs 处理后时长**、缩短停顿次数以及 `ebur128` 实测响度（LUFS）与真峰值（dBTP）；
2. **多刀精剪强制串联过耳（Audit Reel）**：凡单次任务执行 `>= 3` 处口癖剪辑，合成全片前必须导出全部切点的串联听检带并逐刀亲耳听完，确认零丢尾音、零爆音、零底乐跳拍后再交付。
