<div align="center">

# NOETICA

**超越信息，走向体验。**

*一项关于学习人类感官体验共享表示的计算研究计划。*

[English](README.md) | 简体中文

[![CI](https://github.com/hastikacheddy/noetica/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-3b4a5a)
![Status](https://img.shields.io/badge/status-phase%201%20%C2%B7%20foundations-6b7b8c)
![License](https://img.shields.io/badge/license-MIT-8a9aaa)

</div>

---

> **现状与范围。** NOETICA 是一项*探索性*研究计划。它**不是**一种可用的神经通信技术，不控制任何设备，也**不包含任何刺激方案**。目前唯一的成果是根据分子结构预测*人们报告的气味评分*的计算基线（见下文）。本仓库中的任何内容都不应被理解为声称感官体验目前可以被传输或重建。

## 研究问题

一种感官体验——刚割过的青草的气味、盐的咸味、一只手的温暖——能否用一种足够精确的*计算表示*来描述，从而可以在不同的人之间进行比较、压缩、传输，并最终映射到神经活动上？

这个问题的若干部分已经有了实证基础。气味感知可以在一定程度上通过分子结构预测（[Keller 等，2017](https://doi.org/10.1126/science.aal2014)；[Lee 等，2023](https://doi.org/10.1126/science.ade4401)）。不同个体的神经表征空间可以相互对齐（[Haxby 等，2011](https://doi.org/10.1016/j.neuron.2011.08.026)）。在临床试验监管下，皮层内微刺激已在一位植入电极阵列的受试者身上诱发出局部触觉感知（[Flesher 等，2016](https://doi.org/10.1126/scitranslmed.aaf8083)）。这些碎片能否组合成一套通用的感官表示理论，仍是一个悬而未决的问题——也正是本计划的研究对象。

## 初步结果：根据分子结构预测气味感知

第一组实验（RQ1）基于 [Keller & Vosshall（2016）](https://doi.org/10.1186/s12868-016-0287-2) 的心理物理学数据集，预测 480 种分子的人群平均气味评分。预测目标包括强度、愉悦度、熟悉度以及 20 个气味描述词。每个模型都在训练中从未见过的分子上评分，采用按分子分组的 5 折交叉验证。每项实验在运行之前都已在提交的配置文件中预先声明。下方图表均由 [`scripts/make_figures.py`](scripts/make_figures.py) 直接根据已提交的结果文件绘制。

![岭回归在 Morgan 指纹（0.380）、RDKit 描述符（0.390）及两者组合（0.411）上的留出集平均 Pearson r 及 95% 置信区间，对照约 0.62 的粗略重测上限](papers/figures/model_comparison.png)

岭回归的平均 r 约为 0.38–0.41。整体重测上限约为 0.62，但这一估计较为粗略；在其中四个目标上，模型的表现已经超过了各自的上限估计。如果只看各自独立的 95% 置信区间，三种输入之间无法区分优劣。

![配对 bootstrap 的平均 r 差值：组合减去指纹为 +0.031，其校正后的置信区间不含零；另外两组比较的置信区间包含零](papers/figures/paired_differences.png)

在同一批分子上进行配对 bootstrap，比比较各自独立的置信区间更加敏感。结果显示，在指纹基础上加入描述符能带来小而稳定的提升：+0.031，Bonferroni 校正后的置信区间为 [+0.020, +0.042]。该分析（ANA-OLF-001）属于事后分析，并如实标注。

![三种输入在 23 个气味目标上的逐目标 Pearson r，并标出重测参考值](papers/figures/per_target.png)

从单个目标来看，指纹和描述符各有所长。描述符对强度以及与硫相关的气味特征（大蒜味、鱼腥味、腐败味）帮助最大；指纹则对可食用、烘焙、甜味和青草味帮助最大。

**局限性。** 这些结果仅来自一个数据集，且只预测人群平均评分。噪声上限的估计较为粗略。所有模型都是线性基线。详细内容、局限性以及每一次运行的记录见 [`experiments/olfactory/README.md`](experiments/olfactory/README.md)。

## 研究计划

**学习人类感官体验的共享表示**，从嗅觉开始：

| 研究方向 | 问题 |
| --- | --- |
| 分子 → 感知 | 根据分子结构预测感知描述词能达到多好的效果？预测在哪里失效？ |
| 感知 → 神经 | 感知嵌入能否预测实测的气味神经响应？ |
| 跨个体 | 哪些是不同个体共有的，哪些是个人独有的？ |
| 不确定性 | 对每个分子、每个人的每一次预测，我们应该有多大把握？ |
| 压缩 | 能够保持感知可区分性的最小表示是什么？ |
| 跨模态 | 表示原则能否在不同感官之间迁移——*必须经过检验，绝不预设*？ |

详见 [docs/research-agenda.md](docs/research-agenda.md) 和 [docs/roadmap.md](docs/roadmap.md)。

## 架构

```mermaid
flowchart LR
    subgraph DATA["数据层"]
        M["数据集清单<br/>+ 溯源信息"]
        O{{"DataOrigin<br/>实测 · 预测<br/>合成 · 派生"}}
    end

    subgraph REP["表示层"]
        ENC["编码器<br/>分子 · 感知"]
        R["表示<br/>SensoryRepresentation"]
        AL["对齐<br/>Procrustes · RSA"]
    end

    subgraph MODEL["建模层"]
        DEC["解码器<br/>均值基线 · 岭回归"]
        NM["神经模型<br/>响应 + 不确定性"]
    end

    subgraph EVAL["评估层"]
        SP["分组划分<br/>泄漏检查"]
        MET["指标<br/>bootstrap 置信区间"]
        RR["RunRecord<br/>随机种子 · 配置 · 环境"]
    end

    subgraph EXCH["交换层（仅限模拟）"]
        COM["通信<br/>SensoryMessage"]
        SEC["安全<br/>HMAC 完整性 · 威胁模型"]
    end

    M --> O --> ENC --> R
    R --> AL --> R
    R --> DEC --> MET
    R --> NM --> MET
    SP --> DEC
    SP --> NM
    MET --> RR
    R --> COM --> SEC
```

完整说明见 [docs/architecture.md](docs/architecture.md)。

## 仓库结构

```
docs/            愿景、研究议程、理论基础、文献综述、伦理、路线图
research/        各感官模态的研究笔记（嗅觉、味觉、躯体感觉……）
src/noetica/     Python 软件包
datasets/        数据集清单与溯源记录——绝不包含原始数据
experiments/     预注册的实验说明与运行记录
configs/         实验配置（YAML）
papers/          经过核验的文献登记、论文稿件、图表
scripts/         维护工具（例如 DOI 核验）
tests/           单元测试与集成测试
```

## 快速开始

```bash
git clone https://github.com/hastikacheddy/noetica.git
cd noetica
python -m venv .venv && source .venv/bin/activate   # Windows：.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

可选扩展：`chem`（RDKit）、`deep`（PyTorch）、`graph`（PyG）、`neuro`（MNE）、`tracking`（MLflow）、`hf`（Hugging Face）。

```python
import numpy as np
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation
from noetica.alignment import ProcrustesAligner

rng = np.random.default_rng(0)
a = SensoryRepresentation(
    rng.normal(size=(50, 8)), modality=Modality.OLFACTORY, origin=DataOrigin.SYNTHETIC
)
```

## 工程规范

- **可复现**——每次运行都记录随机种子、配置哈希、运行环境和 git 提交。
- **可溯源**——每个数据集都有经过验证的清单；原始数据绝不进入 Git。
- **有基线**——每个模型都在相同的数据划分上与一个简单基线进行对比。
- **无泄漏**——数据划分按分子 / 受试者 / 实验场次分组。
- **如实标注来源**——实测、预测、合成和派生数据分别打上类型标签并严格区分。
- **引用经过核验**——文献综述中的每一个 DOI 都通过 Crossref 自动核对。

## 伦理与安全

NOETICA 是一项纯计算研究。未来任何涉及人类受试者的工作，都需要合格的专业人员、机构伦理审批以及相应的临床监管。仓库中包含一份威胁模型，涵盖未经授权的感官刺激、神经数据隐私和恶意信号篡改：[docs/ethics-and-safety.md](docs/ethics-and-safety.md)。

## 贡献与引用

- [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md)
- 请通过 [CITATION.cff](CITATION.cff) 引用（GitHub 上的 *Cite this repository* 按钮）。

<div align="center"><sub>NOETICA——源自希腊语 <i>noētikos</i>，意为“心灵的”。</sub></div>
