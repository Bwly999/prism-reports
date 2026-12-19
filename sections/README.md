# Prism 报告设计组件

[在线浏览](https://bwly999.github.io/prism-reports/sections/) · [下载 HTML 与 PNG](https://bwly999.github.io/prism-reports/sections/Prism-sections.zip)

同一组数据，六种视觉风格。解压后打开 `index.html` 浏览。每种风格包含一份报告首屏、一份核心指标、一份前后对比，另附由三部分重新排版的一图流 HTML 和 1350 像素宽的 PNG。独立 HTML 已内嵌所需素材，不依赖网络或脚本。宋体和中文黑体随设备字体而变化。

| 文件标记 | 风格 | 适合展示 |
| --- | --- | --- |
| silver | 银色扭带 | 单个成果、指标概览、延迟变化 |
| glass | 八层折光 | 产品技术亮点、实验条件、分位数曲线 |
| journal | 实验手记 | 专业简报、精确数表、箱线图 |
| press | 逐条观察 | 受影响样本、漏检分布、配对结果 |
| grid | 黑黄构成 | 降幅、醒目数字、同比例条形图 |
| ink | 山间留白 | 技术随笔、分区数量、候选集面积对比 |

实验来自 [Prism 原始数据](https://github.com/Bwly999/prism-reports/blob/main/data/raw.csv)。合成向量，单线程 CPU，主结果使用 10 万条向量、480 次配对查询。全量扫描作为基线，分区检索选择 64 个分区中最近的 8 个。召回率统计 4,800 条目标近邻，受影响比例统计 480 次查询。多规模趋势使用全部 20 档结果。百分比使用未舍入值计算。例图中的扭带和山景为装饰，玻璃层数对应选择的分区数。

从仓库根目录执行 `python sections/build.py` 构建网页。运行 `python sections/render.py` 生成 PNG、测试记录和下载包，依赖 Playwright、系统 Chromium、中文字体与 ImageMagick。两张三维插图已经随仓库提供。需要重新渲染时，使用 Blender 4.3 执行 `blender -b -t 4 -P sections/sculptures.py -- final silver`，第二张将 silver 改为 glass。将输出 PNG 编码成宽 1250 像素的同名 WebP，放至 sections 目录。
