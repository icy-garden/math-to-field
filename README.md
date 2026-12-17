# 定理待业局 · Math to Field

**证明完了，然后呢？** 一份可以从数学结论或现实问题任一端进入的中文目录。待举例表示目录还缺外部用例。补上一项旧应用，或者指出一个很像的场景为什么不适用，都是有用的贡献。

- [数学关系网](site/dist/index.html) 从五个公理起点出发，支持查看多条来路、多种用途和联合使用。初版有 102 个节点和 112 条关系，详见[数据与证据说明](notes/数学关系网.md)。
- [可独立使用的网络数据](data/network.json) 保留每条记录的全部输入、输出、类型、说明与出处。编辑构想与不适用理由没有冒充实证来源。
- [数学与现实分类清单](分类清单.md) 包含 63 个 MSC 大类、12 类现实任务、15 条数学成果和 12 个行业的历史问题。
- [需求调研与已有项目](notes/需求与先例.md) 区分公开求助、已有研究和仍需验证的用户行为。
- [本地单文件原型](site/dist/index.html) 在浏览器打开即可使用，无须网络或安装依赖。外部文献链接需要联网。GitHub 的文件预览只显示源码。

## 如何浏览

默认打开关系网。图中的菱形表示该条记录需要同时查看多个输入。节点和线都能选中。可以查找两个不同问题的共同来源，也可以选多个工具和自建场景，留下带虚线的本机构想。关系数据导出会包含这些构想，并带有 local 标记。文字草稿另行保存。

从数学结论或具体问题开始。随机配对也允许两边分别改选。现有的 180 种组合没有经过可行性评估。比如，平面凸体的等分结论需要可切割对象，而分选线上的水果要求整颗装箱。记录这种失败原因有助于后面的探索。

草稿只使用当前浏览器的本地存储，未接入服务器。直接打开文件和使用本地网址时，浏览器可能分开存储。导出 Markdown 可以保留文字和两边的来源。导出物未经审核，请先检查内容再用于公开讨论。

## 更新与复现

运行 `python audit.py` 可复现 12 份行业报告的工具重合统计及固定分组大小的穷举对照。[结果与限制](notes/数学关系网.md)记录了这次检验的口径。

Python 3.10 或以上，构建只用标准库。运行 `python build.py` 重新生成分类清单和单页，运行 `python build.py --check` 验证数据关系和产物是否同步。模板为 [site/page.html](site/page.html)。

| 数据文件 | 内容 |
|---|---|
| [fields.txt](data/fields.txt) | MSC 一级代码、中文简称、直观问题。代码按 [MSC2020](https://www.wcupa.edu/sciences-mathematics/mathematics/jMcLaughlin/documents/MSCclassifications2020hl.pdf) 首页。 |
| [tasks.txt](data/tasks.txt) | 任务、问法、约束、指标。这部分是编辑分类。 |
| [results.txt](data/results.txt) | 代号、年份、MSC 代码、任务、证据状态、名称、问法、陈述、边界、讨论点、作者、来源、补充链接、链接说明。 |
| [world.json](data/world.json) | 行业、问题、机构、年份、限制、任务、来源、当时做法。 |
| [foundations.json](data/foundations.json) | 公理、定义与短推导。 |
| [signals.json](data/signals.json) | 傅里叶分析和小波分析的跨领域案例。 |
| [world_graph.json](data/world_graph.json) | 产业报告里的数学工具和使用关系。 |
| [bridges.json](data/bridges.json) | 补充节点和跨分支关系。每条 claims 记录依次为输入 ID 列表（空格分隔）、目标 ID、类型、解释、证据 URL 或引用节点 ID。 |

文本表逐行记录，UTF-8 编码，用竖线分隔。条目里的 MSC 标签和任务对应编辑理解。发表年份与预印本首发年份并存，来源页提供版本信息。没有把尚未解决的猜想列为结论。

运行 `python -m unittest discover -s tests` 检查联合输入、替代路线、来源完整性和推导方向。可选浏览器验收使用 `playwright-core` 与环境变量 `CHROME_PATH` 指定的 Chrome 可执行文件，命令为 `node tests/graph.cjs`。关系图的源码在 [network.js](site/network.js)，关系数据的组合及验证在 [network.py](network.py)。

## 贡献边界

优先给出原文和准确的适用条件。补充应用时请写清楚用的是结论本身、证明方法还是相关结构。数学内部应用、教学类比、模拟研究和实际部署请分开描述。只提交可以公开的材料。
