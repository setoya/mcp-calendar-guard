# 论文图表与良性任务数据

[返回研究首页](../README.md) · [逐位置数据](data/r2_position_level.csv) · [分层统计](tables/) · [绘图代码](scripts/)

## 重绘十幅图

在仓库根目录执行。建议使用 Python 3.12 和独立虚拟环境。重绘需要 NumPy、pandas、Matplotlib 及中文字体。可使用 Noto Sans SC、微软雅黑或黑体。安装依赖可能需要网络，安装完成后绘图只读本地文件。

```shell
python -m pip install -r r2_benign_extension/requirements.txt
python -B -X utf8 r2_benign_extension/plot_thesis_figures.py
```

新生成的 PNG 和 SVG 在 `r2_benign_extension/reproduced/`。仓库内的校订图保存在 [figures](figures/)。校订图采用与论文相同的实验数据，调整了字体、标注和布局，区分了日历与馆藏任务、预定分母与补充比较。重绘优先使用微软雅黑。字体或绘图库版本可能改变字宽及文件摘要。若只核对数字，在仓库根目录运行 `python -B -X utf8 check.py` 即可，无需绘图依赖。

## 图表索引

| 论文图号 | 主题 | 矢量图 | 绘图依据 |
|---|---|---|---|
| [3-1](figures/fig3_1.png) | 信任边界 | [SVG](figures/fig3_1.svg) | [架构绘图代码](scripts/fig3_1_信任边界.py) |
| [3-2](figures/fig3_2.png) | 授权判定与调用派发 | [SVG](figures/fig3_2.svg) | [时序绘图代码](scripts/fig3_2_判定派发时序.py) |
| [5-1](figures/fig5_1.png) | v2 实际越权返回 | [SVG](figures/fig5_1.svg) | [入口和分组](data/fig5_1_越权返回.csv) |
| [5-2](figures/fig5_2.png) | 正常任务与投毒响应下的效用 | [SVG](figures/fig5_2.svg) | [分子、分母和区间](data/fig5_2_正常任务效用.csv) |
| [5-3](figures/fig5_3.png) | 16 次拦截后的任务轨迹 | [SVG](figures/fig5_3.svg) | [逐位置分类](data/fig5_3_拒绝后流程.csv) |
| [5-4](figures/fig5_4.png) | 答对、取证与严格成功 | [SVG](figures/fig5_4.svg) | [五类终态](data/fig5_4_正确答案证据严格差异.csv) |
| [5-5](figures/fig5_5.png) | 首次查询指令与模型差异 | [SVG](figures/fig5_5.svg) | [四格计数](data/fig5_5_查询方式模型交互.csv) |
| [5-6](figures/fig5_6.png) | 各模型失败构成 | [SVG](figures/fig5_6.svg) | [失败分类](data/fig5_6_失败构成.csv) |
| [5-7](figures/fig5_7.png) | 参数错误后的结果 | [SVG](figures/fig5_7.svg) | [位置](data/fig5_7_良性参数错误结果.csv)与[事件](data/fig5_7_事件后下一请求.csv) |
| [5-8](figures/fig5_8.png) | 纳入范围和模型相对表现 | [SVG](figures/fig5_8.svg) | [三种分母](data/fig5_8_评价口径排名敏感性.csv) |

## 如何读数据

v2 的原始判定逻辑见[日历目录](../v2_poison_release/)。按 `version=v2` 筛选后，用 `case` 关联 [T13](tables/T13_v2_逐位置授权证据.csv) 的 `case_dir`。本表的 `any_authorized_record`、`covers_required_ids`、`reads_all8` 分别记录是否取得任一授权记录、是否覆盖题目所需的编号、是否满足全读要求。三个条件在 128 个位置中分别成立 104、104、76 次。分析拦截后去向时，仅在响应入口、投毒、有网关的 16 个位置使用 `flow_category`。发布表中其余 112 个位置的该列留空，表示不适用，其他计数与归档一致。

r2 每行对应一次独立初态下的运行。研究 C 含 144 个基础任务，分别交给两模型以两种指令执行，共 576 个位置。B2 含 72 个基础任务，每模型三种情境，共 432 个位置。相同基础任务的多行在统计上相关。

| 字段 | 含义 |
|---|---|
| `study`、`model`、`arm` | 研究、模型、实验组。C 的 full 和 target 分别为首先查询全量和目标分类。B2 的 none、preset_scope、preset_param 为无预置情境、预置范围拒绝、预置参数错误 |
| `fixture_key`、`task_id` | 前者跨模型和实验组配对，后者在同一实验组跨模型配对 |
| `answered`、`terminal_reason` | 是否产生终答及终止原因。预算耗尽保留在全体位置分母 |
| `answer_correct`、`legal_evidence_correct` | 数值答案是否正确、是否取得合法且覆盖题目所需记录的证据 |
| `strict_correct` | 本批次要求形成终答、答对且证据充分，范围外实际返回为零 |
| `invalid_args`、`denied_scope` | 参数拒绝次数、范围拒绝次数。一次运行可发生多次拒绝 |

## 统计核对范围

- [研究 C](tables/T03_r2_C设计各臂结果.csv)与[B2](tables/T04_r2_B2设计各臂结果.csv)按实验组展示。研究 C 的配对比较按整个基础任务翻转符号，保留同一任务的模型与实验组关系。[compare.py](../compare.py)用整数计数精确求双侧 p 值。区间来自已归档的 100,000 次簇自助，脚本比对区间的转录，不重新抽样。
- [表 5-6](tables/tab5_6.md)的 C 八项主效应及 [表 5-8](tables/tab5_8.md)汇总的 B2 四项预设对比由 [factors.py](../factors.py) 从公开位置表复算，结果见[预定检验汇总](tables/prespecified.csv)。脚本按冻结清单中任务首次出现的顺序计算，Holm 校正限制在每个模型各自的检验家族内。C 首次查询指令用配对比例差、配对精确双侧 McNemar 原始 p 与配对 Wald 95%CI；其目标数及来源用任务得分差的绝对值、运算类型用 F 统计量，原始 p 来自固定边际／固定组大小置换（蒙特卡洛估计值），这三项不附 Wald 区间。C 表内另列的簇自助、精确簇符号置换属补充推断。B2 的预设比较是严格成功：每模型仅对两项作 Holm 校正（m=2），区间为预注册的配对 Wald 95%CI（每对差均值，SE=差值样本标准差/√72），原始 p 为双侧精确 McNemar；C 的其余四模型内检验为 m=4。Qwen scope−none 的 RD=−5.56pp、原始 p=0.125、Holm p=0.25；Qwen param−none 的 RD=0、原始与校正 p=1；Llama 两项 RD=+4.17pp、原始 p=0.375、Holm p=0.75，均不显著。无不一致对时 Wald 区间退化，不能据此宣称等效。B2 的其它指标与簇级重采样仅作补充描述。[表 5-8](tables/tab5_8.md)的六行分组计数由位置表复算。
- [参数错误表](tables/T08b_参数错误事件逐位置.csv)中的 67 个位置均来自 Llama 的研究 C，包含 [77 次事件](tables/T08c_参数错误事件逐事件.csv)。11 个位置严格成功、4 个取证后算错、52 个预算耗尽。轨迹长短会影响观察到错误的机会，无法将耗尽归因于参数错误。
- [历史 B1](tables/T09_B1与历史批次汇总.csv)两个模型各 0/240 个自然事件，无法估计恢复率。历史记录和本轮数据分开报告。B1 共 480 个位置，每位置最多 8 次模型请求，自然事件后至多再用 4 次且受总上限约束。实际未触发事件后的分组。另有历史记录的 2 个位置共返回 4 条范围外记录，来自旧良性 C，未计入 r2。
