# 中文场景预设

先判场景，再用默认模式/风格/密度。命中多个时按“最具体的用途”选一个，不叠加。

## 1. 场景 × 模式 × 风格

| 场景 id | 典型用途 | 模式 | 默认风格 | 密度 |
|---|---|---|---|---|
| `work-report` | 周报/月报/季报/年终、述职、OKR 复盘、经营分析 | briefing | consulting / data-journalism | 中高 |
| `academic` | 开题、中期、答辩、结题、文献综述 | pyramid | academic / swiss-minimal | 中 |
| `gov` | 党政、国企、党课、表彰 | briefing | red-gold | 中 |
| `investment` | 行业研究、公司深度、投委会、尽调 | pyramid | consulting / data-journalism | 高 |
| `personal` | 求职、职业交流、校园破冰、人物介绍 | narrative | editorial / soft-rounded | 低中 |
| `teaching` | 中小学新授/复习/习题课、微课 | instructional | soft-rounded / swiss-minimal | 中高 |
| `brand` | 品牌故事、品牌手册、视觉提案 | narrative | photo-editorial / editorial | 低 |
| `proposal` | 商业计划书、融资路演、销售提案、比稿 | showcase | dark-tech / editorial | 中高 |

判断规则：

- 有“汇报/复盘/达成/述职” → `work-report`。
- 有“答辩/论文/课题/文献” → `academic`。
- 有“党委/支部/国企/政务/表彰” → `gov`。
- 有“投研/估值/尽调/投委会/行业研究” → `investment`。
- 有“自我介绍/竞聘/人物分享” → `personal`。
- 有“课件/教案/上课/知识点” → `teaching`。
- 有“品牌故事/品牌手册/视觉提案” → `brand`。
- 有“BP/路演/招商/比稿/销售提案” → `proposal`。

## 2. 工作汇报 `work-report`

- 页面骨架：封面 → 结论摘要 → 目标 vs 实际 → 3 个关键发现 → 问题与原因 → Q4 动作 → 资源/负责人 → 结尾。
- 标题写判断，例如“华东区完成 92%，差在两家旗舰店”，不写“经营情况”。
- 每页数据必须带口径、时间、单位；同比/环比不能省。
- 常用版式：`data_metric_strip`、`data_chart_with_insight`、`content_left_text_right_image`。
- 常见翻车：只摆数字不给判断；把周报写成流水账；每页都是三张卡。

## 3. 学术答辩 `academic`

- 页面骨架：封面 → 研究问题 → 文献缺口 → 方法 → 结果 → 讨论 → 局限 → 结论。
- 一页一个论证；图表优先于文字；引用标注来源。
- 常用版式：`content_aligned_columns`、`data_chart_with_insight`、`content_two_column_comparison`。
- 常见翻车：背景铺太长；方法页没有图；结论超出数据。

## 4. 政务红金 `gov`

- 页面骨架：封面 → 精神/政策依据 → 工作成效 → 典型做法 → 下一步 → 结尾。
- 用语稳重，少用网络词；标题可对仗，但不空喊。
- 红金是强调色，不是满屏红；正文仍要高对比可读。
- 常用版式：`cover_split_color`、`content_aligned_columns`、`data_metric_strip`。
- 常见翻车：金色文字压红底导致不可读；每页都放徽标。

## 5. 投资分析 `investment`

- 页面骨架：封面 → 投资摘要 → 行业 → 公司/资产 → 财务 → 估值 → 风险 → 结论。
- 每个判断配证据；假设单独列出；估值给区间不给单点。
- 常用版式：`data_chart_with_insight`、`content_two_column_comparison`、`content_timeline_horizontal`。
- 常见翻车：只给结论不给假设；图表无单位；风险页缺失。

## 6. 个人介绍 `personal`

- 页面骨架：封面 → 一句话定位 → 3 段经历 → 能力证据 → 为什么是我 → 结尾。
- 具体优于形容：写“把 3 人团队做到 30 人”，不写“具备领导力”。
- 常用版式：`cover_typography_hero`、`content_hero_big_number`、`content_timeline_horizontal`。
- 常见翻车：形容词堆砌；时间线没有结果；照片与文字抢焦点。

## 7. 教学课件 `teaching`

- 页面骨架：封面 → 学习目标 → 旧知回顾 → 新概念 → 例题 → 练习 → 小结 → 作业。
- 一页一个知识点；例题步骤完整；练习给答案页。
- 常用版式：`content_aligned_columns`、`content_timeline_horizontal`、`content_hero_big_number`。
- 常见翻车：一页塞三个知识点；字号太小；动画/颜色干扰理解。

## 8. 品牌故事 `brand`

- 页面骨架：封面 → 起点/冲突 → 转折 → 价值主张 → 证据/产品 → 愿景 → 结尾。
- 大图、大留白、少字；一句话只出现一次。
- 常用版式：`cover_split_image`、`content_full_image_text_overlay`、`closing_cta`。
- 常见翻车：图库感太强；文案空泛；每页都满幅图导致疲劳。

## 9. 商业提案 `proposal`

- 页面骨架：封面 → 痛点 → 方案 → 证据 → 差异 → 报价/合作方式 → 下一步。
- 对外有戏剧感，但证据要硬；价格页清楚，不藏。
- 常用版式：`cover_split_color`、`content_left_text_right_image`、`data_metric_strip`。
- 常见翻车：只讲愿景不讲交付；证据页全是 logo；报价页含糊。

## 10. 场景覆盖检查

G1 结束时问自己：

- 这个 deck 最像上面哪一个？默认值是否合理？
- 有没有用户明确要求覆盖默认（品牌色、页数、必须保留的页）？
- 场景的“常见翻车”是否已经规避？
