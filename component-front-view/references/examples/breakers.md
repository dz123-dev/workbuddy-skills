# 示例：终端配电空开组（Acti9 iC65N ×5 + iC62N 2P 漏保）— 仅交 DWG

来源：用户 2026-12-21 截图（一行 6 个空开块，标注 `-1 IC65N/4P/40A 1`、`-2 IC65N/3P/20A`、`IC65N/1P/10A` ×2、`IC65N/2P/16A 5`、`IC62N/2P/6A漏保`），要求「只给我 DWG 文件、生成仔细一点、先网上找找不到再生成」。
脚本：`references/examples/breakers.py`（依赖 `scripts/fvlib.py`；输出目录在脚本顶部 `TMP`，改后运行 → DXF/SVG，再 `scripts/dxf_to_dwg.py` 转 DWG）。
成品：`output/breakers/*.dwg`（目录内只放 DWG）：

| DWG | 器件 | W×H（深） | 标注 / 要素 |
|---|---|---|---|
| `IC65N-4P-40A.dwg` | iC65N 4P C40A | 70.8×94（78.5）| `IC65N/4P/40A`；4 极手柄 I/O、4×(上/下)端子、4 组脱扣窗；链 17.7×4 |
| `IC65N-3P-20A.dwg` | iC65N 3P C20A | 53.1×94 | `IC65N/3P/20A`；链 17.7×3 |
| `IC65N-1P-10A.dwg` | iC65N 1P C10A（截图 2 只同型）| 17.7×94 | 标注竖排（rot=90）：`IC65N/1P/10A` + `C10 230V~ 6kA` |
| `IC65N-2P-16A.dwg` | iC65N 2P C16A | 35.4×94 | `IC65N/2P/16A`；链 17.7×2 |
| `IC62N-2P-6A-RCBO.dwg` | iC62N 2P C6 30mA 漏保 | 72×94* | 2 手柄极 + TEST 按钮/漏电指示/`IΔn 30mA` + `IC62N/2P/6A 漏保`；链 18×4 |
| `breakers-row.dwg` | 组合行（按截图顺序）| 266.7×94 | 4P+3P+1P+1P+2P+RCBO 无间隙；链 70.8/53.1/17.7/17.7/35.4/72 |

\* iC62N 官方尺寸页未检索到，按截图比例（4 模数宽 72 mm、高度与 iC65N 同 94）绘制并在图中注明「待实物核对」。

校验（accoreconsole 回读 DXF，ezdxf 统计）：
- 4P：13 层，LWPOLYLINE 23 / LINE 39 / CIRCLE 12 / TEXT 27 / DIMENSION 6（70.8、94、17.7×4）
- 3P：DIM 5（53.1、94、17.7×3）；1P：DIM 2（17.7、94）；2P：DIM 4（35.4、94、17.7×2）
- RCBO：DIM 6（72、94、18×4）；行：DIM 8（266.7、94、70.8、53.1、17.7、17.7、35.4、72）
