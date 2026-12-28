"""UI 自动化层：驱动已运行的 STEP 7-Micro/WIN SMART V3（Ribbon 界面，UIAutomation）。

红线（照搬 TIA MCP 的教训，不重犯）：
  1. 只接管【已经打开】的实例，绝不 OpenProject / 新建工程去顶掉用户正在编辑的工程。
  2. 绝不按进程名批量杀 MWSmartV3.exe。
  3. 编译等会改变软件状态的动作，必须调用方显式 confirm=True。
  4. 找不到控件就抛异常，绝不 catch 后静默返回空 —— 那会把失败伪装成成功。

实测状态（本机 V3.2.0 中文界面，2026-08-20）：
  read_project_tree  已实测通过（读出 CPU ST32 与全部 POU）
  compile_project    未实测 —— 用户当时正在该工程上作业，不便触发；代码按实测到的
                     控件名 Button:"编译" 编写，首次使用请在无关紧要的工程上先验。
本层依赖界面语言为简体中文；换语言或换版本控件名会变，需重新探查。
"""

import os
import re
import time

from pywinauto import Desktop, mouse
from pywinauto.keyboard import send_keys

APP_CLASS = "SmartApp"
_POU_RE = re.compile(r"^(?P<name>.+?)\s*\((?P<id>OB\d+|SBR\d+|INT\d+|FB\d+)\)$")


class UiError(Exception):
    pass


def find_app(window_title=None):
    """返回已打开的 MicroWIN 主窗口。没有则抛异常（不代劳启动）。

    window_title: 可选标题子串，用于多实例时精确指定目标窗口，避免误操作。
    """
    for w in Desktop(backend="uia").windows():
        try:
            if w.element_info.class_name == APP_CLASS:
                if window_title is None or window_title in w.window_text():
                    return w
        except Exception:
            continue
    hint = ("（按标题 %r 筛选）" % window_title) if window_title else ""
    raise UiError("未找到已运行的 STEP 7-Micro/WIN SMART%s。请先手动打开软件和工程；"
                  "本工具不会替你启动或打开工程，以免顶掉你正在编辑的内容。" % hint)


def _walk(el, want, depth=0, max_depth=7, out=None):
    if out is None:
        out = []
    if depth > max_depth:
        return out
    try:
        kids = el.children()
    except Exception:
        return out
    for k in kids:
        try:
            ctype = k.element_info.control_type
            text = (k.window_text() or "").strip()
        except Exception:
            continue
        if text and ctype in want:
            out.append((ctype, text))
        _walk(k, want, depth + 1, max_depth, out)
    return out


def read_project_tree():
    """只读读取当前工程：文件名、CPU 型号、POU 列表。已实测。"""
    app = find_app()
    title = app.window_text()
    items = [t for c, t in _walk(app, {"TreeItem"})]
    cpu = next((t for t in items if t.startswith("CPU ")), None)
    pous = []
    for t in items:
        m = _POU_RE.match(t)
        if m:
            pous.append({"name": m.group("name"), "id": m.group("id")})
    return {
        "window_title": title,
        "project_file": title.split(" - ")[0] if " - " in title else title,
        "cpu": cpu,
        "pous": pous,
        "pou_count": len(pous),
    }


def read_output_window():
    """读输出窗口文本（编译结果/错误列表）。只读。"""
    app = find_app()
    texts = [t for c, t in _walk(app, {"Text", "Edit", "ListItem"})]
    return {"lines": texts}


def compile_project(confirm=False):
    """点击 Ribbon 的【编译】并回读输出窗口。

    ⚠ 未实测。会改变软件状态（生成编译结果、可能弹错误列表），故要求 confirm=True。
    """
    if not confirm:
        raise UiError("compile_project 会操作你正在使用的软件界面，需显式传 confirm=True。"
                      "另注意：本函数尚未在真实界面上实测过。")
    app = find_app()
    for ctype, text in _walk(app, {"Button"}):
        if text == "编译":
            break
    else:
        raise UiError("Ribbon 上未找到【编译】按钮 —— 可能界面语言不是简体中文，"
                      "或当前 Ribbon 选项卡未展开到含该按钮的页。")
    btn = app.child_window(title="编译", control_type="Button")
    btn.wait("enabled", timeout=10)
    btn.click_input()
    return {"clicked": "编译", "note": "请用 read_output_window() 回读结果",
            "verified": False}


def _find_dialog(app, title, timeout=20):
    """等待应用内指定标题的对话框 Window 节点出现。找不到抛异常，绝不静默。"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for k in app.descendants():
            try:
                if k.element_info.control_type == "Window" and (k.window_text() or "").strip() == title:
                    return k
            except Exception:
                continue
        time.sleep(0.25)
    raise UiError("等待对话框 %r 超时（%ds）—— 菜单定位可能随窗口宽度/语言变化，"
                  "请用截图核对 Ribbon 布局。" % (title, timeout))


def import_pou_awl(awl_path, confirm=False, window_title=None, compile_after=True, timeout=30):
    """向【已打开的】MicroWIN 窗口导入 AWL 程序块（走界面「导入 → POU → 导入 POU」）。

    与引擎注入路线不同：本函数作用于用户当前开着的窗口，项目树会实时刷新，
    不需要关闭工程，也不注入 DLL。适用于「直接改当前打开程序」的场景。

    实测环境：简体中文 V3.2，窗口宽度 >= 640，Ribbon「文件」页可见。
    下拉菜单为软件自绘，UIA 不可枚举，故采用「UIA 定位箭头 + 相对偏移悬停 + 键盘导航」。

    ⚠ 会改变当前打开工程的内容，必须显式 confirm=True；执行期间请勿操作鼠标键盘。
    ⚠ 导入 OB1 会替换整个程序集；导入前请先手动保存工程并留备份。
    ⚠ 本路线不经过引擎五关验证，导入后请核对编译状态与输出窗口。
    """
    if not confirm:
        raise UiError("import_pou_awl 会修改当前打开工程，需显式 confirm=True。")
    if not os.path.isfile(awl_path):
        raise UiError("AWL 文件不存在：%s" % awl_path)
    awl_path = os.path.abspath(awl_path)

    app = find_app(window_title)
    wr = app.rectangle()

    # 用 UIA 定位「导入」SplitButton，取其最右端下拉箭头热区（R-4）
    btn = None
    for k in app.descendants():
        try:
            if (k.window_text() or "").strip() == "导入" and k.element_info.control_type == "SplitButton":
                btn = k
                break
        except Exception:
            continue
    if btn is None:
        raise UiError("未找到 Ribbon【导入】分体按钮 —— 请切到「文件」选项卡并确认简体中文界面。")
    r = btn.rectangle()
    arrow = (r.right - 4, (r.top + r.bottom) // 2)

    # 点击工作区空白处清掉残留菜单/tooltip，再走导入路径
    # 注意：不要点到右侧滚动条，也不要在点击后重新 set_focus（会打断菜单键盘导航）
    mouse.click(coords=(wr.left + 470, wr.top + 500))
    time.sleep(0.35)
    mouse.click(coords=arrow)
    time.sleep(0.5)
    # POU 主菜单项：相对导入箭头 (+18, +31)（V3.2 简体中文实测）
    mouse.move(coords=(arrow[0] + 18, arrow[1] + 31))
    time.sleep(0.9)
    send_keys("{RIGHT}")
    time.sleep(0.5)
    send_keys("{ENTER}")
    time.sleep(1.2)

    dlg = _find_dialog(app, "导入程序块", timeout=timeout)
    edit = None
    ok_btn = None
    for c in dlg.descendants():
        try:
            aid = c.element_info.automation_id or ""
            ct = c.element_info.control_type or ""
            tx = (c.window_text() or "").strip()
            if ct == "Edit" and aid == "1148":
                edit = c
            elif ct == "Button" and aid == "1" and tx.startswith("打开"):
                ok_btn = c
        except Exception:
            continue
    if edit is None or ok_btn is None:
        raise UiError("「导入程序块」对话框缺少文件名输入框或【打开】按钮，控件布局可能已变化。")
    edit.set_edit_text(awl_path)
    time.sleep(0.2)
    ok_btn.click_input()

    # 等待对话框消失；若弹出额外确认框（如覆盖提示），如实报错交由人工决定
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not any((k.window_text() or "").strip() == "导入程序块"
                   for k in app.descendants() if k.element_info.control_type == "Window"):
            break
        time.sleep(0.25)
    else:
        raise UiError("导入对话框未在 %ds 内关闭。" % timeout)

    extra = []
    for k in app.descendants():
        try:
            if k.element_info.control_type == "Window" and (k.window_text() or "").strip() not in ("", "导入程序块"):
                extra.append(k.window_text().strip())
        except Exception:
            continue
    if extra:
        raise UiError("导入后出现额外对话框，需人工确认：%s" % extra)

    out_lines = []
    if compile_after:
        btn_compile = None
        for k in app.descendants():
            try:
                if (k.window_text() or "").strip() == "编译" and k.element_info.control_type == "Button":
                    btn_compile = k
                    break
            except Exception:
                continue
        if btn_compile is None:
            raise UiError("导入完成但未找到【编译】按钮。")
        btn_compile.click_input()
        time.sleep(1.2)
        out_lines = read_output_window(app)["lines"]

    return {
        "window": app.window_text(),
        "imported_file": awl_path,
        "compile_clicked": compile_after,
        "output_sample": out_lines[-30:],
        "note": "当前窗口已导入；请核对输出窗口与项目树，必要时手动保存工程",
    }
