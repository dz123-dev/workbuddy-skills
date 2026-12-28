# WorkBuddy Skills

本仓库存放两个 WorkBuddy 技能源码，可直接放入 `~/.workbuddy/skills/` 下使用。

## 技能列表

| 技能 | 说明 |
|---|---|
| `pdf-cn2en-eplan` | 把中文 EPLAN / CAD 工程图纸类 PDF 原地替换为英文版（保版式、保矢量线、保位号） |
| `component-front-view` | 电气元器件正视图生成器：按官方外形尺寸与产品图 1:1（mm）绘制带尺寸标注的正视图，并支持 DXF / DWG 输出 |

## 目录结构

- `pdf-cn2en-eplan/SKILL.md` — 技能说明与工作流
- `pdf-cn2en-eplan/scripts/` — 术语表、重叠校验、翻译与 QA 脚本
- `component-front-view/SKILL.md` — 技能说明与工作流
- `component-front-view/references/` — 绘图规范、样式模板与示例
- `component-front-view/scripts/` — DXF→DWG 转换、PDF 取图、查看器封装等脚本
