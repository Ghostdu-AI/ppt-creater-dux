# PageSpec：一页怎么写

G2 的每一页都按本文件自检。PageSpec 只描述文本、形状、图片；原生图表/表格/备注用 `apply_ops` 后加。

## 1. 画布与单位

- 新建稿 1280×720 px；已有稿用 `read_context.pageCanvas`，保持原尺寸。
- 几何 `x/y/w/h` 用 px，整数，原点左上；不得越界、不得负坐标。
- 字号、线宽、段后距用 pt；与 px 不混算。
- 绘制顺序即数组顺序：背景/装饰 → 图片 → 文字。文字永远最后，不能被形状压住。

## 2. 硬上限

- 单页 PageSpec ≤192 个元素、≤64,000 字符。
- 超出时先 `put_page` 建页面，再用 `apply_ops` 分批追加，每批 ≤50 个操作。
- 图片用 `put_image` 追加。

## 3. 文本容量算式

PageSpec 文本框**没有内边距**，左上角就是第一个字的位置。必须按内容定框，不能先画框再塞字。

```text
行高(px)      ≈ 字号(pt) × 1.8 × (lineSpacingPct / 110)
CJK 字宽(px)  ≈ 字号(pt) × 1.35
Latin 字宽(px)≈ 字号(pt) × 0.7
行数          = ceil((CJK字数×CJK宽 + Latin字数×Latin宽) / 框宽)
框高          = 行数 × 行高 + 1 行余量
```

示例：18pt 正文，框宽 520 px，中文 96 字：

- CJK 宽 ≈ 24.3 px；每行 ≈ 21 字；行数 ≈ 5；行高 ≈ 32.4 px；框高 ≈ 5×32.4+32.4 ≈ 195 px。

规则：

- 框高不足 → 先删字或拆页，最后才降字号；正文不低于 16pt。
- 中英混排分别算两部分再加总。
- 段落之间加 `spaceAfterPt`，但计入总高。
- 标题与副标题间距 ≥20 px；同列文本块间距 ≥5 px；文字距卡片边 ≥8 px。

## 4. 元素类型

### 形状

```json
{"type":"shape","shape":"roundRect","x":80,"y":120,"w":360,"h":200,
 "fill":"#FFFFFF","stroke":{"color":"#D9DEE5","widthPt":1}}
```

允许的 `shape`：`rect`、`roundRect`、`ellipse`、`triangle`、`rightArrow`、`leftArrow`、`upArrow`、`downArrow`、`chevron`、`diamond`、`parallelogram`、`trapezoid`、`hexagon`、`pentagon`、`pie`、`donut`、`star5`、`heart`、`cloud`、`line`、`lineArrow`。

- `line`/`lineArrow` 画框内对角线，必须给 `stroke`；水平细线 = 高 1 px 的框。
- 填充用 `#RRGGBB` 或 `#RRGGBBAA`；纯色，不用渐变。
- 卡片圆角：`adjustments":{"adj":5000}`（5%）到 `25000`（25%）。
- 饼图角度：`adj1/adj2`，单位 1/60000 度；整圆用 `0,0` 或四组标准值。

### 文本

```json
{"type":"text","x":80,"y":60,"w":800,"h":90,"valign":"top",
 "paragraphs":[{"align":"left","lineSpacingPct":110,"spaceAfterPt":6,
   "runs":[{"text":"结论先行","sizePt":18,"bold":true,"color":"#1F2933"}]}]}
```

- 一段可混多个 run：大数字 + 小单位、加粗关键词 + 常规说明。
- `bullet:true` 才加项目符号；不要手动敲“•”。
- 继承字体时只写 `latinFont`/`eaFont`/`csFont` 中确实要覆盖的槽位。
- 不在同一页混超过 3 级字号。

### 图片

```json
{"type":"image","url":"file:///abs/cover.png","x":640,"y":0,"w":640,"h":720}
```

- 只接受本地 PNG/JPEG/GIF；远程 URL 必须先用 `imageFiles` 映射到本地文件。
- 引擎按 `object-fit: cover` 居中裁剪；容器宽高比与图片偏差 ≤15%。
- 分辨率：短边 ≥ 800 px；满幅图短边 ≥ 1200 px。
- 图片角色：`hero`（每页最多 1 张）、`evidence`（截图/照片，可多）、`atmosphere`（背景，配蒙层）。
- 图片里不要烘焙正文；需要文字就原生叠字。

## 5. 原生图表

标准图表用 `apply_ops` 的 `addChart`，不要用形状画。

```json
{"op":"addChart","target":{"slide":0},"kind":"bar","barDir":"col",
 "categories":["Q1","Q2","Q3","Q4"],
 "series":[{"name":"营收","values":[30,45,52,61]}],
 "offset":{"x":762000,"y":1714500,"cx":5334000,"cy":3810000},
 "dataSource":"document"}
```

- 柱状图 = `kind:"bar"` + `barDir:"col"`；条形图 = `kind:"bar"` + `barDir:"bar"`。`kind` 没有 `column`。
- `dataSource` 只能取 `user` / `document` / `search` / `sample`；具体文件名放 brief/outline，不放进操作。
- 上面只是 `apply_ops.operations` 的一项；整次调用还要 `expectedRevision` 和 `operationId`。
- `kind` 取值：`bar`、`barStacked`、`barPercentStacked`、`line`、`area`、`pie`、`doughnut`、`scatter`、`bubble`、`radar`、`comboBarLine`、`pie3D`、`bar3D`。
- 值域窄（如 92–96）不要用自动坐标轴：改 0 基线、KPI 数字或表格；`dataLabels:true` 时优先用标签，轴刻度仍挤成梯子就换表格。
- 轴标题必须带单位：`{"catAxisTitle":"季度","valAxisTitle":"营收（亿元）"}`。
- 每个数据系列/图表必须给 `dataSource`，与 brief/源稿一致。
- 饼图/圆环：图例或标签必须能看出“类别—颜色—数值”的对应。
- 数据标签只在需要精确读数时开；否则保留坐标轴。
- 样式用 `setChart`，先 `read_slide.charts` 拿图表 ID。
- 一张图最多 6 个类别、5 个系列；超了拆图或换表。

## 6. 原生表格

```json
{"op":"addTable","target":{"slide":0},"rows":4,"cols":3,
 "offset":{"x":762000,"y":1714500,"cx":5334000,"cy":1905000}}
```

- `addTable` 没有 `dataSource` 字段；数据来源放在 brief/outline。
- ≤6 列、≤8 行；超了拆表或改图表。
- 必须有表头行；数字右对齐，文字左对齐。
- 单元格编辑用 `load_guide(topic="ops", group="table")` 后 `apply_ops`。
- 表内文字 ≥12pt；表头加粗。

## 7. 备注

- 用户要求或大纲承诺时，用 `setNotes` 给每一页写备注。
- 内容页 2–5 句；封面/章节/结尾 1–2 句。
- 备注是口语稿，不是页面文字的复述；不写“本页介绍……”。
- 备注里的数字必须与页面一致。

## 8. SmartArt / 结构图

- 流程、层级、循环优先用 SmartArt：`apply_ops` 的 `addSmartArt`，产物是可编辑的分组形状。
- 节点文字 ≤12 字/个；节点数 3–6 个；超了拆成两页。
- 复杂拓扑（交叉、回环）用形状 + 连线手绘，不用 SmartArt 硬套。

## 9. G2 单页自检

提交前逐项过：

- [ ] 元素 ≤192、字符 ≤64k；坐标全部在画布内。
- [ ] 每个文本框按容量算式留了余量；没有溢出/重叠。
- [ ] 字号在锁内；正文 ≥16pt；没有 <12pt 的正文。
- [ ] 颜色来自 `design_lock`；只有 1 主 + 1 辅强调。
- [ ] 图片本地存在；比例偏差 ≤15%；没有远程 URL。
- [ ] 图表/表格是原生对象；有单位、有 `dataSource`。
- [ ] 标题是结论；页面只服务一个 `message`。
- [ ] 文案过 `tone.md`：无引导句/元说明/空泛商业词/套路对偶。
- [ ] 没有占位符、emoji、装饰性细色条。
