# WorkBuddy Skills & MCP

本仓库存放 WorkBuddy 技能与自建 MCP Server 的源码、文档及脱敏配置示例。

## 技能（Skills）

| 技能 | 说明 |
|---|---|
| `pdf-cn2en-eplan` | 把中文 EPLAN / CAD 工程图纸类 PDF 原地替换为英文版（保版式、保矢量线、保位号） |
| `component-front-view` | 电气元器件正视图生成器：按官方外形尺寸与产品图 1:1（mm）绘制带尺寸标注的正视图，并支持 DXF / DWG 输出 |

技能目录可直接放入 `~/.workbuddy/skills/` 下使用。

## MCP Server

| 目录 | 说明 |
|---|---|
| `mcp/2bizbox` | 2bizbox ERP 桥接 MCP（Python + Java Bridge） |
| `mcp/windows-mcp` | Windows 桌面自动化 MCP |
| `mcp/tia-portal` | 西门子 TIA Portal（博途）MCP 工具集与文档 |
| `mcp/smart200` | 西门子 STEP 7-Micro/WIN SMART MCP |
| `mcp/mcp-config.example.json` | 四个 MCP 在 `mcp.json` 中的脱敏启动配置示例 |

### 部署说明

- 仅上传源码与文档，未包含 JRE、ERP 商业库、Python 虚拟环境、博途运行时 EXE 及编译产物；需在本机按各目录 README 安装依赖。
- `mcp/2bizbox/config.example.json` 为配置模板，请复制为本机 `config.json` 并填写 ERP 地址、账号与密码；**请勿把含真实密码的 `config.json` 提交到公开仓库**（`.gitignore` 已默认排除）。
- `mcp/mcp-config.example.json` 中的路径为占位符，需替换为本机实际路径后写入 `~/.workbuddy/mcp.json`。

## 目录结构

- `pdf-cn2en-eplan/` — 技能说明与翻译/QA 脚本
- `component-front-view/` — 技能说明、绘图规范、样式模板与 DXF/DWG 脚本
- `mcp/` — 四个 MCP Server 源码与脱敏配置示例
