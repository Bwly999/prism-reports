# Prism Charts · 图表设计库

[在线浏览 16 幅作品](https://bwly999.github.io/prism-reports/charts/)　·　[下载离线合集](https://bwly999.github.io/prism-reports/charts/Prism-Charts.zip)　·　[原始观测与案例](https://github.com/Bwly999/prism-reports/tree/main/data)

解压后打开 `index.html`。点进作品，用左右方向键翻页，Esc 返回。每幅作品提供一份自适应 HTML、横竖两种构图的 SVG 和两张 PNG。宽度不超过 680 像素时，单篇 HTML 自动切换到竖版。PNG 宽度分别为 2160 与 1360 像素。中文依赖本机字体，需要保留原始字形时可以直接使用 PNG。

## 读图

| 系列 | 画面如何承载信息 |
| --- | --- |
| [技术原理](https://bwly999.github.io/prism-reports/charts/#tech) | 从光学模组的轴向拆解，到分区检索的空间选择、缓存的逐层访问和十条结果的去向。爆炸图和缓存图用于解释结构，间距和方块数量没有实际量纲。 |
| [数据艺术](https://bwly999.github.io/prism-reports/charts/#art) | 用叶片长度、漏检点、曲面高度、粒子位置与丝线展开宽度分别表现不同的量。详情页给出了每幅作品的读法。 |
| [趋势变化](https://bwly999.github.io/prism-reports/charts/#trend) | 在故障曲线上保留事件前后的时间顺序。在召回率曲线上标明局部放大使用的第二组刻度。 |
| [实验统计](https://bwly999.github.io/prism-reports/charts/#stats) | 以对数刻度展示耗时分布、核密度和每次查询。配对重抽样估计 P95 降幅的百分位区间，固定随机种子 247，每档抽取 3,000 次。区间只反映样本内的不确定性。 |
| [前后对比](https://bwly999.github.io/prism-reports/charts/#compare) | 哑铃图看差值，斜率图看名次，瀑布图看一笔金额经过增减后还有多少。 |

## 数据艺术的五种映射

- **风的切片**。在 10 万条合成向量的实验中，按查询顺序每四次计时取一个中位数。把以毫秒为单位的中位数记为 m，叶片的径向半轴为 `1.19 + 0.87 × (m − 0.68)`。颜色提示先后，褶皱与旋转用于塑形。
- **召回率的另一面**。480 次查询各有十个目标。4,800 个位置中找回 4,754 个，缺失 46 个，分布在 40 次查询中。环上的长线帮助定位漏检。
- **延迟地貌**。每档全量检索的 480 次计时计算出 P50 至 P99 的 50 个分位数。20 档规模共得到 1,000 个曲面采样点。
- **微粒潮汐**。每个点对应一次分区检索。横向位置表示耗时，纵向分散程度由局部密度决定。20 档合计 9,600 次。
- **时间的织纹**。每束十根线，束的右端展开宽度随该档 P95 耗时变化。弯曲路径是装饰，不表示随时间变化的测量。

## 来源与复现

在 [代码仓库](https://github.com/Bwly999/prism-reports) 内，向量检索的配对计时来自 `data/raw.csv`，分区选择与路径来自 `data/bench.json` 的查询 #003。缓存回放、故障模拟和按假设单价计算的账单来自 `data/cases.json`。这些案例用于版式和读图演示。

从仓库根目录执行 `python charts/render.py`，生成 `build/charts/`、五组预览图和 `checks/charts.json`。需要 NumPy、Playwright、Chromium、ImageMagick 及中文字体。单篇 HTML 内嵌全部图形，SVG 中的三维渲染为内嵌 WebP，文字和引线仍然是矢量元素。

仓库中已保留渲染好的三维素材。若要修改模型，用 Blender 重新渲染后再构建。下面的命令会覆盖这三张素材。

```sh
for name in plume optical matrix
do
  blender -b -t 4 -P charts/studio.py -- final "$name"
  convert "checks/charts/$name.png" -quality 96 "charts/$name.webp"
done
python charts/render.py
```
