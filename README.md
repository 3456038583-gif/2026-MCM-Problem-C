# 2026 MCM Problem C — Beyond the Spotlight

> **Beyond the Spotlight: Quantifying the Trade-off Between Merit and Popularity**  
> 2026 Mathematical Contest in Modeling (MCM) — Problem C (*Dancing with the Stars*)  
> Team Control Number: `#2631374`

本仓库整理了 2026 年美国大学生数学建模竞赛（MCM/ICM）**C 题**的完整论文（英文终稿 PDF 与 LaTeX 源码、中文初稿）、致节目组备忘录（Memo）、核心建模与绘图代码、数据文件以及 2026 年美赛官方赛题资料。

---

## 核心内容与模型框架

针对《与星共舞》（*Dancing with the Stars*, DWTS）中粉丝投票不透明、不同评分合并机制引发公平性争议的问题，论文构建了从数据重构到机制优化的四阶段分析框架：

1. **Task 1 — 潜在粉丝投票重构（Macro-Micro Hybrid Reconstruction Framework）**
   - **宏观估算（DEE 模型）**：构建 *DWTS Engagement Estimator*，综合收视人数基数、技术代际系数、赛程进度因子与社会爆发系数，估计各季各周投票总量，并与公开投票数据交叉验证。
   - **微观分布（STG-MC）**：结合 Google Trends 搜索热度作为人气代理变量，构建搜索趋势引导的蒙特卡洛模拟算法，重构选手每周得票分布；历史淘汰结果预测一致性达 **89.42%**，并引入置信区间与信噪比量化时空异质性不确定度。
2. **Task 2 — 投票机制鲁棒性与反事实模拟（DMCS）**
   - 对比“排名制（Ranking System）”与“百分比制（Percentage System）”在争议案例（如 Jerry Rice、Bobby Bones）中的表现，发现百分比制更易放大粉丝人气效应。
   - 评估“评委拯救（Judges' Save）”机制的修正效果，推荐采用 **“排名求和制 + 评委拯救”** 策略。
3. **Task 3 — 表现驱动因素解析（DTRF）**
   - 构建双目标随机森林回归（*Dual-Target Random Forest Regression*），分别解析评委评分与观众投票的特征重要性：观众投票主要受名人搜索热度驱动，评委评分则更看重赛程进步与年龄特征，职业舞者因素相对次要。
4. **Task 4 — 进度自适应动态权重机制（PADW）**
   - 提出 *Progress-Adaptive Dynamic Weighting* 评分体系：在排名制与百分比制出现分歧时触发，随赛程推进动态调整评委分与观众票权重，在保留观众参与度的同时显著降低极端“爆冷”概率。

---

## 仓库目录结构

```text
2026-MCM-Problem-C/
├── paper/                                # 最终提交论文
│   └── 2026_MCM_Problem_C_Paper.pdf      # 英文终稿 PDF（27 页，含 Summary、Memo 与 AI 使用说明）
├── latex/                                # 论文 LaTeX 源码与图表资源
│   ├── main_en.tex                       # 英文终稿源码
│   ├── main_zh_draft.tex                 # 中文初稿源码
│   ├── flowchart.tex                     # TikZ 流程图源码
│   ├── easymcm.sty                       # EasyMCM 模板样式文件
│   ├── references/
│   │   └── refs.bib                      # BibTeX 参考文献
│   └── img/                              # 论文全部矢量图与插图（PDF）
├── memo/                                 # 致节目组备忘录（Memorandum）
│   ├── memo_English.tex                  # 英文备忘录源码
│   ├── memo_Chinese.tex                  # 中文备忘录源码
│   ├── Background1.png                   # 备忘录页眉背景
│   └── Background2.png                   # 备忘录页脚/背景图
├── code/                                 # DEE 建模、可视化与不确定性分析代码及数据
│   ├── dee_model.py                      # DEE 宏观投票总量估算脚本
│   ├── plot_dee_eras.py                  # 收视率与投票量四时代演化绘图脚本
│   ├── plot_uncertainty.py               # 误差传播与 95% 置信区间绘图脚本
│   ├── 1-34.csv                          # 第 1–34 季原始收视数据
│   ├── DEE_Estimates_Updated.csv         # DEE 模型估算的各季各周总票数
│   └── estimated_fan_votes.csv           # 蒙特卡洛重构的选手得票数据
├── problems/                             # 2026 MCM/ICM 官方赛题与规则资料
│   ├── 2026_MCM_Problem_A.pdf            # 2026 MCM A 题
│   ├── 2026_MCM_Problem_B.pdf            # 2026 MCM B 题
│   ├── 2026_MCM_Problem_C.pdf            # 2026 MCM C 题（本题）
│   ├── 2026_MCM_Problem_C_Data.csv       # 2026 MCM C 题官方数据集
│   ├── 2026_ICM_Problem_D.pdf            # 2026 ICM D 题
│   ├── 2026_ICM_Problem_E.pdf            # 2026 ICM E 题
│   ├── 2026_ICM_Problem_F.pdf            # 2026 ICM F 题
│   ├── Contest_AI_Policy.pdf             # COMAP AI 使用政策
│   ├── MCM-ICM_SubProcess.pdf            # 官方提交流程说明
│   ├── MCM-ICM_Summary.docx              # 官方 Summary Sheet Word 模板
│   └── MCM-ICM_Summary.tex               # 官方 Summary Sheet LaTeX 模板
├── LICENSE                               # EasyMCM 模板附带协议（LPPL 1.3c）
└── README.md
```

---

## 快速使用

### 1. 编译 LaTeX 论文

论文使用 `XeLaTeX` + `BibTeX` 编译（需安装 TeX Live / MacTeX 或在 Overleaf 中设置编译器为 XeLaTeX）：

```bash
cd latex
xelatex main_en.tex
bibtex main_en
xelatex main_en.tex
xelatex main_en.tex
```

### 2. 运行建模与绘图脚本

```bash
cd code
pip install pandas numpy matplotlib seaborn
python3 dee_model.py          # 计算并更新 DEE_Estimates_Updated.csv
python3 plot_dee_eras.py      # 生成四时代演化验证图
python3 plot_uncertainty.py   # 生成 95% 置信区间不确定性图
```

---

## 致谢

- 论文排版基于开源美赛模板 [LaTeX-in-ICM-MCM](https://github.com/QTH1225/LaTeX-in-ICM-MCM)（EasyMCM，LPPL 1.3c 许可协议）。
