# 读取与编辑

改稿先读后写；一次只改计划内的范围；保存后重开验证。

## 1. 读

| 目标 | 工具 | 要点 |
|---|---|---|
| 页数、尺寸、revision、能力、节 | `read_context` | 概览不是全文；确认 `pageGenerationSupported` |
| 正文、表格文字、高亮/颜色/加粗 | `read_text` | 需要样式时带 `includeTextStyles`；按 `slideRange` 分页读 |
| 布局、元素 ID、坐标、备注、图表数据 | `read_slide` | 0-based `slideIndex`；坐标 EMU |
| 单对象字体/段落/文本框 | `read_slide(textFormatElementId)` | 只支持顶层文本框/带字形状；组内、表格、图表不支持 |
| 稿内图片内容 | `export_image` | 导出的是原图，不是整页渲染 |
| 重组后的源稿覆盖 | `check_source_map` | 只能证明“有对应”，不能证明内容正确 |

规则：

- 读到 `nextCursor` 就带原 cursor 继续，直到 null；不要自己拼分页。
- 字体名解析成功不等于字体已安装；跨机器打开可能替换。
- 读不到的属性报“未知”，不猜。
- 页码对用户用 1-based，对工具用 0-based。

## 2. 编辑方式选择

| 改动 | 方式 |
|---|---|
| 改一句话、字号、颜色、位置 | `execute_slide_script` |
| 必须保持原格式/尺寸/布局 | `execute_slide_script` + `preserveLayout:true` |
| 改图表数据、表格单元格、插入图表/表格/SmartArt、备注、节 | `apply_ops` |
| 换图 | `put_image` |
| 整页重做 | `put_page`（同 `slideIndex` 替换） |
| 追加页 | `put_page`（`slideIndex == 页数`） |

### 2.1 局部文本修改

- 先 `read_slide` 拿元素 ID 与当前文本；再 `load_guide(topic="script")`。
- 一批相关修改放在同一次调用里，原子提交。
- 严格要求格式不变时：`preserveLayout:true`，只支持单个非空段落、统一 run 格式的顶层文本对象；多段落/混合格式/表格/组内对象会报不支持。
- 失败码：
  - `...TEXT_PRESERVATION_UNSUPPORTED`：说明结构限制，改用 `apply_ops` 或普通 `setText`。
  - `...TEXT_LAYOUT_CONFLICT`：新文字会溢出或改变行距；先删字/拆页，不擅自改字号。
- 试改可用 `dry_run` 测行数；放弃已应用的严格修改用 `undo_text_edit`。

### 2.2 结构化修改

- 先 `load_guide(topic="ops", group=insert|table|slide)` 查当前操作签名。
- 几何用 EMU；用 `read_slide.emuPerPx` 从 px 换算。
- 所有操作一次 `apply_ops` 提交；失败先看具体 operation 与回执，不盲目重试。
- 重建导入图表可能丢格式；只有用户同意时设 `allowChartRebuild:true`。

### 2.3 整页替换

`put_page` 会丢弃旧页对象。替换前：

1. `read_slide` 盘点必须保留的文本、图表、表格、图片、备注。
2. 记住图表/表格 ID 与数据。
3. 替换后看 `result.removedObjects`，重建必需对象。
4. 用 `read_slide` 复核数据与备注。

追加页没有 removal receipt。

## 3. 保留原稿

- 只改用户点名的页；其他页不打开写入。
- 在现有树内改文字/颜色/位置，保留原有 `data-*` / 形状 ID 的对象，动画与 Morph 目标才不会断。
- 母版/版式继承的对象不能改或删。
- 删除被动画引用的对象会导致导出失败；要么保留，要么同时清掉对应动画。
- 改图只换 `<image>` 指向的文件，保持画框；新旧图尺寸不同时不要设 `keepCrop`。

## 4. 重组与源稿覆盖

用户要求“保留全部内容但重排/合并/拆页”时：

1. 先列出源页 → 目标页的映射，标明保留、合并、删除、新增。
2. 保留一份原稿或已保存副本用于对照。
3. 完成后跑 `check_source_map`，确认每个源页都有目标页。
4. 再 `read_text` 抽查关键段落、表格、图表值；source map 不能证明内容没丢。
5. 输出里写明哪些内容被合并、哪些未解决。

## 5. Revision 与保存

- 每次写前用 `read_context` 拿最新 revision；不要沿用旧 revision。
- 同一请求重试时用同一个 `operationId` 与参数；参数变了换新 ID。
- revision 冲突：重新读，再基于最新状态重放。
- `save_document` 成功包含重开验证；保存后不用再重复读整稿。
- 保存失败：保留草稿，报告失败原因；不要覆盖原文件。
- 交付时链接 `save_document` 返回的绝对路径。

## 6. 编辑后验收

- 局部改：`read_slide` 复核目标对象与相邻对象；必要时 `export_preview.ps1` 看该页。
- 图表/表格：`read_slide` 核对数据、单位、备注。
- 结构性改动：更新 `check_deck` 的 `requirements`（页数/页序/必需对象），再保存。
- 语言、数字、单位、专有名词与页面其余内容保持一致；翻译需求除外。
