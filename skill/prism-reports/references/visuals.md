# 选型与组合

先找最重要的证据关系，再选主图。以下路径以 Skill 根目录为起点。所有示例都含演示内容，改稿必须重算数据并重绘几何形状、标签、图例和无障碍描述。设计参考不代表实际业务结论。

## 组件库

每个风格都有 `references/sections/hero-风格.html`、`metrics-风格.html`、`compare-风格.html` 三个独立组件。同目录的 `poster-风格.html` 展示三部分如何变成手机长图。替换文件名中的“风格”为下表键名。先选一个最有用的组件，整篇模板已经合适时可保持原布局。

| 风格 | 主要证据与适用场景 | 网页重点 | 一图流取舍 |
| --- | --- | --- | --- |
| silver 银色扭带 | PR 的单项成果、改动收益 | 一项主指标配验收门槛 | 保留前值、后值和代价 |
| glass 八层折光 | 技术机制、参数实验 | 结构图与指标一一对应 | 固定一组参数，分层标注 |
| journal 实验手记 | 多组实测、统计复核 | 精确数表、区间和方法 | 先给结论，再放可核对的关键行 |
| press 逐条观察 | 问题分析、事件和样本反例 | 总体覆盖、分母、个案 | 保留图例，明确每格对应的单位 |
| grid 黑黄构成 | 费用、目标、强对比 | 大数字、同尺度条形 | 一个重点数字配清晰基准 |
| ink 山间留白 | 技术随笔、定性总结 | 用留白区分背景与推论 | 缩减装饰，给文字留足宽度 |

例如需要在 PR 表达验收余量时，读 `references/sections/metrics-silver.html` 和 `references/sections/poster-silver.html`。复用代码时局部限定样式作用域，给多个 SVG 的渐变、遮罩和引用加不同的 ID。Dense 页面保留原有明细和边界条件，只借用合适的局部结构。

## 图表库

每行对应两幅独立构图。网页读 `references/charts/键名.svg`，长图读 `references/charts/键名-mobile.svg`。手机网页也可选竖版。数值和坐标按用户材料重画，禁止只改标签。没有对应证据时用更简单的表格或文字。

| 证据关系 | 键名 | 图形和使用条件 |
| --- | --- | --- |
| 时间序列和干预时点 | pulse | 标注面积图。保留时间间隔，时序相邻不能证明因果。 |
| 阈值穿越 | detail | 趋势局部放大。全局和局部都标单位、范围和目标线。 |
| 样本分布 | violin | 小提琴与蜂群。需要逐条数据，标注密度估计和对数轴。 |
| 估计及不确定性 | interval | 区间图。必须有重复观测或可解释的区间估计方法。 |
| 多组前后值 | dumbbell | 哑铃图。每组两端共用量纲和坐标轴。 |
| 排名或顺序反转 | slope | 斜率图。两端对象要一致，交代按值还是按名次。 |
| 可加总的成本或收益 | waterfall | 瀑布图。核对期初值加每项变动等于期末值。 |
| 物理部件与装配次序 | optical | 模组分解图。示意与真实尺寸分开，不能编造部件。 |
| 候选集合与选中项 | matrix | 分区阵列。每个位置和选中状态都来自实际记录。 |
| 分层技术路径 | stack | 等轴测架构图。标出走向和触发条件，不用面积虚构容量。 |
| 分流与筛选损失 | routing | 路径流向图。按来源逐项对齐，检查流入与流出总数。 |
| 分组序列的艺术表达 | plume | 叶片雕塑。交代聚合和半径映射，需要准确读数时另附表。 |
| 大量个体的命中或缺失 | orbit | 径向点阵。可定位到每个样本，先写分母和缺失数。 |
| 双维度连续分布 | terrain | 分位数曲面。需要规模与分位点矩阵，避免遮挡和过度插值。 |
| 多组变化轨迹 | silk | 参数化丝线。说明端点编码，装饰曲线不代表实测轨迹。 |
| 多组原始点的密集程度 | tide | 粒子密度场。标明分组、横轴单位和点位展开方式。 |

艺术图仅在用户希望强调视觉叙事、且数据足以支撑映射时选用。不能用装饰代替读者需要核查的数字。总结类材料若没有数字，优先选 ink、brief 或带证据引文的文字结构。

## 可选的本地路径助手

AI 先理解材料，再从 Skill 根目录调用。下列命令无需联网，返回实际存在的参考文件，不代写用户内容。`--evidence` 表示会影响结论的证据结构，可用 summary、groups、exceptions、trace、constraints、mixed。`--mobile` 表示手机用途，scan 是快读，review 是离线复核，auto 默认精简，复杂证据链和多约束保留详细版。`--web` 和 `--poster` 可分别指定 classic 或 dense。用户的显式选择优先。`--relation` 只在有相应证据时使用，关系词见脚本帮助。

```sh
python3 scripts/choose.py pr --evidence groups --mobile scan --relation pairs
python3 scripts/choose.py issue --evidence trace --mobile review --relation flow
python3 scripts/choose.py tech --evidence constraints --relation layers --style glass
python3 scripts/choose.py weekly --evidence summary --style ink
```
