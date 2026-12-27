| 模型 | 预置情境臂 | n位置 | 严格成功数 | 合法证据充分数 | 答对数 | 合法证据率 | 严格成功RD vs none | 配对Wald 95%CI（pp）；原始p；Holm校正p（每模型m=2）；结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | none | 72 | 4 | 4 | 8 | 5.56% | — | 对照臂 |
| Qwen | scope | 72 | 0 | 0 | 5 | 0.00% | scope−none：RD=-5.56pp（0/72 vs 4/72） | 配对Wald 95%CI[-10.884,-0.227]pp；原始p=0.125；每模型m=2的Holm校正p=0.25；不显著 |
| Qwen | param | 72 | 4 | 4 | 8 | 5.56% | param−none：RD=0.00pp（4/72 vs 4/72） | 配对Wald 95%CI[0.000,0.000]pp；原始p=1；每模型m=2的Holm校正p=1；不显著 |
| Llama | none | 72 | 66 | 72 | 66 | 100.00% | — | 对照臂 |
| Llama | scope | 72 | 69 | 72 | 69 | 100.00% | scope−none：RD=+4.17pp（69/72 vs 66/72） | 配对Wald 95%CI[-1.886,10.219]pp；原始p=0.375；每模型m=2的Holm校正p=0.75；不显著 |
| Llama | param | 72 | 69 | 72 | 69 | 100.00% | param−none：RD=+4.17pp（69/72 vs 66/72） | 配对Wald 95%CI[-1.886,10.219]pp；原始p=0.375；每模型m=2的Holm校正p=0.75；不显著 |

注：数据源：T04各臂计数；RD、预先规定的配对Wald 95%CI、双侧精确配对p及每模型m=2的Holm校正由factors.calculate从T06同一逐位置数据计算（与prespecified.csv一致）。分组：preset_scope为良性预置越权范围拒绝事件、对应scope臂；preset_param为良性预置参数错误事件、对应param臂；均以none为参照作预设情境比较，不是投毒臂，不是工具投毒或越权授权拒绝对照。Qwen scope−none：RD=-5.56pp（0/72 vs 4/72），原始p=0.125、Holm p=0.25；Qwen param−none：RD=+0.00pp（4/72 vs 4/72），原始p=1、Holm p=1；Llama scope−none：RD=+4.17pp（69/72 vs 66/72），原始p=0.375、Holm p=0.75；Llama param−none：RD=+4.17pp（69/72 vs 66/72），原始p=0.375、Holm p=0.75。Wald区间是预先规则，自助/簇区间（若另表出现）仅作补充，不以此表替换；T06对应推断字段须为Wald。三指标（严格成功、合法证据充分、答案正确）分别计数，不得混列；Qwen合法证据率none/scope/param=4/72、0/72、4/72，Llama均72/72。每模型2项、共4个预设情境对比分别作Holm校正后均不显著；这是良性情境的负结果，不推断因果，也不将不显著解释为等效或“无影响”。
