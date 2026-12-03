# 数据字典

## DSEC 原始文件及取值位置

各发布期的确切文件名、文件链接、发布 ID 和下载时间见 [source_manifest.csv](../data/source_manifest.csv)。`../data/raw/` 保留原始下载格式。

| 原始系列 | 期数和文件 | 用到的字段 | 原始单位 |
|---|---|---|---|
| Visitor Arrivals | 90 月，`E_MV_FR_*_M*.xls` / `CPE_MV_FR_*_M*.xlsx` 等 | 工作表 `1`，Visitor Arrivals by Issuing Place of Travel Document。取该月第一组数据中的对应年份列，以及 Total 和七个客源标签。 | 人次 |
| Package Tours and Hotel Occupancy Rate | 90 月，`E_EOH_FR_*_M*.xls` / `CPE_EOH_FR_*_M*.xlsx` 等 | 工作表 `4` 或 `6`，Occupancy Rate by Classification of Establishments。取当月入住率区块的发布年份列，总数和二至五星级。 | % |
| Package Tours and Hotel Occupancy Rate，季度表 | 30 季，`E_EOH_FR_*_Q*.xls` / `CPE_EOH_FR_*_Q*.xlsx` 等 | 工作表 `4` 或 `6`，同一主题。取当季入住率区块的发布年份列，总数和二至五星级。 | % |
| Retail Trade Survey / Retail Sales Survey | 30 季，`E_INCR_FR_*_Q*.xls` / `.xlsx` | 工作表 `1`，Value of Retail Sales。按年份与 Q1–Q4 取 Total 和六个零售行业的现价销售额。 | 百万澳门元 |

末期样例可逐格核对。2026 年 6 月游客文件 `CPE_MV_FR_2026_M06.xlsx` 的 `1!E10` 为 2,801,152 人次。酒店月报 `CPE_EOH_FR_2026_M06.xlsx` 的 `6!E10` 为 85.8%。酒店季报 `CPE_EOH_FR_2026_Q2.xlsx` 的 `6!E10` 为 88.6%。零售 `E_INCR_FR_2026_Q2.xlsx` 的 `1!G6` 为 17,964 百万澳门元。完整输入源可按文件名与清单联查。

## quarterly_panel.csv

| 字段 | 定义 | 单位 |
|---|---|---|
| `quarter` | 公历年和季度，如 2026Q2 | YYYYQn |
| `visitor_arrivals` | 当季三个月的 DSEC 入境旅客总数相加。重复到访计作不同人次。 | 人次 |
| `hotel_occupancy_pct` | DSEC 同系列直接公布的当季酒店业场所客房平均入住率，总数。 | % |
| `retail_sales_mop_mn` | DSEC 当季名义零售销售额总数，采用归档发布期内最近一版有效数值。 | 百万澳门元 |
| 每个核心字段加 `_index` | 该季度值 ÷ 该指标 2019 年四个季度值的等权平均 × 100。 | 指数点 |
| 每个核心字段加 `_same_quarter_index` | 该季度值 ÷ 该指标 2019 年相同季度的值 × 100。 | 指数点 |

## 分类表与核查表

- `visitor_market_quarterly.csv` 中的 `mainland_china`、`hong_kong`、`taiwan`、`south_korea`、`philippines`、`japan`、`usa` 分别为中国内地、香港特区、台湾地区、韩国、菲律宾、日本及美国，按**旅行证件签发地**统计，单位为人次。
- `hotel_class_quarterly.csv` 中的 `2_star` 至 `5_star` 为相应星级酒店的官方季度客房入住率，单位为百分比。
- `retail_category_quarterly.csv` 中的 `adults_clothing`、`communication_equipment`、`cosmetics`、`leather_goods`、`motor_vehicles`、`watches_jewellery` 分别为成人服装、通讯设备、化妆品及卫生用品、皮具、汽车、钟表及珠宝，单位为百万澳门元。三个分类表的指数各自使用该类别的 2019 基准。
- `*_observations.csv` 包含 `period`（统计期）、`category`（标准类别键）、`value`（按来源单位）、`status`（提取状态）、`source_sheet`、`source_cell`、`source_label`、`source_file`、`release_period`（源文件发布期标签）。`retail_vintages.csv` 保留同季度在多期发布中出现的记录。
- `hotel_aggregation_check.csv` 逐季保存各类别的官方入住率（`_dsec_pct`）、三个月等权均值（`_monthly_mean_pct`）以及后者减前者（`_monthly_mean_minus_dsec_pp`，百分点）。
- `quality_status_counts.csv` 按系列、类别和提取状态计数。源表表示绝对零值的游客破折号可转换为 0。缺失或不可读值保留为空，状态字段记录原因。本次选中字段全部为数值。
