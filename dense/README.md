# Prism Dense 高密报告

[独立入口](https://bwly999.github.io/prism-reports/dense/) · [五套离线模板](https://bwly999.github.io/prism-reports/dense/Prism-Dense.zip) · [经典版](https://bwly999.github.io/prism-reports/)

五份报告使用同一批合成向量检索实验，分别从变更验收、问题定位、实验设计、配对分析和技术选型出发。PR 编号、故障编号和验收阈值为演示设定。原始数据来自单线程 CPU 内存检索，未接入任何生产系统。

| 场景 | 网页 | 长图 | 读图重点 |
| --- | --- | --- | --- |
| PR 报告 | [网页](https://bwly999.github.io/prism-reports/dense/#pr) | [一图流](https://bwly999.github.io/prism-reports/dense/#pr/poster) | 48 个刻度代表最多允许漏掉的 48 条结果，实际用了 46 条。 |
| 问题分析 | [网页](https://bwly999.github.io/prism-reports/dense/#issue) | [一图流](https://bwly999.github.io/prism-reports/dense/#issue/poster) | 先看 480 格分布，再看 #003 的前十名如何在分区筛选时被分流。 |
| 实验报告 | [网页](https://bwly999.github.io/prism-reports/dense/#lab) | [一图流](https://bwly999.github.io/prism-reports/dense/#lab/poster) | 拖动曲线下方的滑块，两张图、样本筛选和对照表跟随同一档规模。 |
| 前后对比 | [网页](https://bwly999.github.io/prism-reports/dense/#compare) | [一图流](https://bwly999.github.io/prism-reports/dense/#compare/poster) | 哑铃图比较分位点。散点图逐次配对，虚线上方两次查询确实更慢。 |
| 技术分析 | [网页](https://bwly999.github.io/prism-reports/dense/#tech) | [一图流](https://bwly999.github.io/prism-reports/dense/#tech/poster) | 改变搜索范围时，左图看单个查询，右侧看整批结果。 |

解压后打开 `index.html`，或直接取用任一套文件。`pr.html` 是可独立打开的报告，`pr-paper.html` 是单独编排的长图源文件，`pr.png` 为三倍分辨率成图。其他场景使用表中链接的键名。网页允许临时筛选、复核和试算，下载文件和长图均使用示例的默认数据视图。经典版链接需要联网。

## 阅读密度

将每份长图渲染后，统计画布内的可见非空白字符，包括标题、表头、数字和图例。按相同显示宽度折算长度，再用字符数倍数除以长度倍数，估算等高屏幕内的字符量。用作排版比较时，还需结合实图判断图表的作用与可读性。字符数不能直接衡量信息价值、阅读时间或理解度。

| 一图流 | 经典版字符 | 高密版字符 | 字符数倍数 | 等宽长度倍数 |
| --- | ---: | ---: | ---: | ---: |
| PR 报告 | 289 | 986 | 3.41 | 2.19 |
| 问题分析 | 322 | 994 | 3.09 | 2.34 |
| 实验报告 | 379 | 1,305 | 3.44 | 2.20 |
| 前后对比 | 289 | 1,137 | 3.93 | 2.43 |
| 技术分析 | 310 | 1,065 | 3.44 | 2.02 |

## 依据与复核

- [9,600 对原始计时](../data/raw.csv) 和 [分区、排名与参数扫描](../data/bench.json) 来自 [实验脚本](../data/benchmark.py)。[经典版验证记录](../验证记录.md) 说明主实验与参数扫描的区别。上方小趋势图按数据规模从小到大排列。
- 延迟用纳秒原值计算，展示时换算为毫秒。配对比较保留查询编号。降幅区间在每档内成对重抽样 3,000 次，使用随机种子 247，与图表库统计图一致。95% 区间只描述给定样本内的波动。
- [本地记录](../checks/dense.json) 包含 18 种视口、320 组筛选、10 档技术参数、各图尺寸和文件摘要。[公网记录](../checks/dense-live.json) 核对独立路径、线上下载与经典版首页。浏览器测试使用 Chromium 和本地中文字体，未覆盖真机 Safari。
- [PR 封面](sculpt.py) 使用 Blender 按实测 P95 走势生成，属于示意图。问题分析与实验报告沿用图表库的分区阵列和环形数据雕塑。准确读数以带坐标的图和表格为准。

在仓库根目录运行 `python dense/render.py`，生成 `build/dense/` 以及预览图。需要 Python、NumPy、Playwright、Pillow、系统 Chromium、ImageMagick 和中文字体。若已运行经典版的 `python test.py`，会一并统计经典版长图作为对照。发布后运行 `python dense/verify.py` 复核公网文件。
