# 设计系统：色板、字阶、版式

G1 的产物 `design_lock.json` 必须落到具体值。之后每页只允许在锁内取用；要改先改锁，再改页。

## 1. 画布与网格

- 新稿 1280×720 px；已有稿按 `read_context.pageCanvas`，不拉伸。
- 页边 ≥48 px；主内容区 1184×624。
- 4 列网格，列宽 272 px，槽 24 px；需要更细时用 8 列。
- 标题区 y=48–160；正文区 y=180–640；页脚 y=672。

## 2. 字阶

| 角色 | 字号 | 用途 |
|---|---|---|
| KPI | 64–80pt | 单页核心数字 |
| H1 | 40–48pt | 封面、章节页主标题 |
| H2 | 28–32pt | 内容页标题 |
| H3 | 20–22pt | 卡片/分区小标题 |
| Body | 16–18pt | 正文 |
| Caption | 12–14pt | 图注、来源、页脚 |

- 任何正文不得低于 12pt；低于就删字、拆页或换版式。
- 一页最多 3 级字号；不要 5 种字号混排。
- 中文正文行距 1.5–1.7；英文 1.3–1.5。

## 3. 颜色规则

- 一套 deck 只用 **1 个主强调 + 1 个辅助强调**；对比多个对象时用名称/位置/字重区分，不换色。
- 纯色填充；不用渐变、不用透明度叠色（PageSpec 支持 alpha，但设计上少用）。
- 正文与背景对比度 ≥4.5:1；大字号 ≥3:1。
- 状态色（好/中/差）只在数据页用，且配文字标签，不只靠颜色。

## 4. 十种视觉风格

| id | 适用 | 背景 | 强调 | 版式倾向 |
|---|---|---|---|---|
| `consulting` | 工作汇报、方案 | 白/浅灰 `#F7F8FA` | 深蓝 `#1F3A5F` + 橙 `#E07A2F` | 结论标题 + 左文右图 + 数据条 |
| `data-journalism` | 数据复盘、投研 | 白 `#FFFFFF` | 墨黑 `#111827` + 红 `#D64545` | 大图表 + 小结论 + 注释 |
| `academic` | 答辩、科研 | 白 `#FFFFFF` | 蓝 `#245B91` | 标题 + 单栏论证 + 图表 |
| `swiss-minimal` | 通用、技术 | 白 `#FAFAF8` | 黑 `#161616` + 红 `#E63946` | 强网格、大字、留白 |
| `red-gold` | 政务、国企 | 深红 `#8C1D18` | 金 `#C9A227` | 居中对称、大标题、稳重 |
| `editorial` | 品牌、观点 | 米白 `#F4F1EA` | 墨绿 `#2F4F3E` | 大标题、图文混排、引文 |
| `photo-editorial` | 品牌故事、发布 | 深灰 `#1C1C1C` | 白 + 品牌色 | 满幅图 + 压字 + 大留白 |
| `dark-tech` | 产品、科技提案 | 深蓝黑 `#0B1220` | 青 `#38BDF8` + 紫 `#8B5CF6` | 深色卡片、细线、数据发光感 |
| `soft-rounded` | 教学、内部培训 | 浅米 `#FBF7F0` | 珊瑚 `#E76F51` + 蓝 `#2A6F97` | 圆角卡片、温和分栏 |
| `warm-brand` | 消费品牌、招商 | 暖白 `#FFF9F2` | 砖红 `#B5533C` + 橄榄 `#6B7A4F` | 大图 + 色块 + 手写感标题 |

选择规则：先看场景默认风格（见 `scenarios-cn.md`），再看品牌色；用户给了品牌色就以品牌色为主，风格只决定版式与字体气质。

## 5. 字体

- 中文标题：思源黑体 / 阿里巴巴普惠体 / 系统黑体；中文正文同族，避免标题正文两种气质冲突。
- 英文标题：Inter / Helvetica Neue / Arial；正文同族。
- 学术可用宋体标题 + 黑体正文；政务可用思源宋体标题。
- 一套 deck 最多 2 个字体族；不混用三种以上。

## 6. 十二个版式

坐标是 1280×720 下的建议值；可在 ±16 px 内微调。

### 封面

1. `cover_typography_hero`：纯文字。
   - 主标题 x=96 y=200 w=900 h=180，64–80pt。
   - 副标题 x=96 y=400 w=760 h=60，22–24pt。
   - 底部信息 x=96 y=600 w=900 h=40，12–14pt。
   - 右侧放一个大色块或大数字做锚点，不铺满。
2. `cover_split_color`：左 58% 色块，右 42% 文字。
   - 左块 x=0 y=0 w=742 h=720；右文字 x=800 y=180 w=400。
3. `cover_split_image`：左文右图。
   - 文字 x=96 y=180 w=480；图片 x=640 y=0 w=640 h=720，居中裁剪。

### 内容

4. `content_left_text_right_image`：标题通栏；左文 55%，右图 40%。
5. `content_aligned_columns`：2–3 列并列；每列宽 360–560，列间槽 32。
6. `content_hero_big_number`：左侧大数字 64–80pt + 一句判断；右侧 2–3 行解释。
7. `content_two_column_comparison`：左右对照；中间留 24 px 空隙，不加竖线。
8. `content_timeline_horizontal`：4–5 个节点；节点用圆点 + 短标签，连线用 2 px 线。
9. `content_full_image_text_overlay`：满幅图 + 深色蒙层 + 左下文字；蒙层 alpha 40–60%。

### 数据

10. `data_chart_with_insight`：左图表 62%，右结论 30%；结论写“所以呢”，不复述数值。
11. `data_metric_strip`：3–4 个 KPI 横向排列；每个 KPI = 数字 + 指标名 + 变化。

### 结尾

12. `closing_cta`：居中标题 + 一句行动 + 联系方式；背景可用主色，不用满幅照片。

## 7. 反 AI 味规则

- 不在卡片左侧/顶部加细色条；层级用底色、字重、字号表达。
- 不做彩虹卡片；多对象用同一强调色。
- 不加装饰角块、短线、无意义图标。
- 封面不能只有“标题 + 副标题”一行；必须有视觉锚点。
- 不用 emoji；不用“XX%”“待补充”占位符。
- 不把每页都做成“形状 + 粗标题 + 说明”的清单。

## 8. design_lock.json

```json
{
  "scenario": "work-report",
  "mode": "briefing",
  "style": "consulting",
  "palette": {
    "bg": "#F7F8FA",
    "surface": "#FFFFFF",
    "text": "#1F2933",
    "muted": "#5B6770",
    "primary": "#1F3A5F",
    "secondary": "#E07A2F"
  },
  "fonts": {"cjkTitle": "思源黑体", "latinTitle": "Inter", "body": "思源黑体"},
  "sizes": {"kpi": 72, "h1": 44, "h2": 30, "h3": 21, "body": 18, "caption": 13},
  "layouts": ["cover_split_color", "content_left_text_right_image", "data_chart_with_insight", "closing_cta"],
  "density": {"content_max_cjk": 320, "min_body_pt": 16},
  "image_rules": {"local_only": true, "aspect_tolerance": 0.15, "max_hero_per_page": 1}
}
```

## 9. 参考稿复用

用户给参考 deck 时：

1. `read_context(includeReferenceLayout: true)` 读取标题框、背景、装饰与页型。
2. 只复用**结构与视觉语言**：标题位置、页边、色板、页脚；内容全部重写。
3. 参考稿里的图片只提供位置，不自动复用；要复用就把真实文件取出来。
4. 参考稿与 `design_lock` 冲突时，以用户明确要求为准；没要求就以参考稿为准。
