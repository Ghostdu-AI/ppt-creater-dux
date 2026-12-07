# 质量门禁与硬指标

G3 不是“再看一眼”，而是逐项签名。任何一项不过，都不进入交付。

## 1. 硬指标全表

| # | 类别 | 指标 | 阈值 | 判定 |
|---|---|---|---|---|
| 1 | 页数 | 用户指定 | 精确相等 | error |
| 2 | 字号 | 正文 | 16–22pt | error（<16 warning，<12 error） |
| 3 | 字号 | 标题 | 32–48pt | warning |
| 4 | 字号 | KPI | ≤80pt | warning |
| 5 | 字号 | 任何文本 | ≥12pt | error（页脚/页码除外） |
| 6 | 密度 | 正文中文字符 | 240–320/页 | >360 warning，<120 warning |
| 7 | 版式 | 相邻内容页 | 不同 layout | error |
| 8 | 版式 | 每类变体 | ≥2 | warning |
| 9 | 颜色 | 强调色 | 1 主 + 1 辅 | warning |
| 10 | 颜色 | 正文对比度 | ≥4.5:1 | error（可读性） |
| 11 | 几何 | 页边 | ≥48px | warning |
| 12 | 几何 | 文字-卡片边 | ≥8px | warning |
| 13 | 几何 | 标题-副标题 | ≥20px | warning |
| 14 | 几何 | 同列堆叠 | ≥5px | warning |
| 15 | 几何 | 越界/负坐标 | 0 | error |
| 16 | 文本 | 溢出/重叠 | 0 | error |
| 17 | 图片 | 来源 | 本地 PNG/JPEG/GIF | error |
| 18 | 图片 | 宽高比偏差 | ≤15% | error |
| 19 | 图片 | 短边分辨率 | ≥800px（满幅≥1200px） | warning |
| 20 | 图表 | 原生对象 | addChart | error |
| 21 | 图表 | 轴标题/单位 | 必填 | warning |
| 22 | 图表 | dataSource | 必填 | warning |
| 23 | 表格 | 原生对象 | addTable | error |
| 24 | 表格 | 规模 | ≤6 列、≤8 行 | warning |
| 25 | 备注 | 内容页句数 | 2–5 | warning |
| 26 | 备注 | 封面/结尾句数 | 1–2 | warning |
| 27 | 一致性 | 重复句 | 0 | ≥20 字重复 error；12–19 字 warning |
| 28 | 一致性 | 数字/单位/名称 | 跨页一致 | error |
| 29 | 事实 | 数字溯源 | 100% 可指回来源 | error |
| 30 | 反 AI | 占位/emoji/装饰条 | 0 | warning |
| 31 | AI 语气 | 引导句/元说明/空泛商业词/套路对偶/空泛结尾 | 0（逐条人工确认） | warning |
| 32 | WPS 交付 | 关键页预览通过；内容零漂移 | 0 内容改动 | error |

## 2. G0–G4 判定

### G0 Brief

- 六项字段齐全；页数、语言确定。
- 无来源时明确“不编数字”。
- 通过后才写 `brief.json`。

### G1 Plan

- `deck_plan.json` 通过 `templates/outline.schema.json`。
- 页数锁定；每页有 `role/layout/title/message`。
- 场景/模式/风格与 `scenarios-cn.md`、`narrative.md` 的选择一致。
- 相邻内容页 layout 不同；每类 ≥2 变体。
- `design_lock.json` 有具体 hex、字体名、字阶、版式集。
- 标题、`message`、`core_hook` 过 `tone.md`：标题是结论，没有引导句/元说明/空泛商业词。
- 图片页写本地路径或 `image_query`；拿不到就改文字/形状。

### G2 Page

- PageSpec 结构合法；元素/字符不超限。
- 逐项跑 `page-spec.md` 的容量算式与 G2 自检。
- 页面文案过 `tone.md`：删引导句/元说明/空泛词，标题写结论。
- 图片文件存在；比例偏差 ≤15%。
- 图表/表格在 `apply_ops` 后能用 `read_slide` 读回。
- 失败：同 `slideIndex` 重写；单页最多 2 次；之后减内容或换版式。

### G3 Deck

三路证据缺一不可：

1. **结构**：`check_deck` 带 `requirements`。
2. **指标**：`python scripts/deck_metrics.py <pptx> --json --tone`。
3. **覆盖**：有源稿时 `check_source_map`；高风险稿加 `export_preview.ps1` 目检。

补充：

- 图表轴刻度 >8 个或挤成梯子时，改 0 基线、KPI 数字或表格；不要只缩小字号。
- `check_deck` 的 audit 消息要逐条处理；`no_issues_reported` 不等于视觉通过。
- 看过预览再交付；溢出、遮挡、图片裁切、留白、版式雷同是结构检查容易漏的。

### G4 Deliver

- `save_document` 返回 `saved:true`。
- 重开验证通过；页数/页序/requirements 未被保存过程改变。
- 报告绝对路径、页数、错误/警告、未解决项。
- `target_app = "wps"` 时，继续 G5 WPS 精修；office 文件保留为底稿。

## 3. check_deck 的 requirements

```json
{
  "slideCount": 12,
  "pages": [
    {"slideIndex": 0, "title": "华东区 Q3 经营复盘"},
    {"slideIndex": 4, "required": [
      {"type": "chart", "kind": "bar", "editableData": true},
      {"type": "notes"}
    ]},
    {"slideIndex": 7, "required": [
      {"type": "table", "ranges": ["A1:C5"]}
    ]}
  ]
}
```

- 只登记必须存在的对象；不要把所有页都写成强要求。
- `title` 只在必须逐字一致时登记。
- 保存时带同一份 requirements；requirements 变了先更新再保存。
- `check_deck` 发现不了源稿遗漏，覆盖问题靠 source map。

## 4. deck_metrics.py

```bash
python scripts/deck_metrics.py deck.pptx --json --tone
python scripts/deck_metrics.py deck.pptx --strict --min-font-pt 12 --aspect-tolerance 0.15 --tone
```

Windows 上若 `python` 指向 WindowsApps 垫片（无输出或打开商店），改用系统里真实 `python.exe` 的完整路径；本机实例：`C:\Users\<user>\AppData\Local\Programs\Python\Python312\python.exe`。

检查内容：

- 每页/全稿最小字号；正文 <12pt 报 error（页码/页脚占位跳过）。
- 重复句：规范化后全稿比对；≥20 字重复 error，12–19 字 warning。
- 图片宽高比：显示框 vs 原图，偏差 >15% error；EMF/WMF/SVG 跳过。
- 越界/负坐标：顶层形状/图片/图表框超画布报 error。
- 对比度：仅当文字色与页面背景都是显式纯色时计算；<4.5:1 warning，`--strict` 升 error。
- 统计：页数、字符数、图片数、图表数、表格数、最小/最大字号。
- 占位符：`XX`、`TBD`、`待补充`、`lorem` 报 warning。
- AI 语气（`--tone`）：引导句/元说明、空泛时代开场、空泛商业词、套路对偶、形容词堆叠、空泛结尾，命中报 `AI_TONE_*` warning；逐条判断是否承载信息，不承载就改写。

输出：

```json
{"ok": false, "stats": {"slides": 12, "minFontPt": 10.5},
 "errors": [{"code": "FONT_TOO_SMALL", "slide": 3, "message": "..."}],
 "warnings": [{"code": "DUPLICATE_SENTENCE", "slide": 6, "message": "..."}]}
```

`ok=false` 或退出码 1 时不得交付。warning 逐条判断：能修就修，不能修在交付说明里写明理由。

## 5. export_preview.ps1（可选目检）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/export_preview.ps1 -PptxPath .\deck.pptx -OutDir .\preview
```

- 用本机 PowerPoint COM 逐页导出 PNG；需要安装 PowerPoint。
- 只用于**看**：溢出、遮挡、图片裁切、留白、版式雷同。
- 导出后逐页看关键页；不要只看缩略图就宣布“视觉通过”。
- 没有 PowerPoint 时跳过，明确说“未做视觉目检”，不假装做过。

## 6. 重复句判定

- 规范化：去空白/全角空格、统一标点、英文小写。
- 忽略：页码、纯数字、页脚、表头、章节名（<12 字）。
- 统计：同一句在全稿出现 >1 次。
- 允许：封面标题与结尾金句如果是刻意呼应，可在交付说明中标注；否则删一处。
- 同义改写不算重复，但同一信息反复出现仍按“冗余”处理。

## 7. 跨页一致性

逐项核对：

- 同一指标的数字、单位、口径、时间范围。
- 公司/产品/人名/地名写法。
- 章节名与目录条目。
- 配色、字体、页脚位置、页码格式。
- 图表分类顺序与表格行顺序。
- 备注里的数字与页面。

发现不一致：先确定哪个是正确来源，再统一改；不要两处都改。

## 8. 交付说明模板

```markdown
## 交付

- 文件：`<绝对路径>`
- 交付应用：office / wps
- 页数：N（要求 N）
- 结构检查：check_deck 通过 / 未通过项
- 指标检查：deck_metrics errors=0, warnings=N
- 源稿覆盖：check_source_map 通过 / 不适用
- WPS 精修：已做 / 未做（原因）；关键页预览：X/Y/Z
- 视觉目检：已看第 X/Y/Z 页 / 未做（原因）
- 未解决：<列出>
```

## 9. WPS 精修门禁（G5）

仅在 `brief.target_app = "wps"` 时执行；详细步骤见 [`wps-polish.md`](wps-polish.md)。

| 门禁 | 检查 | 通过标准 | 失败动作 |
|---|---|---|---|
| WP0 | 交接前状态 | office 底稿 `saved:true`；WPS `wps` ready、`wpp` registered；无其他写者 | 先保存/关闭，再重试 |
| WP1 | 打开与盘点 | 页数=requirements；图表/表格/备注数量与底稿一致；字体可读 | 报告差异，回 office 修 |
| WP2 | 排版精修 | 导入稿先统一字体/边距；中文标题无孤字；图表轴刻度 ≤8；表头可见；无溢出/遮挡；内容零改动 | 只改排版；内容问题回 office |
| WP3 | 预览与保存 | 关键页 preview 通过；另存 `*-wps.pptx`；`deck_metrics.py` errors=0；无 `~$` 锁文件 | 不交付，保留草稿并报告 |

硬规则：

- WPS 阶段不改文案、数字、页序；需要改内容回 office 底稿。
- 不用 `wps_ppt_charts/set_data` 增减类目/系列；WPS 要求与现有图表数量一致。
- WPS 保存会重写主题/母版部件，字节差异正常；以内容、页数、关键页预览为准。
- WPS MCP 为 AGPL-3.0；个人自用可，打包分发前评估义务。
