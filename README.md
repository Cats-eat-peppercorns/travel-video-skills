# 旅行剪辑与小米长实况 · Travel Video Skills

把一天的旅行剪成一部片子，也可以把最喜欢的几个瞬间，做成一组能左右翻看的动态照片。

![原创动态示例。沿海电车驶过道口，树影间飘下落叶，河岸上空依次升起烟花。](docs/trip.webp)

**[下载两套技能](https://github.com/Cats-eat-peppercorns/travel-video-skills/releases/latest/download/travel-video-skills.zip)**　·　[下载三张长实况 JPG](https://github.com/Cats-eat-peppercorns/travel-video-skills/releases/latest/download/motion-photos.zip)　·　[下载三段原始 MP4](https://github.com/Cats-eat-peppercorns/travel-video-skills/releases/latest/download/demo-clips.zip)

上面三幕由 [Pillow 示例程序](examples/draw_trip.py) 绘制，每幕 4 秒。网页用 WebP 循环展示，手机端请下载长实况 ZIP。下载包里的每张 JPG 都包含一张静态封面和一段完整的无声 MP4。

## 选一套开始

| 你手上有什么 | 用哪个技能 | 能做什么 |
| --- | --- | --- |
| 一堆旅行视频、照片和朋友的聊天 | [travel-video-edit](skills/travel-video-edit/SKILL.md) | 整理素材、选镜、精剪、配乐与字幕、封面、复核成片 |
| 几段已经剪好的短片 | [xiaomi-motion-photo](skills/xiaomi-motion-photo/SKILL.md) | 自选封面，每段封装成一张长实况 JPG，按顺序打包 |
| 实景照片和对应的人物动作片段 | [合成指南](skills/xiaomi-motion-photo/references/composite.md) | 试抠透明人物，校正身高、遮挡、发丝和光线，合成后再封装 |

两套技能可以分开用。**选镜、剪辑和合成**由能访问素材、运行本地工具的 AI 按指南完成。**素材清单、拼图、解码检查、初步抠像和实况封装**有可单独运行的 Python 脚本。

## 在 Codex 里使用

下载并解压技能包，把其中的 `travel-video-edit` 和 `xiaomi-motion-photo` 两个目录放进项目的 `.agents/skills/`。想在多个项目中使用，可以放到用户目录 `~/.agents/skills/`。保留每套技能中的 `SKILL.md`、`references`、`agents` 和 `scripts`。详见 [Codex Skills 文档](https://developers.openai.com/codex/skills/)。

打开项目后可以直接发下面的提示词。把示例目录替换为自己的素材路径。

### 把朋友间的故事留下来

> 用 $travel-video-edit 看一下「旅行原片」。保留朋友找路和互相吐槽的完整对话，删掉重复乘车和等餐。先出一版 16∶9 横屏审片稿，等我确认剪辑再精校字幕。不要改原文件。

### 让同一个动作从动画接进实景

> 用 $travel-video-edit 剪一段鸭川风格的巡礼。用我提供的动画，牵手时让人物动作接着走，只把身后的桥换成我拍的桥。偶尔插一张我拍成的照片。片尾跟音乐轮切，把沿途的印章依次收成星星，再出片名。

[鸭川式分镜和合成](skills/travel-video-edit/references/river-cut.md) · [卡点轮切与片尾时间表](skills/travel-video-edit/references/rhythm-ed.md) · [落点换算脚本](skills/travel-video-edit/scripts/cue_frames.py)

### 让巡礼照动起来

> 用 $travel-video-edit 和 $xiaomi-motion-photo 对齐我提供的实拍和人物动作片段。先让手里的剧照清晰，放下卡片后把焦点交给实景。人物转身时注意扶手遮挡和头发边缘。先给我看一个镜头，再做整组。

### 做成手机相册里的长实况

> 用 $xiaomi-motion-photo 把「精选短片」按文件编号各做成一张实况。保留完整动作，封面避开眨眼和转场。原片留声，实况去声。把成品 JPG 打包，再检查每一张里能不能取出完整视频。

## 在本地复现上面的三张实况

准备 Python 3.10+ 和 [FFmpeg](https://ffmpeg.org/download.html) 6+，示例使用带 libx264 的构建。以下命令从仓库根目录运行。建议使用独立 Python 环境。

```bash
python -m pip install -r requirements.txt
ffmpeg -version
python examples/draw_trip.py --out demo
python skills/xiaomi-motion-photo/scripts/motion.py demo/01_coast.mp4 demo/02_garden.mp4 demo/03_river.mp4 --frames 15,42,12 --out output
```

不用生成演示画面时，可将上方的 MP4 压缩包解压到 `demo/`，直接执行最后一条命令。找不到 FFmpeg 时，给两个脚本分别加上 `--ffmpeg "实际路径"`。

| 文件 | 选作封面的瞬间 |
| --- | --- |
| `MVIMG_01_coast.jpg` | 第 15 帧，电车从右边入画，海面还看得见 |
| `MVIMG_02_garden.jpg` | 第 42 帧，落叶掠过石阶 |
| `MVIMG_03_river.jpg` | 第 12 帧，烟花在河面上方绽开 |

文件会放进 `output/`，同时生成 `output.zip`。**帧号从 0 开始**，每段视频对应一个帧号。换成自己的视频时可以省略 `--frames`，默认取中间帧。再次运行请更换输出目录名，避免覆盖已有结果。

### 脚本还可以单独做什么

```bash
# 生成素材清单。报告放在素材目录外，使用新的文件名。
python skills/travel-video-edit/scripts/audit.py demo inventory.md

# 快速核对实况封面的构图和顺序
python skills/travel-video-edit/scripts/preview.py output/MVIMG_01_coast.jpg output/MVIMG_02_garden.jpg output/MVIMG_03_river.jpg --out covers.jpg

# 检查带有音轨的成片，下面的文件名换成你的成片
python skills/travel-video-edit/scripts/audit.py final-with-audio.mp4 review.md
```

[人物试抠](skills/xiaomi-motion-photo/scripts/matte.py) 另需 `python -m pip install -r requirements-matte.txt` 和兼容的 ONNX 分割模型。模型输入输出规格和取景框示例见[合成指南](skills/xiaomi-motion-photo/references/composite.md)。封装现成 MP4 不需要模型。

## 手机只显示静图时

1. 用文件方式传输 ZIP，在手机解压到相册能扫描的目录，如 `DCIM/Camera`。聊天软件压图、修图另存或清除元数据可能丢掉内嵌视频。
2. 先在系统相册查看动态标识和动作，再在手机端选择多张照片，检查发布预览能否逐页播放。电脑看图软件可能只显示静态封面。
3. 如果系统相册能动、发布预览不动，先检查发布入口和应用版本。设备和平台对长实况的支持有差异。请保留原始 MP4。

[封装脚本](skills/xiaomi-motion-photo/scripts/motion.py) 写入 EXIF 与 XMP 标记，校验内嵌视频的长度、封面时刻和数据，调用 FFmpeg 解码并检查 ZIP。文件校验无法替代真机预览。可参考 [Android Motion Photo 格式](https://developer.android.com/media/platform/motion-photo-format) 和 [小米动态照片说明](https://dev.mi.com/xiaomihyperos/documentation/detail?pId=2000)。

## 许可证

代码、技能文档及自绘演示素材采用 [MIT 许可证](LICENSE)。仓库不附带私人旅行原片、第三方动画、音乐、模型权重或 FFmpeg 程序。请使用自己有权处理和发布的素材。
