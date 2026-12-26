# 天外来物 · 北京鸟巢
**Joker Xue · Extraterrestrial**　/　2024.07.14　/　舞台预演 V5

[十分钟版](https://github.com/srwang0506/Joker-Xue-Extraterrestrial/releases/download/v5.0.0/Extraterrestrial-V5-10min.mp4)　·　[36 秒预览](https://github.com/srwang0506/Joker-Xue-Extraterrestrial/releases/download/v5.0.0/Extraterrestrial-V5-36s.mp4)　·　[Blender 工程](https://github.com/srwang0506/Joker-Xue-Extraterrestrial/releases/download/v5.0.0/Extraterrestrial-Stage-V5.blend)　·　[全部附件](https://github.com/srwang0506/Joker-Xue-Extraterrestrial/releases/tag/v5.0.0)

![飞船出舱，Blender 静帧](Blender/飞船校准/实渲/出舱.png)

## 看成片

十分钟版以 1920 × 1080、24 fps 输出，覆盖 55 个节目段、671 条调度和 143 个镜头。按章节跳转可直达《天外来物》、组曲、返场及谢幕。作品为无人物、无声的舞美预演。仓库为私有，下载时请先登录有权限的 GitHub 账号。

| 成片位置 | 画面 |
| --- | --- |
| 00:17 | 舱底接驳井与滑门 |
| 00:24 | 吊盘显露，切到主看台 |
| 00:33 | 翼屏转动，露出灯列 |
| 03:58 | 《认真的雪》与旋转木马 |
| 06:18 | 乐队区、鼓组与钢琴 |
| 09:26 | 返航、金雨与谢幕 |

详见[章节表](剪辑V5/十分钟版章节表.tsv)、[摄影与合成](剪辑V5/README.md)和[全场灯光表](全场灯光表.tsv)。视频从 V5 导出运动和分屏数据，在实时三维引擎中渲染。本文配图为 Blender 静帧。视频简化了部分材质、灯雾、场馆和细小结构。

## 打开 Blender 中控

下载仓库并解压，或克隆仓库。将发布附件 `Extraterrestrial-Stage-V5.blend` 放到 `Blender/天外来物_飞船校准版.blend`。在 macOS 下双击 [打开飞船中控.command](Blender/打开飞船中控.command)。推荐使用 Blender 5.0.1。已安装并登录 GitHub CLI 时，也可在仓库根目录运行以下命令。

```sh
python3 下载附件.py blend
zsh Blender/打开飞船中控.command
```

省略 `blend` 会下载全部三个附件。使用 `python3 下载附件.py --verify-only` 对照 [SHA256SUMS](SHA256SUMS) 检查文件。未使用 CLI 时，可将三个英文原名附件放在同一个目录后运行 `python3 下载附件.py --from-dir 目录路径`。

三维视图中按 N，选「舞台 → 飞船与七机位对照 → 灯光预览」。用 G01 至 G07 看不同角度。可逐帧切换，手动控制舱门、吊盘和翼屏。退出手动状态时点「恢复节目跟随」。[操作说明](Blender/飞船校准/使用说明.txt)和[从源码重建](从源码重建.md)包含其他平台的入口。

| 舱底视角 | 谢幕 |
| --- | --- |
| ![机腹](Blender/飞船校准/实渲/仰视.png) | ![金雨](Blender/飞船校准/实渲/金雨.png) |

## 还原范围

北京场的时间顺序以 7 月 14 日为主，结合多场次观众视角，重点细化开场、首曲、换场和尾声。现场记录不连续，54 处开场取点之间的运动使用曲线拟合。六片滑门、灯箱角度和暗场回收属于机械推演。屏幕内容经重绘，未使用官方原始放映文件或现场音轨。项目为个人研究与预演，未获官方认证。

- [七机位与时间依据](Blender/飞船校准/参考/新机位/现场核对.md)　·　[工程记录](Blender/飞船校准/工程记录.md)　·　[曲目依据](资料/节目与时长依据.md)
- [早期网页控制台](天外来物中控台.html)可下载后离线查看，保留独立的初版舞台。最新版结构以 Blender 工程为准。
