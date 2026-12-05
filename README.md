# 大冰的小屋 · 直播唱歌切片

**标签　#大冰的小屋　#直播切片　#现场弹唱　#歌词字幕**

给一段唱歌直播录像，选出连贯的演唱片段，保留同期人声、乐器和画面。可加歌词字幕，生成可编辑的剪映草稿。

## 在 WorkBuddy 中使用

从 [GitHub Releases](https://github.com/chengmingx6-creator/dabing-live-song-clips/releases/latest) 下载 WorkBuddy ZIP。在 WorkBuddy 的「技能 → 添加技能 → 上传技能」选择该文件。安装后可以这样说：

> 用大冰的小屋直播唱歌切片，把这段弹唱剪到一分钟内。选第一次副歌，加白字淡入歌词，保留吉他尾奏。

## 五种歌词样式

| 样式 | 演唱画面上的效果 |
| --- | --- |
| 白字淡入 | 暖白斜字带引号，随乐句淡入淡出 |
| 留白宋体 | 有字距的宋体，可配小字英文 |
| 暖双色手写 | 奶油黄手写字配浅粉偏移，可配闪动爱心 |
| 红白叠字 | 暗红毛笔底字叠白字，按短词落字 |
| 指针滚动歌词 | 新句随小三角上移、放大，已唱的句子缩小变淡 |

## 本机环境

制作脚本面向 macOS。视频处理使用 Python 3、Pillow、FFmpeg 和 FFprobe；原生剪映草稿还使用本机剪映专业版、Swift 工具链、fontTools 和可读的本机草稿模板。先对照现场原声核实歌词与入点，从草稿导出正式成片。

[剪辑流程](SKILL.md) · [选段](references/opening.md) · [字幕](references/subtitles.md) · [导出](references/export.md) · [剪映草稿](references/jianying.md)
