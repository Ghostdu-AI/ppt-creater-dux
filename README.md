# ppt-creater-dux

统一 PPT skill：office MCP 起草 + 可选 WPS 精修，内置中文场景、设计系统与硬指标门禁。

## 工作流

```
G0 Brief → G1 Plan → G2 Render → G3 Verify → G4 Deliver → G5 WPS 精修（仅 target_app=wps）
```

- **G0 Brief**：六项字段齐全才开工，页数、语言、交付形态一次锁定。
- **G1 Plan**：定场景、叙事模式、设计锁（色板/字体/字阶/版式）与逐页大纲。
- **G2 Render**：`begin_deck` → `set_plan` → `put_page` → `apply_ops`，原生图表/表格/备注。
- **G3 Verify**：`check_deck` 结构检查 + `deck_metrics.py` 硬指标 + 源稿覆盖检查。
- **G4 Deliver**：保存并重开验证，报告绝对路径、页数与检查结论。
- **G5 WPS 精修**：只做排版精修，不改文案、数字、页序。

## 目录结构

| 路径 | 用途 |
|---|---|
| `SKILL.md` | 主入口：边界、路由、五步流水线、硬指标与文案红线。 |
| `references/` | 分环节细则：brief 澄清、叙事模式、设计系统、中文场景、页面规格、读写编辑、质量门禁、文案语气、WPS 精修。 |
| `scripts/` | `deck_metrics.py` 量化体检（字号/重复句/越界/对比度/AI 语气）；`export_preview.ps1` 导出逐页 PNG 目检。 |
| `templates/` | `style-tokens.json` 风格令牌、`outline.schema.json` 大纲结构校验、`deck_plan.example.json` 计划样例。 |

## 依赖与边界

- 需要 Qoder office MCP（起草、读取、编辑、校验）。
- WPS 精修需要本机 WPS + wps MCP（ELDment/wps-mcp，AGPL-3.0，个人自用无碍，对外分发前请评估许可证）。
- 不依赖 slidep，也不依赖任何 Python 生成管线；脚本只做度量与预览导出。
- v1 不做渐变、SVG、图片转 PPT、TTS、MP4；只产出原生 PPTX。

## 快速使用

把本仓库放到 `~/.qoder-cn/skills/ppt-creater-dux/`，在 Qoder 里用 `/ppt-creater-dux` 或直接说「做 PPT」触发。
