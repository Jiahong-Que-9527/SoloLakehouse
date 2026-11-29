# Silver v3：2024-11-01 单日 BigQuery 试跑记录

**[李淳风·2026-11-29]**

## 结论与范围

2026-11-29，使用本机 Python 控制器提交 BigQuery 作业，完成 `2024-11-01` 的 Silver v3 单日试跑。七张核心表构建成功，26 项 SQL 断言全部通过；独立 Python 对照确认全部 1,186 条航班记录的有序轨迹和机场候选数组一致。

**这是单日验收，不是五年回填、生产上线或旧 Gold／模型迁移验收。** 保留的是来源提供的区域状态观测和航班轨迹，不承诺连续、完整的全航程覆盖。

本记录归档试跑事实；将本文同步到 `main` 不代表 Silver v3 实现分支已合并或发布。

## 1. 授权、环境与输入

- 用户明确批准“批准一天试跑”：只处理 `2024-11-01`，累计查询扫描上限 20 GiB，新建表保留不超过 48 小时。
- 费用原则：只使用免费额度和符合条件的剩余欢迎赠金，不允许自付；没有授权升级计费、扩配或五年回填。
- 计算作业项目：`slh-compute`；数据存储项目：`slh-storage`；位置：`europe-west3`。
- 控制器在本机运行，主要计算在 BigQuery 执行；未启动已有 VM，也未创建 Colab／Vertex 等付费云端运行环境。
- 构建标识：`silver-v3-pilot-20261129a`。
- Bronze 暂存数据集：`slh-storage.aviation_bronze_v3_pilot_20261129a`。
- Silver 结果数据集：`slh-storage.aviation_silver_v3_pilot_20261129a`。
- 状态输入：24 个小时 Parquet 文件，2,579,805 行，53,491,038 字节。
- 航班输入：1 个 Parquet 文件，1,186 行，5,722,389 字节。
- 输入 manifest 集合 SHA256：`07f12eb9bc9905ebec4936c541010d0db5248f9261c5a217fe2ca42d8dde73c0`。

未修改 GCS 原始对象、旧数据集、v2、Gold 或模型代码。

## 2. 测试过程

### 阶段 A：先做离线契约与参考实现

先定义七张表、确定性身份标识及小数据 Python 参考实现，再构建 SQL、运行适配器和 Notebook。测试覆盖重复记录、过期位置、来源缺口、缺失坐标、仅有航班记录的飞机、空日期、无效身份／时间及非有限运动值等情况。

SQLGlot／DuckDB 差分检查用于比较 SQL 与 Python 参考结果，但不将本地通过等同于 GoogleSQL 原生执行通过。

### 阶段 B：本机控制器和只读预检

执行前核查项目权限、计费关联、GCS bucket 位置与可读性，以及 25 个来源文件的 manifest、对象路径、大小和 generation。成功只读预检时间为 `2026-11-29T15:03:11Z`。

此阶段没有创建数据集、提交加载、查询或 dry-run。预检核对的是对象元数据，未下载并重新计算全部状态 Parquet 的 SHA256。

计费事实另作澄清：用户截图显示账户已升级并有欢迎赠金，不能因为存在赠金就视为绝不会产生自付费用。截图显示可用赠金 €268.62、有效期至 `2027-02-11`；这不是 gcloud 返回的实时余额。按当时官方条款核对覆盖范围后，在用户批准范围内进行本次试跑；没有据此推定 Colab／Vertex 的赠金资格。

### 阶段 C：加载、构建和失败恢复

批准后创建两个专属 pilot 数据集，设置 48 小时默认表 TTL，并对新表检查有效权限。

状态 Parquet 直接从 GCS 加载到 BigQuery；航班嵌套数组先在本机做有界规范化，再加载，以保留数组为 NULL、空数组和 NULL 元素之间的区别。

加载和查询使用确定性作业 ID、`WRITE_EMPTY` 及保守扫描记账。失败后先找回已有作业，不通过换 ID 追加或覆盖已完成结果。早期失败证据 `-01` 至 `-04` 保留；最终 `one-day-execution-05.json` 成功。

### 阶段 D：独立验收与恢复证明

七表构建后运行全部 26 项断言，并将航班身份、重复权重、点数、NULL 标记与本地原始 Parquet 的独立参考结果比较。该本地航班文件的 SHA256 与来源 manifest 一致。

随后追加一次有界查询，逐航班比较完整有序 track、两个机场候选数组及数组 NULL 标记的类型化 canonical SHA256，核查嵌套内容没有在往返处理中丢失或乱序。

最后将新提交及 dry-run 方法替换为直接失败，恢复原有十个查询步骤，证明恢复路径没有新提交作业或新增扫描；26 份加载作业回执在恢复前后相同。

## 3. 实际遇到的问题与修复

- **SDK 配置序列化：** `maximum_bytes_billed=None` 会被实际 SDK 序列化为字符串 `"None"`，导致请求无效。修复为 dry-run 省略未设置字段，实际查询必须填写有效扫描上限。
- **JSON 上传方法签名：** 使用了不支持的 `retry=None` 参数；改用支持的 `num_retries=0`，仍保留固定作业 ID。
- **浮点身份编码差异：** BigQuery `FORMAT('%.17g', 0.1)` 与 Python 的结果不同，可能改变身份哈希。未放松 v1 身份契约，改用经过边界测试的 JS UDF 复现 binary64 编码及 ties-to-even 行为。
- **原生窗口键限制：** BigQuery 不允许 FLOAT64 作为分析窗口的 `PARTITION BY` 键；改用保留精确语义的 v1 canonical STRING。
- **分区过滤与关联查询：** 直接关联 manifest 范围判断未满足原生分区裁剪要求；先按日期取出 25 行元数据，聚合为有界数组，再用于分段缺口检查，没有关闭强制分区过滤。
- **原生 SQL 语法：** 修正保留字 CTE 名称 `nulls` 和没有 FROM 的 WHERE 写法。

根因是早期 mock／本地方言测试没有覆盖真实 SDK 请求格式、方法签名及 GoogleSQL 引擎约束。为实际暴露的问题补充了真实 SDK 和 SQL 回归检查；没有通过放宽来源保真规则来让测试通过。

## 4. 验收数字

七张核心表行数：

- `observations`：2,579,805。
- `segments`：5,129。
- `segment_breaks`：3,360。
- `flights`：1,186。
- `daily_coverage`：1,807。
- `source_partition_coverage`：25。
- `daily_quality_summary`：1，`status = passed`。

保真与质量结果：

- 来源状态中的 1,769 架飞机全部保留。
- 当天精确重复记录为 0；身份／时间拒绝记录为 0。
- 可用的独立位置更新为 2,063,042；不将全部状态快照当作独立轨迹点。
- 全部 1,186 条航班的身份、重复权重、点数和 NULL 标记与独立参考结果一致。
- 378,329 个原始有序轨迹点及两组机场候选数组的完整哈希比较：不一致航班为 0。
- 26 项 SQL 断言违规数均为 0；12 个原生 BigQuery 身份向量通过。
- 最终离线套件 95/95 通过，包括 10,009 个 V8 浮点边界／随机案例及 SQL 差分检查。

`daily_coverage` 统计的是飞机—日期覆盖，包含没有区域状态观测但有航班记录的飞机，因此其行数不必等于状态来源飞机数。

## 5. 扫描、费用与保留

- 构建及 26 项断言的计费扫描：4,365,221,888 字节。
- 完整嵌套内容验证追加：16,777,216 字节。
- 合计：**4,381,999,104 字节，即 4.0810546875 GiB**，低于批准的 20 GiB。
- 查询按目录价折算约 **€0.02908**，未扣免费额度与赠金；不是实际账单，也不是含存储／传输的完整总费用。
- 包含 staging 的逻辑存储为 2,820,975,301 字节；未取得物理存储字节元数据。
- 两个数据集的默认表 TTL 均为 `172800000` 毫秒；全部已物化 pilot 表均核实存在到期元数据。
- 核心表预计于 **2026-12-01 15:29:56–15:29:59 UTC** 到期。
- 已安排 `2026-12-01 17:00 UTC` 只读到期检查，自动化 ID：`aut_227f02df60010Ipd9jFs53Kulj`。只允许 list/get 和记录证据，不允许自动删表或提交查询。

截至本记录，**实际账单扣款和最终表移除尚未验证**。TTL 配置存在不等于删除已经发生；不自动延长保留时间。

## 6. 在 BigQuery 中复核

查询项目保持 `slh-compute`，位置使用 `europe-west3`。下面为示例，不表示归档本文时重新执行过查询：

```sql
SELECT
  day_utc,
  status,
  source_state_rows,
  retained_distinct_states,
  usable_position_updates,
  segments,
  segment_breaks,
  retained_flight_records
FROM `slh-storage.aviation_silver_v3_pilot_20261129a.daily_quality_summary`
WHERE day_utc = DATE '2024-11-01';
```

核心表读取须带 `day_utc` 过滤；`source_partition_coverage` 使用 `partition_date_utc`。检查预计扫描量并设置 Maximum bytes billed，例如单查询 `2147483648` 字节；`LIMIT` 不保证降低扫描量。表到期后，此查询不再可用，历史验收以证据文件为准。

## 7. 代码与证据位置

工程根目录下的实现路径为 `Frankfurt-Airport-adsb-intelligence/02-aviation-transformation/silver_v3_cloud/`。本次验收对应实现分支 `feat/silver-v3-local`、提交 `04c99d8`；截至归档准备时，该实现尚未推送或合并，不应假定下列实现文件已存在于 GitHub `main`。

- 机器可读验收摘要：该实现目录的 `evidence/2026-11-29-one-day-acceptance.json`，验证时间 `2026-11-29T15:53:32Z`。
- 开发与排错账本：`LOCAL_PROGRESS.md`；七表字段契约：`src/silver_v3_cloud/contracts.py`。
- 最新独立 Notebook：`notebooks/silver_v3_one_day_local_bq.ipynb`。已生成、语法检查且无保存输出；**未逐格执行**，实际执行入口为共享代码的本机 `pilot_cli`。前两份 Notebook 保留为历史版本。
- 实现提交序列：`cc1862b` → `c540033` → `438de55` → `b384639` → `04c99d8`。
- 本机详细证据目录：`C:\Users\Bill\AppData\Local\Temp\opencode\silver-v3-pilot-20261129-approved\`，包含 `one-day-execution-05.json`、`post-run-verification.json`、`fixed-id-resume-verification.json`、`nested-flight-payload-parity.json`，以及授权、赠金依据和失败运行记录。本文不复制凭据、访问令牌或原始数据。

## 8. 尚未完成

本次没有验证其他日期与大规模运行、旧 Gold／模型兼容性、可选几何增强或 Notebook 逐格执行。历史观测的整体可得性仍未知；没有启动或批准五年回填。实际账单对账、物理存储指标和到期移除确认仍需后续核实。
