#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2BizBox ERP MCP 服务器
让 WorkBuddy / Claude 等 AI 能直接查询、核对 2BizBox ERP 的物料(部件)数据

工作原理:
    AI  ->  本 MCP 服务 (Python)  ->  BbBridge (Java)  ->  2BizBox HTTP API  ->  ERP

典型用法（用户核心需求）:
    用户上传一份料号清单 XLSX  ->  调用 verify_parts_xlsx  ->  返回带 ERP 实况的 XLSX

配套文件:
    BbBridge.java / BbBridge.class   Java 桥接程序
    config.json                       连接配置
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import datetime
import asyncio
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ---------------- 预热导入 ----------------
# openpyxl 首次 import 会连带加载 et_xmlfile 等模块，耗时可达数十秒（冷启动/杀软扫描）。
# 如果在第一次工具调用时才 import，会卡在事件循环里，表现为「首次调用超时」。
# 因此在模块加载阶段（stdio 握手之前）就把它导进来。
try:
    import openpyxl  # noqa: F401
    _OPENPYXL_OK = True
except Exception as _e:  # pragma: no cover
    _OPENPYXL_OK = False
    print(f"[warn] openpyxl 导入失败: {_e}", file=sys.stderr)

# ---------------- 配置 ----------------
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "config.json")

DEFAULT_CONFIG = {
    "server": "<ERP服务器IP>",
    "port": "2025",
    "system": "DEFAULT",
    "user": "<用户名>",
    "password": "",
    "java_exe": r"<本机JRE路径>\bin\java.exe",
    "erp_libs": r"<本机ERP库路径>",
    "timeout": 180,
}

JARS = [
    "gui.jar", "components.jar", "looks.jar", "org.jar",
    "commons-lang-2.5.jar", "commons-lang-2.4.jar",
    "commons-beanutils-1.7.0.jar", "commons-collections-3.1.jar",
    "commons-logging.jar", "json-lib-2.1-jdk15.jar",
    "ezmorph-1.0.3.jar", "log4j.jar",
]


def load_config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception as e:
            print(f"[warn] 读取 config.json 失败: {e}", file=sys.stderr)
    return cfg


def build_classpath(cfg: dict) -> str:
    """组装 Java classpath：桥接程序目录 + ERP 依赖 jar"""
    parts = [HERE]
    libs = cfg.get("erp_libs", "")
    for j in JARS:
        p = os.path.join(libs, j)
        if os.path.exists(p):
            parts.append(p)
    return ";".join(parts)


def run_bridge(mode: str, keyword: str = "", limit: int = 200) -> dict:
    """调用 Java 桥接程序查询 ERP，返回解析后的 JSON"""
    cfg = load_config()
    java_exe = cfg.get("java_exe", "java")

    if not os.path.exists(java_exe):
        return {"ok": False, "error": f"找不到 Java 运行环境: {java_exe}\n请检查 config.json 中的 java_exe"}

    out_fd, out_path = tempfile.mkstemp(suffix=".json", prefix="bb_")
    os.close(out_fd)

    try:
        cp = build_classpath(cfg)
        cmd = [
            java_exe, "-Dfile.encoding=UTF-8", "-cp", cp, "BbBridge",
            str(cfg.get("server", "")),
            str(cfg.get("port", "")),
            str(cfg.get("system", "")),
            str(cfg.get("user", "")),
            str(cfg.get("password", "")),
            mode,
            keyword,
            str(limit),
            out_path,
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            timeout=int(cfg.get("timeout", 180)),
            cwd=HERE,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        stdout = proc.stdout.decode("utf-8", "replace").strip()
        stderr = proc.stderr.decode("utf-8", "replace").strip()

        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            with open(out_path, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    pass

        err_detail = stdout[-800:] if stdout else ""
        if stderr:
            err_detail += "\n" + stderr[-600:]
        return {"ok": False, "error": f"查询失败 (exit={proc.returncode})\n{err_detail}"}

    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"查询超时（超过 {cfg.get('timeout')} 秒）"}
    except Exception as e:
        return {"ok": False, "error": f"调用异常: {type(e).__name__}: {e}"}
    finally:
        try:
            os.unlink(out_path)
        except Exception:
            pass


async def run_bridge_async(mode: str, keyword: str = "", limit: int = 200) -> dict:
    """
    异步版桥接调用：用 asyncio 子进程，完全不占用线程池，
    避免 Windows 上线程池 + subprocess 与 stdio event loop 相互阻塞。
    """
    cfg = load_config()
    java_exe = cfg.get("java_exe", "java")

    if not os.path.exists(java_exe):
        return {"ok": False, "error": f"找不到 Java 运行环境: {java_exe}\n请检查 config.json 中的 java_exe"}

    out_fd, out_path = tempfile.mkstemp(suffix=".json", prefix="bb_")
    os.close(out_fd)

    try:
        cp = build_classpath(cfg)
        cmd = [
            java_exe, "-Dfile.encoding=UTF-8", "-cp", cp, "BbBridge",
            str(cfg.get("server", "")),
            str(cfg.get("port", "")),
            str(cfg.get("system", "")),
            str(cfg.get("user", "")),
            str(cfg.get("password", "")),
            mode,
            keyword,
            str(limit),
            out_path,
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=HERE,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(), timeout=int(cfg.get("timeout", 180)))
        except asyncio.TimeoutError:
            try:
                proc.kill()
            except Exception:
                pass
            return {"ok": False, "error": f"查询超时（超过 {cfg.get('timeout')} 秒）"}

        stdout = (stdout_b or b"").decode("utf-8", "replace").strip()
        stderr = (stderr_b or b"").decode("utf-8", "replace").strip()

        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            with open(out_path, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    pass

        err_detail = stdout[-800:] if stdout else ""
        if stderr:
            err_detail += "\n" + stderr[-600:]
        return {"ok": False, "error": f"查询失败 (exit={proc.returncode})\n{err_detail}"}

    except Exception as e:
        return {"ok": False, "error": f"调用异常: {type(e).__name__}: {e}"}
    finally:
        try:
            os.unlink(out_path)
        except Exception:
            pass


async def verify_parts_async(part_numbers: list, batch: int = 60) -> list:
    """异步版批量核对：分批串行调用 exists（串行可避免 ERP 会话冲突）"""
    out = []
    for i in range(0, len(part_numbers), batch):
        chunk = part_numbers[i:i + batch]
        kw = ",".join(str(x).strip() for x in chunk if str(x).strip())
        r = await run_bridge_async("exists", kw, len(chunk))
        if not r.get("ok"):
            for pn in chunk:
                out.append({"PartNumber": pn, "exists": False,
                            "error": r.get("error", "查询失败")})
            continue
        got = {x.get("PartNumber", "").upper(): x for x in r.get("results", [])}
        for pn in chunk:
            k = str(pn).strip().upper()
            if k in got:
                out.append(got[k])
            else:
                out.append({"PartNumber": pn, "exists": False,
                            "error": "ERP 未返回该料号结果"})
    return out


def fmt_table(data: dict, max_rows: int = 200) -> str:
    """把查询结果格式化为易读文本"""
    if not data.get("ok"):
        return f"[查询失败] {data.get('error', '未知错误')}"

    rows = data.get("parts", [])
    cols = data.get("columns", [])
    if not rows:
        return "未找到匹配的物料。"

    show = [c for c in ["Description", "ModelNumber", "DrawingNumber", "Material",
                        "PartUnit", "MakeBuy", "Onhand", "OnOrderQty",
                        "AverageCost", "StandardCost", "EngGroup", "LastUser"]
            if c in cols]
    if not show:
        show = [c for c in cols if c not in ("PartNumber", "PartType")][:8]

    lines = [f"共找到 {len(rows)} 条物料：", ""]
    for i, r in enumerate(rows[:max_rows], 1):
        lines.append(f"【{i}】{r.get('PartNumber', '')}  ({r.get('PartType', '')})")
        for c in show:
            v = r.get(c)
            if v not in (None, "", "0", "0.0000", "0.00", "0E-10"):
                lines.append(f"    {c}: {v}")
        lines.append("")

    if len(rows) > max_rows:
        lines.append(f"...（还有 {len(rows) - max_rows} 条未显示）")
    return "\n".join(lines)


# ==================== XLSX 处理 ====================

# 常见料号列名（识别用户表格里的料号列）
PART_COL_HINTS = [
    "料号", "料件号", "部件号", "物料号", "物料编码", "物料代码", "零件号", "零件编码",
    "件号", "图号", "品号", "编号", "编码", "料品", "存货编码", "存货号",
    "partnumber", "partno", "part_number", "partno.", "p/n", "pn", "itemno",
    "item_no", "materialno", "material", "code", "no", "sku",
]

# 排除词：这些表头明确不是料号列
PART_COL_EXCLUDE = [
    "序号", "数量", "单位", "单价", "金额", "备注", "品牌", "名称", "用途", "规格",
    "型号", "描述", "日期", "厂家", "供应商", "qty", "quantity", "price", "amount",
    "no.", "index", "序号no",
]

# 预编译：把 hint 提前归一化，避免循环内重复正则
_HINTS_NORM = None
_EXCLUDE_NORM = None


def _hints():
    global _HINTS_NORM, _EXCLUDE_NORM
    if _HINTS_NORM is None:
        _HINTS_NORM = [(h, _norm(h)) for h in PART_COL_HINTS]
        _EXCLUDE_NORM = [_norm(x) for x in PART_COL_EXCLUDE]
    return _HINTS_NORM, _EXCLUDE_NORM


# 预编译正则（避免每次调用重新编译）
_RE_WS = re.compile(r"[\s\-_（）()【】\[\]:：*./\\]")
_RE_DIGIT = re.compile(r"\d")
_RE_PURE_DIGIT = re.compile(r"\d{1,20}\Z")          # 限长，杜绝回溯
_RE_PARTNUM = re.compile(r"^\d{2}\.\d{2}\.\d{5}$")   # ERP 料号标准形态 23.04.01106
_RE_NUM_ONLY = re.compile(r"[\d.\-/]{3,40}\Z")


def _norm(s: Any) -> str:
    """归一化表头文本用于匹配（去掉空白/符号，转小写）"""
    if s is None:
        return ""
    return _RE_WS.sub("", str(s)).lower()


def _looks_like_erp_partnum(s: Any) -> bool:
    """严格判定：像 2BizBox ERP 料号（两位.两位.五位，如 23.04.01106）"""
    if s is None:
        return False
    t = str(s).strip()
    if not (5 <= len(t) <= 20):
        return False
    return bool(_RE_PARTNUM.match(t))


def _looks_like_code_loose(s: Any) -> bool:
    """宽松判定：含数字、含分隔符、不是纯数字、长度合理（用于兜底选列）"""
    if s is None:
        return False
    t = str(s).strip()
    if not (3 <= len(t) <= 40):
        return False
    if not _RE_DIGIT.search(t):
        return False
    if _RE_PURE_DIGIT.match(t):      # 纯数字（序号/数量）不算
        return False
    return bool(_RE_NUM_ONLY.match(t)) or ("." in t)


def _read_grid(ws, max_rows: int, max_cols: int):
    """一次性把前若干行读成二维列表（比逐格 ws.cell 快很多）"""
    data = []
    for ri, row in enumerate(ws.iter_rows(min_row=1, max_row=max_rows,
                                          min_col=1, max_col=max_cols,
                                          values_only=True), start=1):
        data.append(list(row))
        if ri >= max_rows:
            break
    return data


def _find_part_column(ws, max_scan_rows: int = 25, max_scan_cols: int = 40):
    """
    自动定位料号列。返回 (header_row, col_index, header_text, score, how)

    三级策略：
      1) 表头关键词命中（最可靠）
      2) 数据形态：整列都是「23.04.01106」这种 ERP 标准料号 → 直接判定
      3) 宽松兜底：含数字+分隔符比例最高的列
    """
    grid = _read_grid(ws, max_scan_rows, max_scan_cols)
    if not grid:
        return (1, 1, "", 0, "empty")

    ncols = max(len(r) for r in grid) if grid else 0
    if ncols == 0:
        return (1, 1, "", 0, "empty")

    hints, excludes = _hints()

    # ---------- 策略1: 表头关键词 ----------
    best = None  # (score, header_row, col, header_text)
    for ri, row in enumerate(grid):
        for ci, val in enumerate(row):
            n = _norm(val)
            if not n or len(n) > 24:
                continue
            # 命中排除词直接跳过
            if any(ex and ex == n for ex in excludes):
                continue
            for raw_h, hn in hints:
                if not hn:
                    continue
                if n == hn:
                    score = 1000 - ri * 3
                elif hn in n:
                    score = 800 - ri * 3 - (len(n) - len(hn))
                elif n in hn and len(n) >= 2:
                    score = 600 - ri * 3
                else:
                    continue
                if best is None or score > best[0]:
                    best = (score, ri + 1, ci + 1, str(val))
                break
    if best is not None and best[0] >= 600:
        return (best[1], best[2], best[3], best[0], "header-keyword")

    # ---------- 策略2: 整列都是 ERP 标准料号 ----------
    col_strict = {}
    for ci in range(ncols):
        good = 0
        total = 0
        for ri in range(len(grid)):
            v = grid[ri][ci] if ci < len(grid[ri]) else None
            if v is None or str(v).strip() == "":
                continue
            total += 1
            if _looks_like_erp_partnum(v):
                good += 1
        if total >= 1:
            col_strict[ci] = (good / total, total)
    # 优先选"命中率>=0.6 且样本最多"的列
    cands = [(ci, ratio, total) for ci, (ratio, total) in col_strict.items() if ratio >= 0.6]
    if cands:
        cands.sort(key=lambda x: (-x[1], -x[2], x[0]))
        ci = cands[0][0]
        # 若该列第 1 格本身就是 ERP 料号，说明这张表没有表头，第 1 行就是数据
        first = grid[0][ci] if ci < len(grid[0]) else None
        hr = 0 if _looks_like_erp_partnum(first) else 1
        hdr = "" if hr == 0 else (
            str(grid[0][ci]) if ci < len(grid[0]) and grid[0][ci] is not None else "")
        return (hr, ci + 1, hdr, 900, "erp-partnum-column")

    # ---------- 策略3: 宽松兜底 ----------
    col_loose = {}
    for ci in range(ncols):
        good = 0
        total = 0
        for ri in range(len(grid)):
            v = grid[ri][ci] if ci < len(grid[ri]) else None
            if v is None or str(v).strip() == "":
                continue
            total += 1
            if _looks_like_code_loose(v):
                good += 1
        if total >= 1:
            col_loose[ci] = (good / total, total)
    if col_loose:
        # 同分时选更靠左的列（料号通常靠前）
        ci = max(col_loose, key=lambda c: (col_loose[c][0], -c))
        first = grid[0][ci] if ci < len(grid[0]) else None
        if first is not None and str(first).strip() and not any(ch.isdigit() for ch in str(first)) \
                and len(str(first).strip()) <= 12:
            hr, hdr = 1, str(first).strip()
        else:
            hr, hdr = 0, ""
        return (hr, ci + 1, hdr, 300, "fallback-loose")

    return (1, 1, "", 0, "not-found")


def _column_candidates(ws, max_rows: int = 25, max_cols: int = 40) -> list:
    """
    列出前若干列的概况（列号、表头猜测、样本值、ERP料号命中率），
    供用户判断哪一列才是料号列。
    """
    grid = _read_grid(ws, max_rows, max_cols)
    if not grid:
        return []
    ncols = max(len(r) for r in grid)
    out = []
    for ci in range(ncols):
        vals = []
        strict = 0
        loose = 0
        nonempty = 0
        for ri in range(len(grid)):
            v = grid[ri][ci] if ci < len(grid[ri]) else None
            if v is None or str(v).strip() == "":
                continue
            nonempty += 1
            if _looks_like_erp_partnum(v):
                strict += 1
            if _looks_like_code_loose(v):
                loose += 1
            if len(vals) < 3:
                vals.append(str(v).strip()[:24])
        if nonempty == 0:
            continue
        out.append({
            "col": ci + 1,
            "header": "",
            "samples": vals,
            "nonempty": nonempty,
            "erp_partnum_ratio": round(strict / nonempty, 2),
            "code_like_ratio": round(loose / nonempty, 2),
        })
    return out


def _row_looks_like_header(ws, col_idx: int) -> bool:
    """
    判断第 1 行在该列上是否更像"表头"而不是"数据"。

    典型表头：料号 / 零件号 / Part Number / 料号(ERP) / 编码 …
    典型数据：23.04.01106 / E2B-M12LS04-WZ-B2 / 接近开关

    规则：单元格是文本、不含数字、长度较短、且不是 ERP 料号形态 → 认为像表头。
    """
    row1 = _read_grid(ws, max_rows=1, max_cols=col_idx)
    if not row1 or not row1[0]:
        return True   # 空表 -> 当作有表头，读出来为空也无所谓
    v = row1[0][col_idx - 1] if len(row1[0]) >= col_idx else None
    if v is None:
        return True
    s = str(v).strip()
    if not s:
        return True
    # 含数字（尤其像料号/型号）→ 基本可判定是数据，不是表头
    if any(ch.isdigit() for ch in s):
        return False
    # 纯中文/英文短词 -> 像表头
    return len(s) <= 12


def read_part_numbers_from_xlsx(xlsx_path: str, sheet: str | None = None,
                                hint_col: int | None = None,
                                header_row: int | None = None) -> dict:
    """
    从 XLSX 中提取料号列。

    hint_col:   可选，1-based 列号。用户明确指定时优先用（绕过自动识别）。
    header_row: 可选，表头所在行号（1-based）。不传时自动判断。

    返回 {"ok":True, "part_numbers":[...], "header_row":n, "col":n,
          "header":"...", "sheet":"...", "how":"...", "score":n}
    """
    import openpyxl  # 已在模块顶层预热导入，此处仅为局部别名
    if not os.path.exists(xlsx_path):
        return {"ok": False, "error": f"文件不存在: {xlsx_path}"}

    wb = None
    try:
        # read_only=True 更省内存、更快；用完必须 close
        wb = openpyxl.load_workbook(xlsx_path, data_only=True, read_only=True)
    except Exception as e:
        return {"ok": False, "error": f"无法打开 XLSX: {type(e).__name__}: {e}"}

    try:
        if sheet and sheet in wb.sheetnames:
            ws = wb[sheet]
        else:
            ws = wb[wb.sheetnames[0]]

        if hint_col and hint_col >= 1:
            col_idx = int(hint_col)
            if header_row and header_row >= 0:
                hr = int(header_row)
            else:
                # 用户指定了列但没指定表头行：自动判断第 1 行是表头还是数据。
                # 若像表头 -> hr=1（数据从第 2 行开始）；否则 hr=0（第 1 行就是数据）。
                hr = 1 if _row_looks_like_header(ws, col_idx) else 0
            score, how = 1000, "user-specified"
            hdr = _read_grid(ws, max_rows=max(hr, 1), max_cols=col_idx)
            header_text = ""
            if hr >= 1 and hdr and len(hdr) >= hr and len(hdr[hr - 1]) >= col_idx:
                hv = hdr[hr - 1][col_idx - 1]
                header_text = "" if hv is None else str(hv).strip()
        else:
            hr, col_idx, header_text, score, how = _find_part_column(ws)

        # 置信度闸门：低于 600 说明没有可识别的料号列（如"给出的是元件名称清单，
        # 料号列本来就不存在"）。此时不猜，直接把候选列交给用户判断。
        if score < 600:
            cands = _column_candidates(ws, max_rows=25, max_cols=40)
            return {
                "ok": False,
                "error": (
                    "没能在这个表里识别出料号列（表中可能本来就没有料号列，"
                    "或列名不常见）。请指定列号，或告诉我哪一列是料号。"
                ),
                "need_column": True,
                "sheet": ws.title,
                "sheets": wb.sheetnames,
                "candidates": cands,
                "detected": {"col": col_idx, "header": header_text, "how": how},
            }

        # 逐行取该列的值（用 iter_rows 限定列范围，避免扫描整行）
        # hr = 表头行号；hr=0 表示第 1 行就是数据（无表头）。数据从 hr+1 行开始。
        numbers = []
        raw_count = 0
        for row in ws.iter_rows(min_row=hr + 1,
                                min_col=col_idx, max_col=col_idx,
                                values_only=True):
            raw_count += 1
            if raw_count > 200000:      # 硬上限，杜绝异常表格拖死
                break
            v = row[0] if row else None
            if v is None:
                continue
            s = str(v).strip()
            if s:
                numbers.append(s)

        # 去重保序
        seen = set()
        uniq = []
        for n in numbers:
            k = n.upper()
            if k not in seen:
                seen.add(k)
                uniq.append(n)
    finally:
        try:
            wb.close()
        except Exception:
            pass

    return {
        "ok": True,
        "part_numbers": uniq,
        "header_row": hr,
        "col": col_idx,
        "header": header_text,
        "how": how,
        "score": score,
        "sheet": ws.title,
        "sheets": wb.sheetnames if wb else [],
        "total_extracted": len(uniq),
    }


# 输出 XLSX 的列定义: (显示名, 内部数据 key)
OUT_COLS = [
    ("料号（你提供）",       "_input"),
    ("核对结果",             "_status"),
    ("ERP实际料号",          "PartNumber"),
    ("类型",                 "PartType"),
    ("描述",                 "Description"),
    ("型号",                 "ModelNumber"),
    ("图号",                 "DrawingNumber"),
    ("材质",                 "Material"),
    ("单位",                 "PartUnit"),
    ("自制/采购",            "MakeBuy"),
    ("库存(Onhand)",         "Onhand"),
    ("在途(OnOrder)",        "OnOrderQty"),
    ("需求(OnDemand)",       "OnDemandQty"),
    ("标准成本",             "StandardCost"),
    ("物料组",               "EngGroup"),
    ("版本",                 "Revision"),
    ("状态",                 "IsActivePart"),
    ("最后修改人",           "LastUser"),
    ("最后修改时间",         "LastChangeDate"),
    ("备注",                 "_note"),
]


def _clean_val(v: str) -> Any:
    """把 ERP 返回的字符串值做轻量清洗（数值转数字，便于 Excel 排序/统计）"""
    if v is None:
        return ""
    s = str(v).strip()
    if s == "":
        return ""
    # 纯数字（含小数、负号）转 float/int
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        try:
            f = float(s)
            return int(f) if f.is_integer() and abs(f) < 1e15 else f
        except Exception:
            return s
    return s


def write_result_xlsx(results: list, out_path: str, src_name: str = "") -> str:
    """把核对结果写成带格式的 XLSX，返回文件路径"""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ERP核对结果"

    # ---- 标题行 ----
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(OUT_COLS))
    tcell = ws.cell(row=1, column=1)
    tcell.value = f"2BizBox ERP 物料核对结果" + (f"  |  来源: {src_name}" if src_name else "")
    tcell.font = Font(name="微软雅黑", size=13, bold=True, color="FFFFFF")
    tcell.fill = PatternFill("solid", fgColor="1F4E79")
    tcell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 26

    # ---- 汇总行 ----
    ok_n = sum(1 for r in results if r.get("_exists"))
    miss_n = len(results) - ok_n
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(OUT_COLS))
    scell = ws.cell(row=2, column=1)
    scell.value = (f"共核对 {len(results)} 个料号：ERP 中存在 {ok_n} 个，未找到 {miss_n} 个 "
                   f"（生成时间 {datetime.datetime.now():%Y-%m-%d %H:%M}）")
    scell.font = Font(name="微软雅黑", size=10, color="333333")
    scell.fill = PatternFill("solid", fgColor="DEEBF7")
    scell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 20

    # ---- 表头 ----
    thin = Side(style="thin", color="B4C6E7")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for ci, (title, _key) in enumerate(OUT_COLS, 1):
        c = ws.cell(row=3, column=ci, value=title)
        c.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2E75B6")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[3].height = 24

    # ---- 数据行 ----
    ok_fill = PatternFill("solid", fgColor="E2EFDA")     # 浅绿=存在
    miss_fill = PatternFill("solid", fgColor="FCE4E4")   # 浅红=缺失
    alt_fill = PatternFill("solid", fgColor="F7FBFF")

    for ri, row in enumerate(results, 4):
        exists = bool(row.get("_exists"))
        for ci, (_title, key) in enumerate(OUT_COLS, 1):
            val = row.get(key, "")
            if key in ("Onhand", "OnOrderQty", "OnDemandQty", "StandardCost"):
                val = _clean_val(val)
            c = ws.cell(row=ri, column=ci, value=val)
            c.font = Font(name="微软雅黑", size=10)
            c.border = border
            c.alignment = Alignment(vertical="center", wrap_text=(key in ("Description", "_note")))
            if ci == 2:  # 核对结果列着色
                c.fill = ok_fill if exists else miss_fill
                c.font = Font(name="微软雅黑", size=10, bold=True,
                              color="1E6B34" if exists else "B00020")
                c.alignment = Alignment(horizontal="center", vertical="center")
            elif not exists and ci in (3, 4, 5):
                c.fill = miss_fill
            elif ri % 2 == 0:
                c.fill = alt_fill

    # ---- 冻结 & 列宽 ----
    ws.freeze_panes = "C4"
    widths = [18, 12, 18, 8, 38, 16, 16, 12, 8, 10, 12, 12, 12, 12, 10, 8, 8, 12, 20, 30]
    for i, w in enumerate(widths[:len(OUT_COLS)], 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # ---- 自动筛选 ----
    ws.auto_filter.ref = f"A3:{get_column_letter(len(OUT_COLS))}{3 + len(results)}"

    # ---- 第二个 sheet: 仅缺失清单（方便直接复制去ERP补建） ----
    if miss_n:
        ws2 = wb.create_sheet("未找到清单")
        ws2.cell(row=1, column=1, value="料号").font = Font(name="微软雅黑", bold=True)
        ws2.cell(row=1, column=2, value="说明").font = Font(name="微软雅黑", bold=True)
        r2 = 2
        for row in results:
            if not row.get("_exists"):
                ws2.cell(row=r2, column=1, value=row.get("_input", ""))
                ws2.cell(row=r2, column=2, value=row.get("_note", "") or "ERP 中未找到该料号")
                r2 += 1
        ws2.column_dimensions["A"].width = 22
        ws2.column_dimensions["B"].width = 40
        ws2.freeze_panes = "A2"

    wb.save(out_path)
    return out_path


def verify_parts(part_numbers: list, batch: int = 60) -> list:
    """
    批量核对料号。为控制单次 Java 进程负载，分批调用 exists 模式。
    返回 results 列表（原样 JSON 结构）
    """
    out = []
    for i in range(0, len(part_numbers), batch):
        chunk = part_numbers[i:i + batch]
        kw = ",".join(str(x).strip() for x in chunk if str(x).strip())
        r = run_bridge("exists", kw, len(chunk))
        if not r.get("ok"):
            for pn in chunk:
                out.append({"PartNumber": pn, "exists": False,
                            "error": r.get("error", "查询失败")})
            continue
        got = {x.get("PartNumber", "").upper(): x for x in r.get("results", [])}
        for pn in chunk:
            k = str(pn).strip().upper()
            if k in got:
                out.append(got[k])
            else:
                out.append({"PartNumber": pn, "exists": False,
                            "error": "ERP 未返回该料号结果"})
    return out


def build_rows(raw_results: list) -> list:
    """把 Java 返回的 results 转成 XLSX 行"""
    rows = []
    for item in raw_results:
        pn_in = item.get("PartNumber", "")
        exists = bool(item.get("exists"))
        f = item.get("fields", {}) or {}
        err = item.get("error", "")
        matched = item.get("matchedNumber", "")

        row = {k: "" for _t, k in OUT_COLS}
        row["_input"] = pn_in
        if exists:
            row["_status"] = "✔ 存在"
            row["_note"] = ""
        elif err:
            row["_status"] = "✘ 未找到" if "未找到" in err else "✘ 查询异常"
            row["_note"] = err
        else:
            row["_status"] = "✘ 未找到"
            row["_note"] = "ERP 中未找到该料号"

        # 填 ERP 字段
        for k in f:
            if k in row:
                row[k] = f[k]
        # 料号以 ERP 实际值为准
        if exists and matched:
            row["PartNumber"] = matched
        row["_exists"] = exists
        rows.append(row)
    return rows


# ==================== MCP 服务 ====================
app = Server("2bizbox-erp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="verify_parts_xlsx",
            description=(
                "【主要工具】核对 XLSX 料号清单：读取用户上传的 XLSX 表格中的料号列，"
                "逐个到 2BizBox ERP 中核对，生成一份新的 XLSX 结果表返回（含：料号、核对结果、"
                "ERP实际料号、描述、型号、材质、单位、库存、成本、最后修改人等），"
                "并在第二个 sheet 中单列未找到的料号。适合'我发表格→你查ERP→回我表格审核'的流程。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "用户上传/提供的 XLSX 文件绝对路径"},
                    "sheet": {"type": "string", "description": "工作表名，默认第一个表"},
                    "column": {"type": "integer", "description": "料号所在列号(1-based)。自动识别不准时用它明确指定"},
                    "header_row": {"type": "integer", "description": "表头所在行号(1-based)。指定 column 时若不填会自动判断；若表格无表头请传 0"},
                    "output_path": {"type": "string", "description": "结果 XLSX 输出路径；不填则自动生成到同目录"},
                    "batch": {"type": "integer", "description": "每批核对数量，默认 60", "default": 60},
                },
                "required": ["file_path"],
            },
        ),
        Tool(
            name="read_part_numbers_xlsx",
            description=(
                "只读取 XLSX 中识别到的料号列内容（不查 ERP），用于先确认料号列识别是否正确。"
                "返回料号列表、识别的表头名、所在工作表；识别不准时会返回各列样本供判断。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "XLSX 文件绝对路径"},
                    "sheet": {"type": "string", "description": "工作表名，默认第一个表"},
                    "column": {"type": "integer", "description": "料号所在列号(1-based)，可选"},
                    "header_row": {"type": "integer", "description": "表头所在行号(1-based)，可选；指定 column 时若不填会自动判断"},
                },
                "required": ["file_path"],
            },
        ),
        Tool(
            name="check_part_exists",
            description=(
                "批量核对一批料号是否在 2BizBox ERP 中存在，返回每个料号的状态、描述、库存等。"
                "适合料号不多（几十个以内）时直接传入核对。料号多且已有表格时请用 verify_parts_xlsx。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "part_numbers": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "待核对的料号列表",
                    },
                },
                "required": ["part_numbers"],
            },
        ),
        Tool(
            name="search_parts",
            description=(
                "按关键词搜索 2BizBox ERP 中的物料（部件）。"
                "会同时按『料号模糊匹配』和『描述开头匹配』两种方式查询并合并去重。"
                "例如：搜『10.01』按料号前缀；搜『不锈钢』按描述。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "搜索关键词：料号片段或描述文字"},
                    "limit": {"type": "integer", "description": "最多返回条数，默认 100", "default": 100},
                },
                "required": ["keyword"],
            },
        ),
        Tool(
            name="get_part_by_number",
            description="按精确料号查询 2BizBox ERP 中的单个物料详情（含库存）。例如料号 '10.01.00001'。",
            inputSchema={
                "type": "object",
                "properties": {
                    "part_number": {"type": "string", "description": "完整料号，如 10.01.00001"},
                },
                "required": ["part_number"],
            },
        ),
        Tool(
            name="list_parts",
            description="列出 2BizBox ERP 中的物料清单（含库存数量）。可分页，用于浏览。",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "返回条数，默认 200", "default": 200},
                },
            },
        ),
        Tool(
            name="get_part_count",
            description="查询 2BizBox ERP 中物料(部件)的总数。",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """
    全部走原生异步（asyncio 子进程 + 同步 CPU 任务直接执行），
    不使用线程池 —— 避免 Windows 下线程池 / subprocess 与 stdio event loop 相互阻塞。
    XLSX 读写是毫秒级本地 IO，直接在事件循环里执行不会造成可感知的阻塞。
    """
    # ---------- 主工具: XLSX 进 / XLSX 出 ----------
    if name == "verify_parts_xlsx":
        fp = (arguments.get("file_path") or "").strip().strip('"')
        if not fp:
            return [TextContent(type="text", text="请提供 XLSX 文件路径。")]

        col = arguments.get("column")
        try:
            col = int(col) if col not in (None, "", 0) else None
        except Exception:
            col = None

        hrow = arguments.get("header_row")
        try:
            hrow = int(hrow) if hrow not in (None, "") else None
        except Exception:
            hrow = None

        info = read_part_numbers_from_xlsx(fp, arguments.get("sheet"), col, hrow)
        if not info.get("ok"):
            if info.get("need_column"):
                lines = [f"[无法识别料号列] {info.get('error')}", ""]
                lines.append(f"工作表『{info.get('sheet')}』各列概况（前几行的样本）：")
                lines.append("")
                for c in (info.get("candidates") or [])[:12]:
                    lines.append(
                        f"  第 {c['col']} 列  样本: {'、'.join(c['samples'])}"
                        f"   (ERP料号形态命中率 {c['erp_partnum_ratio']:.0%})")
                lines.append("")
                lines.append("请告诉我哪一列是料号（例如「第 2 列」），"
                             "或用 column 参数传列号，我再继续核对。")
                return [TextContent(type="text", text="\n".join(lines))]
            return [TextContent(type="text", text=f"[读取失败] {info.get('error')}")]

        pns = info["part_numbers"]
        if not pns:
            return [TextContent(type="text", text=(
                f"在 {fp} 的『{info.get('sheet')}』表中第 {info.get('col')} 列没读到任何料号。"))]

        batch = int(arguments.get("batch", 60))
        raw = await verify_parts_async(pns, batch)
        rows = build_rows(raw)

        out_path = (arguments.get("output_path") or "").strip().strip('"')
        if not out_path:
            d = os.path.dirname(os.path.abspath(fp))
            base = os.path.splitext(os.path.basename(fp))[0]
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(d, f"{base}_ERP核对结果_{stamp}.xlsx")

        try:
            write_result_xlsx(rows, out_path, os.path.basename(fp))
        except Exception as e:
            return [TextContent(type="text", text=f"[生成结果表失败] {type(e).__name__}: {e}")]

        ok_n = sum(1 for r in rows if r["_exists"])
        miss_n = len(rows) - ok_n
        miss_list = [r["_input"] for r in rows if not r["_exists"]]

        txt = [
            "已完成 ERP 核对，结果表已生成：",
            f"  文件：{out_path}",
            "",
            f"料号列识别：工作表『{info.get('sheet')}』，第 {info.get('header_row')} 行表头，"
            f"第 {info.get('col')} 列（表头：{info.get('header')}）"
            f"［识别方式：{info.get('how')}］",
            f"共核对 {len(rows)} 个料号：ERP 中存在 {ok_n} 个，未找到 {miss_n} 个",
        ]
        if miss_list:
            show = "、".join(miss_list[:30])
            txt.append(f"未找到：{show}" + ("  …" if len(miss_list) > 30 else ""))
        txt.append("")
        txt.append("结果表含两个工作表：『ERP核对结果』(全量对照) + " +
                   ("『未找到清单』" if miss_n else "（无缺失）"))
        return [TextContent(type="text", text="\n".join(txt))]

    if name == "read_part_numbers_xlsx":
        fp = (arguments.get("file_path") or "").strip().strip('"')
        if not fp:
            return [TextContent(type="text", text="请提供 XLSX 文件路径。")]

        col = arguments.get("column")
        try:
            col = int(col) if col not in (None, "", 0) else None
        except Exception:
            col = None

        hrow = arguments.get("header_row")
        try:
            hrow = int(hrow) if hrow not in (None, "") else None
        except Exception:
            hrow = None

        info = read_part_numbers_from_xlsx(fp, arguments.get("sheet"), col, hrow)
        if not info.get("ok"):
            if info.get("need_column"):
                lines = [f"[无法识别料号列] {info.get('error')}", ""]
                lines.append(f"工作表『{info.get('sheet')}』各列概况（前几行的样本）：")
                lines.append("")
                for c in (info.get("candidates") or [])[:12]:
                    lines.append(
                        f"  第 {c['col']} 列  样本: {'、'.join(c['samples'])}"
                        f"   (ERP料号形态命中率 {c['erp_partnum_ratio']:.0%})")
                lines.append("")
                lines.append("请告诉我哪一列是料号（例如「第 2 列」），"
                             "或用 column 参数传列号。")
                return [TextContent(type="text", text="\n".join(lines))]
            return [TextContent(type="text", text=f"[读取失败] {info.get('error')}")]

        pns = info["part_numbers"]
        if not pns:
            return [TextContent(type="text", text=(
                f"在 {fp} 的『{info.get('sheet')}』表中第 {info.get('col')} 列没读到任何料号。"))]

        lines = [
            f"文件：{fp}",
            f"工作表：{info.get('sheet')}（全部表：{'、'.join(info.get('sheets', []))}）",
            f"识别到的料号列：第 {info.get('header_row')} 行表头，第 {info.get('col')} 列，"
            f"表头名『{info.get('header')}』［识别方式：{info.get('how')}］",
            f"共识别到 {len(pns)} 个料号：",
            "",
        ]
        lines += [f"  {i}. {p}" for i, p in enumerate(pns[:60], 1)]
        if len(pns) > 60:
            lines.append(f"  ...（还有 {len(pns) - 60} 个）")
        return [TextContent(type="text", text="\n".join(lines))]

    if name == "check_part_exists":
        pns = arguments.get("part_numbers", [])
        if not pns:
            return [TextContent(type="text", text="请提供料号列表。")]
        pns = [str(p).strip() for p in pns if str(p).strip()]
        raw = await verify_parts_async(pns, 60)
        rows = build_rows(raw)

        lines = [f"料号核对结果（共 {len(rows)} 个）：", ""]
        for r in rows:
            if r["_exists"]:
                oh = r.get("Onhand", "")
                oh = "" if oh in ("", None) else f"  库存={oh}"
                lines.append(f"  [OK]   {r['_input']}   {r.get('Description','')}"
                             f"  单位={r.get('PartUnit','')}{oh}")
            else:
                lines.append(f"  [缺失] {r['_input']}   ← {r.get('_note','ERP 中未找到')}")
        ok_n = sum(1 for r in rows if r["_exists"])
        lines += ["", f"合计：存在 {ok_n} 个，缺失 {len(rows) - ok_n} 个"]
        lines.append("（若需要 XLSX 结果表，请把料号清单发我，用 verify_parts_xlsx 生成）")
        return [TextContent(type="text", text="\n".join(lines))]

    if name == "search_parts":
        kw = (arguments.get("keyword") or "").strip()
        limit = int(arguments.get("limit", 100))
        if not kw:
            return [TextContent(type="text", text="请提供搜索关键词。")]

        r1, r2 = await asyncio.gather(
            run_bridge_async("like", kw, limit),
            run_bridge_async("desc", kw, limit),
        )
        merged: dict = {}
        cols: list = []
        errs = []
        for r in (r1, r2):
            if not r.get("ok"):
                errs.append(r.get("error", ""))
                continue
            for c in r.get("columns", []):
                if c not in cols:
                    cols.append(c)
            for p in r.get("parts", []):
                key = (p.get("PartNumber"), p.get("PartType"))
                if key not in merged:
                    merged[key] = p

        if not merged and errs:
            return [TextContent(type="text", text="[查询失败]\n" + "\n".join(errs))]

        data = {"ok": True, "columns": cols, "parts": list(merged.values())}
        return [TextContent(type="text", text=fmt_table(data, max_rows=limit))]

    if name == "get_part_by_number":
        pn = (arguments.get("part_number") or "").strip()
        if not pn:
            return [TextContent(type="text", text="请提供料号。")]
        r = await run_bridge_async("pk", pn, 50)
        return [TextContent(type="text", text=fmt_table(r))]

    if name == "list_parts":
        limit = int(arguments.get("limit", 200))
        r = await run_bridge_async("all", "", limit)
        return [TextContent(type="text", text=fmt_table(r, max_rows=limit))]

    if name == "get_part_count":
        r = await run_bridge_async("count", "", 1)
        if r.get("ok"):
            return [TextContent(type="text", text=f"2BizBox ERP 中物料(部件)总数：{r.get('total')}")]
        return [TextContent(type="text", text=f"[查询失败] {r.get('error')}")]

    return [TextContent(type="text", text=f"未知工具: {name}")]


async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
