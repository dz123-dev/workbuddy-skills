# -*- coding: utf-8 -*-
"""
增补词表：齿轮箱检修台（2026-09 修订版，16 页）+ 齿轮箱轴承退卸机（20 页）新增条目。

命名原则（务必遵守，否则英文会压到符号）：
  1) 优先用工程图通用缩写：R/L = 右/左, Cyl. = 油缸/气缸, Det. = 检测,
     PB = 按钮, +Limit/-Limit = 正/负限位, Extend/Retract = 伸出/缩回,
     Traverse = 横移, Lift = 升降, Man./Auto = 手/自动。
  2) key 中的数字、型号、引脚号、极性符号 + - / 一律原样保留到 value。
  3) 同一行相邻的两个中文 span 各自有边界，不要靠空格去凑，靠引擎的间隔计算。
"""

EXTRA = {
    # ---- 液压 / 执行机构 ----
    "KA液压阀": "KA Hyd. Valve",
    "液压站电磁阀": "Hydraulic Solenoid Valve",
    "液压站20芯航插": "Hydraulic 20-Pin Conn.",
    "液压站左上下油缸伸出": "Hydraulic L Lift Cyl. Extend",
    "液压站左上下油缸缩回": "Hydraulic L Lift Cyl. Retract",
    "液压站右上下油缸伸出": "Hydraulic R Lift Cyl. Extend",
    "液压站右上下油缸缩回": "Hydraulic R Lift Cyl. Retract",
    "线圈": "Coil",
    "公共母线": "Common Bus",
    "所有触点公共供电": "All Contact Common Power",
    "继电器触点": "Relay Contact",

    # ---- 轴动作 / 限位 ----
    "左升降伸出": "L Lift Extend",
    "左升降缩回": "L Lift Retract",
    "左升降油缸正限位": "L Lift Cyl. +Limit",
    "左升降油缸负限位": "L Lift Cyl. -Limit",
    "右升降伸出": "R Lift Extend",
    "右升降缩回": "R Lift Retract",
    "右升降油缸正限位": "R Lift Cyl. +Limit",
    "右升降油缸负限位": "R Lift Cyl. -Limit",
    "左横移伸出": "L Traverse Extend",
    "左横移缩回": "L Traverse Retract",
    "右横移伸出": "R Traverse Extend",
    "右横移缩回": "R Traverse Retract",
    "左横移伺服正限位": "L Traverse Servo +Limit",
    "右横移伺服正限位": "R Traverse Servo +Limit",
    "左横移油缸压力检测/AI0": "L Traverse Cyl. Pressure Det./AI0",
    "左横移油缸压力检测/AI1": "L Traverse Cyl. Pressure Det./AI1",

    # ---- 按钮 / 操作 ----
    "启动按钮": "Start Button",
    "停止按钮": "Stop Button",
    "上升按钮": "Up Button",
    "下降按钮": "Down Button",
    "启动/停止按钮": "Start/Stop Button",
    "手/自动按钮": "Man./Auto Button",
    "手/自动切换": "Man./Auto Select",
    "手自动按钮/手动模式": "Man./Auto PB/Manual Mode",
    "手自动按钮/自动模式": "Man./Auto PB/Auto Mode",
    "手动按钮左升降伸出": "PB L Lift Extend",
    "手动按钮左升降缩回": "PB L Lift Retract",
    "手动按钮右升降伸出": "PB R Lift Extend",
    "手动按钮右升降缩回": "PB R Lift Retract",
    "手动按钮左横移伸出": "PB L Traverse Extend",
    "手动按钮左横移缩回": "PB L Traverse Retract",
    "手动按钮右横移伸出": "PB R Traverse Extend",
    "手动按钮右横移缩回": "PB R Traverse Retract",
    "旋转开关": "Rotary Switch",
    "开关": "Switch",
    "急停": "E-Stop",
    "手动": "Manual",
    "自动": "Auto",
    "备用": "Spare",
    "备用/1": "Spare/1",
    "备用/2": "Spare/2",
    "备用/开机": "Spare/Power-On",

    # ---- 遥控 / 伺服 ----
    "遥控器控制": "Remote Control",
    "伺服驱动器": "Servo Drive",
    "伺服上升": "Servo Up",
    "伺服下降": "Servo Down",
    "伺服上升/遥控器/": "Servo Up/Remote/",
    "伺服下降/遥控器/": "Servo Down/Remote/",
    "左升降油缸点动上升/遥控器": "L Lift Cyl. Jog Up/Remote",
    "左升降油缸点动下降/遥控器": "L Lift Cyl. Jog Down/Remote",
    "右升降油缸点动上升/遥控器": "R Lift Cyl. Jog Up/Remote",
    "右升降油缸点动下降/遥控器": "R Lift Cyl. Jog Down/Remote",

    # ---- 检测 ----
    "有料检测": "Material Det.",
    "左横移伺服工件检测": "L Traverse Servo Workpiece Det.",
    "右横移伺服工件检测": "R Traverse Servo Workpiece Det.",
    "光栅检测1": "Light Curtain Det. 1",
    "光栅检测2": "Light Curtain Det. 2",
    "安全光栅 光幕": "Safety Light Curtain",
    "出料请求": "Discharge Request",
    "要料请求": "Material Request",

    # ---- 航插 / 端子 / 柜内 ----
    "左20芯航插": "Left 20-Pin Conn.",
    "右20芯航插": "Right 20-Pin Conn.",
    "左伺服航插": "Left Servo Conn.",
    "右伺服航插": "Right Servo Conn.",
    "电动机航空插头": "Motor Aviation Plug",
    "柜内端子": "Cabinet Terminal",
    "柜内接线端子": "Cabinet Terminal Block",
    "柜内端子排": "Cabinet Terminal Strip",
    "柜内地线排": "Cabinet Ground Bar",
    "柜内零排": "Cabinet Neutral Bar",
    "柜内零线排": "Cabinet Neutral Bar",
    "地线端子": "Ground Terminal",
    "端子": "Terminal",
    "柜内右侧面柜内安装": "Cabinet Inner Right, Inside Mount",
    "柜内右侧面柜外安装": "Cabinet Inner Right, Outside Mount",
    "外部箱体/负荷开关": "External Box/Load Switch",

    # ---- 元器件 / 型号 ----
    "KA三色灯": "KA Sig. Tower",
    "KA电动机": "KA Motor",
    "KA黄油泵": "KA Grease Pump",
    "三色灯/交换机/触摸屏": "Signal Tower/Switch/HMI",
    "散热风扇": "Cooling Fan",
    "滤波器": "Filter",
    "电容": "Capacitor",
    "电源1": "Power Supply 1",
    "电源2": "Power Supply 2",
    "五孔插座": "5-Hole Socket",
    "五孔插座断路器": "5-Hole Socket Breaker",
    "E2B-M12LS04-WZ-B1，常开型.PNP": "E2B-M12LS04-WZ-B1, NO, PNP",
    "E2B-M12LS04-WZ-B2，常闭型.PNP": "E2B-M12LS04-WZ-B2, NC, PNP",
    "EA9XN5210,五孔10A": "EA9XN5210, 5-Hole 10A",
    "D4V-8112Z 滚珠摆杆": "D4V-8112Z Roller Lever",
    "E6B2-CWZ5G分辨率：2000P/R": "E6B2-CWZ5G Res.: 2000P/R",
    "WDR-240-24丨24V 10A ": "WDR-240-24 | 24V 10A",
    "WDR-240-24丨24V 10A": "WDR-240-24 | 24V 10A",
    "XB2-BD23C（两档2常开）": "XB2-BD23C (2-Pos, 2NO)",
    "XB2BS542Cφ40mm按钮头，1常闭 -": "XB2BS542C Ø40mm Button Head, 1NC -",
    "数显AX40-20 红外对射传感器": "Digital AX40-20 IR Beam Sensor",
    "12英寸": "12 inch",
    "F21-4S，智能型24V一发一收": "F21-4S, Smart 24V Tx/Rx",
    "F21-4S接收端 接线原理图": "F21-4S Receiver Wiring Diagram",
    "接收机接线图    WIRING  DIAGRAM": "Receiver Wiring Diagram",

    # ---- 品牌 ----
    "欧姆龙": "Omron",
    "CHNT/正泰": "CHNT",
    "禹鼎": "YuDing",
    "禹鼎  TELEcrane": "Telecrane",
    "AX安迅": "AX Anxun",
    "普洛菲斯/proface": "Pro-face",
    "普洛菲斯（Proface）": "Pro-face",
    "触摸屏普洛菲斯": "HMI Pro-face",

    # ---- 指示灯颜色 ----
    "红": "Red",
    "绿": "Green",
    "黄": "Yellow",
    "BLUE  蓝": "BLUE",
    "BROWN  棕": "BROWN",
    "RED  红": "RED",
    "（红 RED）": "(RED)",
    "（绿 GREEN）": "(GREEN)",
    "（黄 YELLOW）": "(YELLOW)",
    "（蓝 BLUE）": "(BLUE)",
    "（黑 BLACK）": "(BLACK)",
    "（棕 BROWN）": "(BROWN)",
    "（橙 ORANGE）": "(ORANGE)",
    "（粉红 PINK）": "(PINK)",
    "（紫 PURPLE）": "(PURPLE)",

    # ---- 方位 ----
    "上": "Up",
    "下": "Down",
    "东": "E",
    "東": "E",
    "西": "W",

    # ---- 图纸分区标题 ----
    "CPU拓展模块/1": "CPU Expansion Module/1",
    "CPU拓展模块/2": "CPU Expansion Module/2",
    "CPU拓展模块/拉线编码器/": "CPU Expansion Module/Draw-Wire Encoder/",
    "传感器/按钮/接线图": "Sensor/PB/Wiring Diagram",
    "传感器/按钮/继电器接线": "Sensor/PB/Relay Wiring",
    "传感器/按钮/编码器/接线图": "Sensor/PB/Encoder/Wiring Diagram",
    "触摸屏开孔尺寸": "HMI Cutout Size",
    "按钮开孔尺寸": "Button Cutout Size",
    "铭牌区（内容以实物为准）": "Nameplate Area (See Actual Unit)",

    # ---- 长注释 ----
    "///24v+ 备用 常闭触点 不按急停：橙 - 红导通；按下急停：橙 - 红断开///":
        "///24v+ Spare NC Contact  E-stop Released: Orange-Red ON; Pressed: OFF///",
    "24v+  常闭触点 不按急停：橙 - 红导通；按下急停：橙 - 红断开":
        "24v+  Spare NC Contact  E-stop Released: Orange-Red ON; Pressed: OFF",

    # ---- 部件汇总表标题 ----
    "部件汇总表 :": "Parts List :",
    "部件汇总表 : EA9XN5210 -": "Parts List : EA9XN5210 -",
    "部件汇总表 : F21-4S - XB2BA41C": "Parts List : F21-4S - XB2BA41C",
    "部件汇总表 : RPM22BD + RPZF2 - 1NTF2": "Parts List : RPM22BD + RPZF2 - 1NTF2",

    # ================= 齿轮箱检修台 2026-09-20 修订版 新增 =================
    "红色报警灯": "Red Alarm Lamp",
    "红灯": "Red Lamp",
    "蜂鸣": "Buzzer",
    "TL-702L/红色": "TL-702L/Red",
    "APT声光一体单灯警示灯": "APT Audible-Visual Warning Lamp",
    "交换机/触摸屏": "Switch/HMI",
    "CPU拓展模块/拉线编码器/报警灯": "CPU Expansion Module/Draw-Wire Encoder/Alarm Lamp",

    # ============ 标题栏 / 零件表 定名 ============
    # 目的：让这些「同表同行」的词在**原字号**下就放得下，从而不再出现
    #       "订货编号10.63pt | 数量10.28 | 单价8.83 | 总价8.01" 这种行内字号参差。
    # 每条都已用 helv 实测：满字号所需宽度 ≤ 单元格可用宽度。
    "页数": "Pg. No.",
    "页": "Pg.",
    "原始项目": "Src. Proj.",
    "数量": "Qty",
    "单价": "Unit",
    "总价": "Total",
    "制造商": "Mfr.",
    "描述": "Desc.",
    "明纬": "MW",
    "光电对射/发射端": "Beam Pair/Transmitter",
    "光电对射/接收端": "Beam Pair/Receiver",

    # ============ 齿轮箱轴承退卸机（21 页 / 903 span / UDGGBA+SimSun）============
    # p1~p2 部件表
    "工业四口交换机 POE": "Ind. 4-Port Switch POE",
    "工业四口交换机POE": "Ind. 4-Port Switch POE",
    "AX40-20/PRO版": "AX40-20/PRO Ver.",
    "E6B2-CWZ5G（编码器）": "E6B2-CWZ5G (Encoder)",
    "散热风扇/120*120*25": "Cooling Fan/120*120*25",
    "E2B-M12LS04-WZ-B2（接近开关）": "E2B-M12LS04-WZ-B2 (Prox. Switch)",

    # p6~p9 航插 / 屏蔽
    "液压站航插": "Hyd. Sta. Aviation Plug",
    "屏蔽线": "Shielded Cable",
    "伺服编码器航插": "Servo Encoder Connector",
    "伺服电机航插": "Servo Motor Connector",
    "电气柜后门航插开孔视图": "Cabinet Rear Door Connector Cutout View",

    # p7 编码器接线说明块
    #   原图 "30mA" + "以下" 两段紧邻，读作 "30mA 以下" = ≤30mA，故 以下 -> max
    "以下": "max",
    "主回路": "Main Circuit",
    "输出信号": "Output Signal",
    "A相、B相、Z相为相同回路": "Ph. A/B/Z Share Common",
    "(黑:A相、白:B相、橙:Z相)": "(BLACK:A, WHITE:B, ORANGE:Z)",
    # 三相脉冲输出：三兄弟必须同族同形（并排出现，混用长短名会显得不齐）
    "A 相脉冲输出": "Ph. A Pulse Out",
    "B 相脉冲输出": "Ph. B Pulse Out",
    "Z 相（零位）输出": "Ph. Z (Zero) Out",
    "电源 +V   DC12~24V": "Power +V  DC12~24V",
    "电源 0V（公共）": "Power 0V (Common)",
    "棕 BROWN": "BROWN",
    "蓝 BLUE": "BLUE",
    "白 WHITE": "WHITE",
    "黑 BLACK": "BLACK",
    "橙 ORANGE": "ORANGE",

    # p8/p18/p19/p21
    "按钮接线图": "Pushbutton Wiring Diagram",
    "传感器/编码器": "Sensor/Encoder",
    "安全光栅": "Safety Light Curtain",
    "右横移油缸压力检测/AI1": "R Traverse Cyl. Pressure Det./AI1",
    "黄油泵电源+": "Lube Pump Power +",
    "黄油泵电源-": "Lube Pump Power -",
    "KA黄油泵/1": "KA Lube Pump/1",

    # ---- 2026-11-04 两册新版本新增 ----
    "部件汇总表 : /1": "Parts List : /1",
    "部件汇总表 : /2": "Parts List : /2",
    "部件汇总表 :/2": "Parts List :/2",
    "三色灯/传感器": "Sig. Tower/Sensor",
    "CPU拓展模块/2   交换机": "CPU Exp. Mod./2   Switch",
    "750W伺服电机": "750W Servo Motor",
    "伺服驱动器/750W": "Servo Drive/750W",

    # ---- 2026-11-14（电气图纸/ 目录下的新版） ----
    "进线端子": "Incoming Terminal",
    "外部进线端子": "Ext. Incoming Terminal",
    "零线端子排": "Neutral Terminal Strip",
    "地线端子排": "Earth Terminal Strip",
    "传感器/按钮": "Sensor/PB",
    "右安装版俯视图": "R Mounting Plate Top View",
    "刹车电阻": "Braking Resistor",
    "刹车电阻/300W40R": "Braking Resistor/300W40R",
    "120*120*25 DC24V 含油": "120*120*25 DC24V Oiled",
    "柜内左侧面柜内安装": "Cab. Left Side, In-Cab. Mount",
}
