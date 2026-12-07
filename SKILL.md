---
name: ppt-creater-dux
display_name_zh: 统一演示文稿
display_name_en: Unified Deck
description: "创建、理解与编辑原生 PowerPoint 演示文稿。适用于根据主题、大纲、文档、数据或参考稿生成 16:9 PPTX；读取已有 PPT 并回答问题；改字、改版、增删页、调整图表与备注。内置中文场景、设计系统与硬指标门禁。触发词：做PPT、生成PPT、改PPT、看这份PPT、这一页讲什么、ppt、pptx、幻灯片、deck。"
version: 1.0.0
---

# 统一演示文稿（ppt-creater-dux）

一个 skill，一条主路线：**office MCP 起草 + 可选 WPS 精修**。起草、读取、编辑、校验默认用 office 工具；交付对象以 WPS 为主时，在 G4 后追加 WPS 精修，不引入 slidep 或第二套生成器。

## 0. 边界

- 新建稿：1280×720 px（16:9）；已有稿保持原尺寸。
- 只做原生 PPTX：文本、形状、图片、原生图表、原生表格、SmartArt、备注。
- v1 不创建可复用模板库；WPS 精修可套用现有母版/版式。渐变、SVG、自定义几何、图片转 PPT、TTS/MP4 不在范围内，遇到直接说明。
- 交付对象以 WPS 为主（`brief.target_app = "wps"`）时，G4 后跑 G5 WPS 精修；office 文件保留为底稿。
- 素材必须落成本地 PNG/JPEG/GIF；远程 URL 不直接进页面。

## 1. 路由

| 任务 | 流程 |
|---|---|
| 新建 | Brief → Plan → Render → Verify → Deliver |
| 理解 / 问答 | Read |
| 改字 / 改版 / 改图表 | Read → Edit → Verify → Save |
| 增删页 / 换序 / 重组 | Read → Inventory → Replace/Append → Verify → Save |

## 2. 阅读入口

| 想要的信息 | 工具 |
|---|---|
| 页数、尺寸、revision、能力、节 | `read_context` |
| 全量正文、表格文字、样式 | `read_text`（需要颜色/加粗时带 `includeTextStyles`） |
| 单页布局、元素 ID、坐标、备注、图表数据 | `read_slide` |
| 单个对象的字体/段落/文本框属性 | `read_slide` 带 `textFormatElementId` |
| 导出稿内图片看内容 | `export_image` |
| 重组后的源稿覆盖检查 | `check_source_map` |

用户可见页码从 1 开始；工具里的 `slideIndex` 从 0 开始。

## 3. 五步流水线

### G0 Brief

产物 `brief.json`：`topic / audience / goal / pages / language / sources / delivery`。

- 六项齐全才开工；缺项只问一轮，能推断的直接采用。
- 页数：用户指定则精确遵守；未指定默认 10–15 页并说明理由。
- 每个数字、结论必须能指回 brief 或源稿；无来源不编。
- 详细字段与澄清规则读 [references/brief.md](references/brief.md)。

### G1 Plan

产物 `deck_plan.json` 与 `design_lock.json`。

1. 查 [references/scenarios-cn.md](references/scenarios-cn.md) 定场景。
2. 查 [references/narrative.md](references/narrative.md) 定叙事模式与页面角色。
3. 查 [references/design-system.md](references/design-system.md) 定色板、字体、版式。
4. 标题、`message`、`core_hook` 过 [references/tone.md](references/tone.md)：标题是结论，不写引导句/栏目名。
5. 写 `design_lock.json`：色板、字体、字阶、版式集、密度、图片规则。后续每页对照它，防止漂移。
6. 用 [templates/outline.schema.json](templates/outline.schema.json) 校验结构。

G1 通过标准：

- 页数锁定；每页有 `role / layout / title / message`。
- 相邻内容页版式不重复；封面/内容/数据/结尾各至少 2 个可用变体。
- 每页只承载一个核心信息；数据页写明指标名与数值。
- 标题是结论；没有引导句、元说明、空泛商业词。
- 图片页写明 `image` 本地路径或 `image_query`；拿不到就改为文字/形状。

### G2 Render

工具序列：

```text
begin_deck（封面页）→ set_plan → put_page（第 2 页起）→ apply_ops（图表/表格/备注）→ check_deck → save_document
```

- 首次调用给绝对 `path`；`begin_deck` 用封面 PageSpec 建第一页。
- 每次写带 `expectedRevision` 与 `operationId`；`put_page` 用 `slideIndex == 当前页数` 追加，小于则替换。
- 原生图表/表格/备注用 `apply_ops`，不要用形状画标准图表。
- 图片用 `put_image` 或 PageSpec 的 `imageFiles` 映射本地文件。
- 每页文案过 [references/tone.md](references/tone.md)：删引导句/元说明/空泛词，标题写结论。
- 每页提交前按 [references/page-spec.md](references/page-spec.md) 的容量算式自检；失败用同一 `slideIndex` 重写，单页最多 2 次，之后减内容或换版式。

### G3 Verify

三件事都过才算通过：

1. `check_deck` 带 `requirements`：页数、指定页的图表/表格/备注。
2. `python scripts/deck_metrics.py <pptx> --json --tone`：字号、重复句、图片比例、越界、对比度、AI 语气。Windows 上先确认 `python` 是真实解释器；若指向 WindowsApps 垫片，改用真实 `python.exe` 的完整路径。`AI_TONE_*` warning 逐条判断，能改就改，保留要写明理由。
3. 有源稿时 `check_source_map`；高风险稿用 `scripts/export_preview.ps1` 导出逐页 PNG 目检。

失败时按归属层修：内容问题改文案，样式问题改 `design_lock`，几何问题改 PageSpec；修完重跑 G3。

### G4 Deliver

`save_document` 必须返回 `saved:true` 且重开验证通过。报告绝对路径、页数、检查结论；不要声称做过视觉检查，除非真的导出了页面并看过。

### G5 WPS 精修（仅 `target_app = "wps"`）

office 底稿保存后，用 WPS MCP 另存一版 `*-wps.pptx`，只做排版精修，不改文案、数字、页序。

```text
wps_documents/open → 盘点（slides/fonts/charts/tables）→ 字体/图表轴/表格样式/对齐 → 关键页 preview → save → close
```

WP0–WP3 门禁：

- **WP0**：office 底稿 `saved:true`；WPS `wps` ready，`wpp` registered；同一文件无其他写者。
- **WP1**：页数与 `requirements.slideCount` 一致；图表/表格/备注数量与底稿一致。
- **WP2**：导入稿先显式设字体与文本帧边距；中文标题无孤字；图表轴刻度 ≤8；表头可见；无溢出/遮挡。
- **WP3**：关键页 preview 通过；内容零漂移；另存文件落盘；`deck_metrics.py` errors=0；关闭后无 `~$` 锁文件。

详细步骤读 [references/wps-polish.md](references/wps-polish.md)。

## 4. 硬指标（摘要）

| 类别 | 阈值 |
|---|---|
| 字号 | 正文 16–22pt；标题 32–48pt；KPI ≤80pt；任何文本 ≥12pt |
| 密度 | 正文 240–320 字/页；>360 拆页；<120 合并 |
| 版式 | 相邻内容页不重复；每类 ≥2 变体；封面有视觉锚点 |
| 颜色 | 1 主 + 1 辅；纯色；正文对比度 ≥4.5:1 |
| 几何 | 页边 ≥48px；文字距卡片边 ≥8px；标题-副标题 ≥20px；同列堆叠 ≥5px |
| 文本容量 | 行高≈字号×1.8px；CJK 宽≈字号×1.35px；Latin≈字号×0.7px；框高=行数×行高+1 行 |
| 图片 | 本地 PNG/JPEG/GIF；比例偏差 ≤15%；居中裁剪 |
| 图表/表格 | 原生对象；轴标题带单位；表格 ≤6 列、≤8 行 |
| 备注 | 内容页 2–5 句；封面/结尾 1–2 句 |
| 一致性 | 重复句=0；数字/单位/名称跨页一致 |
| AI 语气 | 引导句/元说明/空泛商业词/套路对偶/空泛结尾 | 0（逐条人工确认） |
| WPS 精修 | 关键页预览通过；内容零漂移 | 0 内容改动 |

完整判定与失败动作读 [references/quality-gates.md](references/quality-gates.md)。

## 5. 文案红线

- 标题之下直接进内容；不写“以下 / 下面 / 接下来 / 本页 / 本章将”。
- 不写“供参考 / 详见下文 / 本页只列问题”这类元说明。
- 数据必须落判断；一句话全篇只出现一次。
- 不编数字；无来源就删，或标“待确认”。
- 完整黑名单、正反例与改写顺序见 [references/tone.md](references/tone.md)。

## 6. 单一写者

- 同一 pptx 同一时间只允许一个流程写。
- 改稿前先 `read_context` 拿最新 revision；写入用最新 revision 与同一个 `operationId` 重试。
- 保存失败保留草稿并报告，不覆盖原文件。
- 跨流程交接前先 `save_document`；在文件旁留一份 `.bak` 再交给其他工具。
- WPS 精修前先保存 office 底稿；WPS 保存关闭后再跑指标复检。

## 7. 参考文件

| 何时读 | 文件 |
|---|---|
| G0 | [references/brief.md](references/brief.md) |
| G1 | [references/narrative.md](references/narrative.md)、[references/scenarios-cn.md](references/scenarios-cn.md)、[references/design-system.md](references/design-system.md)、[references/tone.md](references/tone.md) |
| G2 | [references/page-spec.md](references/page-spec.md)、[references/tone.md](references/tone.md) |
| Read / Edit | [references/edit-read.md](references/edit-read.md) |
| G3 / G4 | [references/quality-gates.md](references/quality-gates.md)、[references/tone.md](references/tone.md) |
| G5 WPS 精修 | [references/wps-polish.md](references/wps-polish.md) |
| 可选 | [scripts/deck_metrics.py](scripts/deck_metrics.py)、[scripts/export_preview.ps1](scripts/export_preview.ps1)、[templates/style-tokens.json](templates/style-tokens.json) |
