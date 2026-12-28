# 检索来源与查询式（search-sources）

目标：先拿到**官方外形尺寸 W×D×H**，再拿到**能看清前面板细节的官方产品图**；能找到 CAD 时顺带拿 CAD。

## 1. 通用检索顺序

| 优先级 | 来源 | 说明 |
|---|---|---|
| 1 | 品牌中国官网「规格参数 / 技术参数」 | 尺寸原文（如 TP-LINK「尺寸」「壳体尺寸(mm)」、西门子「外形尺寸」） |
| 2 | 品牌中国官网 PDF 数据手册 | 常含产品大图；`scripts/extract_pdf_images.py` 可抽内嵌 JPEG |
| 3 | 品牌全球站 / 官方商城 | 海外版尺寸可能与国内不同，注意区分 |
| 4 | 授权分销商（立创商城、DigiKey、Mouser、贸泽、RS） | 有 datasheet、尺寸图与实物图 |
| 5 | CAD 库 | GrabCAD、TraceParts、3D ContentCentral、PARTcommunity、立创 EDA 元件库、SamacSys、施耐德/西门子/ABB 官网下载中心 |
| 6 | 官方产品图镜像/经销商实拍 | 图片搜索，优先 800×800 以上、白底、正面图 |

查询式模板（中英各来一遍）：

- `型号 尺寸 mm 规格 外形尺寸` / `型号 dimensions mm datasheet`
- `型号 壳体尺寸` / `型号 外形尺寸图`
- `型号 CAD`、`型号 DWG`、`型号 STEP`、`型号 drawing dimensions`
- `型号 实物图 正面` / `型号 前面板`（图片搜索，取白底商品图）

## 2. TP-LINK 系列（已验证路径）

- 规格页：`https://www.tp-link.com.cn/product_<id>.html?v=specification`（`WebFetch` 能直接取到「尺寸」字段）。
- 数据手册：`https://service.tp-link.com.cn/download/pdf/<id>.pdf`（可 curl 下载；图片是内嵌 JPEG，用 `extract_pdf_images.py` 抽）。
- 产品页是 JS 渲染，产品图走 AES 加密 URL 且有防盗链（403），**不要浪费时间破解**；直接用图片搜索拿官方 800×800 图（什么值得买商品库、经销商白底图都常是官方原图）。
- 同名陷阱：先在规格页确认是否有「工业级」或不同版本，再决定画哪一版。
  - TL-SG2105P（商用，product_1995）：壳体 100×98×25 mm，4×千兆 RJ45 PoE + 1×千兆 SFP，53.5VDC/1.22A 外置电源。
  - TL-SG2105P 工业级（product_1565）：137×100×38 mm，铝合金，导轨/壁挂，48VDC 三路冗余，4×RJ45 + 1×SFP。
  - TL-SF1005D（product_454）：国内钢壳 96×64×23.6 mm，5×百兆 RJ45，5VDC/0.4A；海外塑壳版 103.5×70×22 mm（不同外观，勿混用）。

## 3. 其他常见品类

- 西门子 S7-200 SMART / 变频器 / 伺服：西门子工业业务领域官网「技术数据」有外形尺寸图（尺寸图与接线图分列），Industry Mall 提供 CAD。
- 施耐德 / ABB / 正泰 / 德力西 低压电器：官网产品页有外形与安装尺寸（mm）、Din 导轨模数宽度（1P=18 mm 等）。
- 导轨式开关电源 / 端子：看厂家规格书「外形尺寸图」，宽度常为 1 个模数或整倍数。

## 4. 判定官方图 vs 实拍 / 渲染图

- 官方图：白底、无环境、清晰丝印、无灰尘；品牌官网/官方旗舰店同款。
- 实拍图可用于补充视角（例如 3/4 图的侧面散热孔），但尺寸测量只用正面/近正面官方图。
- 至少两张图交叉验证：一张正面、一张 3/4 视角（确认端口顺序、侧面特征、机身比例）。

## 5. 找不到时

- 找不到任何官方尺寸：先看分销商参数表；仍没有就明说查不到，请用户给铭牌/卡尺尺寸或确认型号拼写，禁止编造。
- 找到尺寸但找不到清晰正面图：用型号关键词的图片搜索多试几种写法（加「实物图」「正面」「接口」「前面板」「拆机」），或从 PDF 数据手册里抽图。


## 6. 施耐德（Schneider）实测补充（2026-12-21）

- 数据表/尺寸图：官网搜索 `schneider-electric.cn/zh/product/download-pdf/<REF>`（搜索摘要常直接带尺寸数字）；`https://iportal.se.com/Contents/docs/SQD-<REF>.PDF` 需 `User-Agent: 浏览器` + `Accept: application/pdf,*/*` + `Referer: https://www.se.com/`（否则 403）；RPZF2 可用，RPM22BD/LRD21C 的 SQD- 名称 404。
- 官方 CAD（DWG 2D/3D、STEP 等）：仅 se.com 产品页「CAD」按钮（脚本访问 403/维护页）或 TraceParts（免费注册后下载）；`download.schneider-electric.com/files?...CAD...` 403。无登录直接拿不到 → 自绘。
- 数据表 PDF 读图：`workbuddy-pdf.exe <pdf> <outdir> --format png` 渲染整页 PNG 读尺寸图；`--format dxf` 会把文字拆字、不实用。
- 空开尺寸（Acti9 iC65N 现行）：1P 17.7 / 2P 35.4 / 3P 53.1 / 4P 70.8 × 94 × 78.5 mm；iC62N 2P 漏保官方尺寸未检索到（按图比例 72×94×78.5 假设，需声明）。
