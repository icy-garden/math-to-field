# Math to Field · 数学能解决什么？

[▶ 看中文讲解](videos/mp4/overview.mp4?raw=true)　·　[全部视频](videos/README.md)

![同样的两份清单能对应 300 或 372 盏灯。换种问法读头从 3 个变成 45 个。单车少放 26 辆的方案换周后只够用 3 天。](research/overview.svg)

[路灯到底有多少](research/coverage/README.md)　·　[转盘为什么要装 45 个读头](research/identifiability/README.md)　·　[单车为什么不够用](research/bike-menus/README.md)

**从一条数学结论出发，先预测它在什么条件下有用，再找一个能推翻预测的例子。**

Math to Field is a research graph and a collection of reproducible experiments. We connect mathematical results to practical questions, record failed transfers and test what survives a change of assumptions.

[研究日志](research/README.md) · [数学成果图解](分类清单.md#从具体结论出发) · [基础结论图解](notes/基础结论.md) · [数学与现实分类](分类清单.md) · [关系数据](data/network.json) · [贡献与复核](CONTRIBUTING.md) · [需求与已有工作](notes/需求与先例.md)

## 同样是二选一，为什么成本相差 15 倍？

[▶ 看中文讲解](videos/mp4/identifiability.mp4?raw=true)　·　[全部视频](videos/README.md)

![同一个转盘，判断前后半圈只在两处换色，3 个读头就够。判断奇偶每一格都换色，要装 45 个。](research/identifiability/intro.svg)

一只转盘有 30 个槽，恰有一件零件。每个读头覆盖连续半圈，报告零件是否在其中。允许一个读头出错。问零件在前半圈还是后半圈，三条独立通道就够。问它在奇数槽还是偶数槽，至少要 **45 条**。前一个问题只要识别两处交界，后一个问题必须分开每一对相邻槽。

这个例子源于三个不同方向的实验。它们共同追问，**有哪些情况会给出完全相同的观测，却要求我们作出不同判断？** [从可区分性到最少通道数](research/identifiability/README.md)给出推导、可实现的布置和反例。

| 研究 | 已经能复核的结论 | 仍需验证的条件 |
|---|---|---|
| [遮住一行还能定位吗](research/row-erasure/README.md) | 64 × 8 二值循环图案的 512 个起点都能区分，128 个自由格达到容量上限 | 读头知道行号与方向。擦行后再随机翻一位，75% 会错位 |
| [拼花地板自带多少位置信息](research/spectre/README.md) | 特定裁片在给定模型中恰需 25 个标记。带斜纹的方格也能定位 | 几何读取无误。未比较制作成本 |
| [两份清单都漏掉了多少路灯](research/coverage/README.md) | 同样的可见记录可以对应 300 或 372 盏。假设放宽 10%，指定规则的最少补查量从 22 升到 52 | 合成数据，允许暂缓，依赖抽样设计 |
| [环形测量应该混用几种宽度](research/README.md) | 15 槽、容忍一次误读。允许重复安装时，单用一种宽度要 24 或 25 条。混用只需 23 条且可以不重复 | 恰有一件物体，通道同价，固定布置 |
| [平分物品，逐件追问能省多少](research/fair-queries/README.md) | 两方各要分到一件共同看重的物品。14 件的例子中，追问只需 4 次，事先列清单至少 7 次。跨规模的最坏比值趋近 3 | 双方等量，恰有两件命中，候选配对已知，只能逐件核对 |
| [相邻读头一起出错怎么办](research/burst-starts/README.md) | 30 槽，同样是 60 条通道。宽 5、6 有 30 对位置会混淆，换成宽 4、6 全部可辨 | 任意连续两个起点的读数可被改写，故障位置未知，单物体 |
| [共享单车提前准备两套摆法](research/bike-menus/README.md) | 10 站早高峰，按历史一周优化可从 166 辆降至 140 辆。冻结两套配置后，后两周只能满足 14 天中的 3 天 | 真实行程回放。假定借还时序给定、无车桩上限、窗口内不调车 |

这些结果限于所述数学模型。尚未核定首创性，也未得到现场验证。仓库保留可证伪的统一假设，目前没有普遍统一理论。

## 关系网

![数学关系网，联合条件由菱形汇合，虚线表示待验证或条件不符](graph.svg)

五个公理起点引出若干证明和建模路径。**102 个节点、112 条有类型的关系，35 条需要多个输入。** 菱形汇合的条件要一起看，来自另一条路径的关系可以有不同前提。图中距离只为排版。精确方向、证据与适用范围见[关系说明](notes/数学关系网.md)。

目录收录 63 个数学大类、12 类任务、15 项数学成果和 12 份行业问题记录。「待举例」表示目录还缺证据，不能据此断定没有用途。行业报告描述当时的问题，不能当作仍在招募的项目。

## 本地复核

Python 3.10 或更高版本即可。默认复核仅用标准库，无须联网。

```sh
python -X utf8 verify.py
python -X utf8 obsidian.py ../math-to-field-vault
```

第一条命令检查开篇图解、数据、笔记链接、研究索引与实验。第二条把笔记、讲解视频和图解一同导出到新文件夹。用 Obsidian 打开该目录，从「00 从这里开始」进入。图解可以离线查看，已有文件夹不会被覆盖。多前提关系有单独的笔记，研究也有独立的证据边界。

[原有离线浏览器](site/dist/index.html)下载后可直接打开。它只是数据的一种阅读方式。草稿和自建连线只保存在本机。

## 如何参与

最有价值的贡献可能只是一条反例。一篇更早的论文、一组改变结果的真实约束、一条更省的对照方法，都能缩小搜索范围。[提交线索](https://github.com/icy-garden/math-to-field/issues/new?template=evidence.yml)或按[贡献指南](CONTRIBUTING.md)补充完整研究。
