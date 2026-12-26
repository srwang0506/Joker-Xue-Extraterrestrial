# 北京场 · 十分钟剪辑

这一版把原场 2 小时 51 分 19 秒剪成 10 分钟，在 24 fps 时间线上保留全部 55 个章节。[章节表](十分钟版章节表.tsv)中的时码末两位为帧数，从 00 到 23。第一个视频帧为 0，出点帧不计入本段。实际成片使用 31 个视角，共 143 个镜头。第二个文件为从完整成片中截取 16 个片段拼接的 36 秒短版。

| 00:28 出舱 | 04:04 木马 | 09:30 返航 |
| --- | --- | --- |
| ![出舱](剧照/出舱.jpg) | ![木马](剧照/木马.jpg) | ![返航](剧照/金雨.jpg) |

三张图片截自十分钟版成片。

## 制作方法

- [timeline.py](timeline.py) 读取 Blender 工程，逐个输出帧求值。展开时以 24 fps 为源帧率，开舱段降低压缩倍率，串场段加速。运动、颜色、舷幕、八组灯箱、开口和分屏选择分别取样。导出包含 59 块主屏、翼屏和折页的坐标及四套 UV 数据。
- [flight.mjs](flight.mjs)、[wings.mjs](wings.mjs) 和 [roof.mjs](roof.mjs) 负责实时几何、投影、舱门与看台。[engine.py](engine.py) 读取项目的基础 WebGL 引擎，按 V5 的机械尺寸调整舞台和灯位。运动使用三维几何，镜头在场景中移动。与 Blender Cycles 静帧相比，雾、反射、五金件与座席有所简化。
- [movie.mjs](movie.mjs) 按选定的剪辑点移镜、切镜、切换标题。[capture.cjs](capture.cjs) 使用 Chrome 和 WebCodecs 生成 H.264 片段。[assemble.py](assemble.py) 用 FFmpeg 以视频流复制方式合并，写入章节，并检查帧时间和画面尺寸。

## 从保存的 V5 工程重新输出

准备 Blender 5.0.1、Python 3、Node 20、桌面 Chrome 和带 libx264 的 FFmpeg 7.1。macOS 的实际测试使用 Apple M4。可以设置环境变量 CHROME 和 FF 指定可执行文件。默认中文字体为系统的苹方。请先将发布的 Blender 附件放进项目的 Blender 目录并按主说明命名。

在本目录运行以下命令。将第一行的路径替换为本机的 Blender 程序路径也可以。

```sh
/Applications/Blender.app/Contents/MacOS/Blender --disable-autoexec -b ../Blender/天外来物_飞船校准版.blend --python-exit-code 1 -P timeline.py
npm install
python3 engine.py
node build.cjs
node capture.cjs --proof
node capture.cjs
python3 qa_frames.py
python3 assemble.py
python3 highlights.py
python3 qa_frames.py --master
```

预览和中间片段存放在本目录的 build 内。输出的两个 MP4 在仓库顶层，已存在同名成片时会停止。分章编码中断后可重新运行捕获命令。更改镜头或材质后先把旧 build 移到别处，再从第一行开始。可选择只运行 `python3 assemble.py --verify` 校验已下载的十分钟版，此时需要先运行第一行生成章节文件。

所有画面均为无人舞台预演，不含原演出视频、表演者或声音。机位和机构运动按有限时点拟合。字标、屏幕内容及装置开合有重绘与推测，压缩时间后动态灯光也作了平滑处理。
