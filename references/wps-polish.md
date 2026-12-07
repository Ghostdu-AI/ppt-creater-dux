# WPS 精修（G5）

适用：`brief.target_app = "wps"`，或用户明确说“最终在 WPS 里看/改”。

原则：**office 负责起草，WPS 只做排版精修**。精修阶段不改文案、不改数字、不改页面顺序；需要改内容时回到 office 底稿重出，再重新精修。

## 0. 前置条件（WP0）

- office 底稿已 `save_document` 且 `saved:true`；PowerPoint/WPS 都没有以可写方式打开同一文件。
- WPS MCP `wps` 已 `ready`；`wps_components` 的 `detect` 显示 `wpp` registered/ready。
- 建议保留底稿：最终另存为 `*-wps.pptx`，不要覆盖 office 底稿。
- 同一文件只允许一个写者；WPS 精修期间不要再用 office MCP 写它。

## 1. 打开与盘点（WP1）

```text
wps_documents/open(component=wpp, file_path=<abs>, with_window=true, activate=true)
wps_documents/info(component=wpp, document=<full_name>)
wps_ppt_slides/list(document=<full_name>)
wps_ppt_themes/fonts(document=<full_name>)
wps_ppt_placeholders/designs(document=<full_name>)
wps_ppt_placeholders/layouts(document=<full_name>, design_index=1)
```

WP1 通过标准：

- 页数与 `deck_plan.json` 的 `requirements.slideCount` 一致。
- 每页能读到标题/正文；图表、表格、备注数量与底稿一致。
- 字体清单里的中文字体在本机可用；缺字体先记下来，WP2 用 `set_fonts`/`replace_font` 处理。
- 记录哪些页需要精修：中文断行、图表轴、表头、对齐、母版/版式。

## 2. 精修动作（WP2）

只做“排版层”修改；不做内容改写。

### 2.1 字体与中文断行

```text
wps_ppt_themes/set_fonts(document=<full_name>, latin=<Latin>, east_asian=<中文字体>)
wps_ppt_themes/replace_font(document=<full_name>, old=<missing>, new=<available>)
```

- 优先 `微软雅黑` / `思源黑体` 等本机已装字体。
- **导入稿先统一字体与文本帧**：office 生成的文本框常带默认字体和内边距。先用 `wps_ppt_text/format`（同时给 `font_name` 和 `font_name_fareast`）显式设字体，再用 `wps_ppt_text/frame` 把四边 margin 设为 0；否则 WPS 仍可能把“复盘”拆成“复/盘”。
- 改完字体/边距再看断行；仍出现孤字时缩短标题或加宽文本框，不缩字号。
- 看封面/长标题/两行结论：WPS 通常不会把“复盘”这类双字词拆成单字；如果仍然出现孤字，按上一条处理。
- 正文字号保持 `design_lock` 的档位；不因 WPS 渲染差异改字号。

### 2.2 图表

```text
wps_ppt_charts/get_data(document, slide_index, shape_name_or_index=<chart>)
wps_ppt_charts/format_axis(axis="value", min_scale=90, max_scale=100, major_unit=2, tick_label_font_size=10)
wps_ppt_charts/format_axis(axis="category", tick_label_font_size=10)
wps_ppt_charts/format(title=..., has_legend=true, legend_position="bottom", legend_font_size=10)
wps_ppt_charts/set_series(series_index=1, color="#1F3A5F", show_data_labels=true)
```

- 值域窄（如 92–96）时用 `min_scale/max_scale/major_unit` 把刻度压到 5–6 个；这是 WPS 相对 office 的主要优势。
- **不要用 `set_data` 增减类目/系列**：WPS 要求与现有图表数量一致，改数据结构回 office。
- 图例、数据标签、系列颜色按 `design_lock` 走；一页仍只允许 1 主 + 1 辅强调。

### 2.3 表格

```text
wps_ppt_tables/get_data(document, slide_index, shape_name_or_index=<table>)
wps_ppt_tables/set_style(shape_name_or_index=<table>, style_id="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}", first_row=true, banding_rows=true)
wps_ppt_tables/set_layout(shape_name_or_index=<table>, row_heights=[...], col_widths=[...])
```

- 表头必须可见、有底色；正文数字右对齐，文字左对齐。
- 单元格文字 ≥12pt；表头加粗。
- 只调样式/行高列宽，不改单元格文字。

### 2.4 对齐、间距、背景

```text
wps_ppt_layout/align(shape_names=[...], align_to="left", relative_to_slide=true)
wps_ppt_layout/distribute(shape_names=[...], direction="horizontal", relative_to_slide=true)
wps_ppt_layout/background(slide_indices=[...], fill_type="solid", color="#F7F8FA")
```

- 页边 ≥48px（36pt）；文字距卡片边 ≥8px（6pt）；标题-副标题 ≥20px（15pt）。
- 只做整体对齐/分布，不为了“看起来满”而加装饰。

### 2.5 母版 / 版式 / 占位符（仅当用户要求或已有模板）

```text
wps_ppt_placeholders/list(document, slide_index)
wps_ppt_placeholders/set_text(document, slide_index, placeholder_type="title", text=...)
wps_ppt_slides/add(document, layout_name=<现有版式>, position=...)
```

- 没有明确模板时，保持自由版式，不临时造母版。
- 套用现有母版/版式时，内容仍来自 office 底稿；不让占位符文字覆盖正文。
- 新增页必须同步更新 `deck_plan.json` 和 `requirements`；精修阶段默认不增删页。

### 2.6 动画 / 切换（仅当用户要求或录播）

```text
wps_ppt_animation/add(document, slide_index, ...)
wps_ppt_animation/transition(document, slide_index, ...)
```

- 默认不加动画；用户明确要或录播交付才加。
- 加了动画就写进交付说明；不把“能加”当成“必须加”。

## 3. 预览、保存与交付（WP3）

```text
wps_ppt_text/check(document, slide_index=...)        # 溢出/缩字/出页检查
wps_documents/preview(component=wpp, document=<full_name>, page_index=1, width=960)
wps_documents/preview(..., page_index=<chart page>)
wps_documents/preview(..., page_index=<table page>)
wps_documents/preview(..., page_index=<closing page>)
wps_documents/save(component=wpp, document=<full_name>, file_path=<abs *-wps.pptx>)
wps_documents/close(component=wpp, document=<full_name>, save_changes=false, discard_changes=true)
```

WP3 通过标准：

- 关键页（封面、图表页、表格页、结尾页）预览无溢出、无遮挡、无孤字；表头可见；图表轴不挤。
- `wps_ppt_text/check` 无 blocking 项；有 warning 逐条判断。
- 内容零漂移：`read_text` 或 `wps_ppt_slides/get` 抽查关键数字/标题，与 office 底稿一致。
- 另存文件已落盘；`deck_metrics.py` 复检 errors=0。
- 关闭文档后确认没有 `~$*.pptx` 锁文件。

## 4. 失败与回退

- WPS 打不开或 `detect` 不 ready：不要硬改；保留 office 底稿，报告 WPS 环境问题。
- 图表 `set_data` 报“Cannot resize…”：说明数据结构与默认维度不一致；不要反复试，回 office 改数据后重新打开。
- 精修导致内容变化或页数变化：停止，回 office 底稿重出；WPS 阶段不做内容回滚。
- 保存失败：不要覆盖原文件；保留 WPS 草稿，报告失败原因。
- WPS 保存会重写主题/母版部件，字节级差异正常；以内容、页数、关键页预览为准。

## 5. 许可与依赖

- WPS MCP（ELDment/wps-mcp）为 **AGPL-3.0**；个人自用可，打包分发前评估义务。
- 需要本机安装 WPS，并保持 WPP 可连接；WPP 窗口不能隐藏。
- 幻灯片索引 1-based；几何单位 pt；文档用 `full_name` 标识。
