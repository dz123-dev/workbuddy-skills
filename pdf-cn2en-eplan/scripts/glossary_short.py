# -*- coding: utf-8 -*-
"""
短名回退表：仅当「完整英文名在缩放下限内仍放不下」时启用。

动机：工程图上大量标签的空间恰好只够原中文宽度（allow ≈ ext），
     完整英文（如 "Right Traverse Servo Workpiece Home Detection"）放不下；
     硬压字号会小到不可读 → 改用行业通用缩写。

规则：短名同样必须保持 key 中数字/型号/极性符号原样。
"""

SHORT = {
    # ---- 电源 / 保护 ----
    "电源1": "PS1",
    "电源2": "PS2",
    "开关电源断路器": "Pwr. Supply Breaker",
    "漏电保护器": "RCD",

    # ---- 液压站 ----
    "液压站": "Hyd. Sta.",
    "液压站总阀": "Hyd.Sta. Main Valve",
    "液压站总阀启动": "Hyd.Sta. Main Valve Start",
    "液压站总阀/打开": "Hyd.Sta. Main Valve/Open",
    "左横移液压缸": "L Traverse Hyd. Cyl.",
    "右横移液压缸": "R Traverse Hyd. Cyl.",
    "液压站左横移油缸伸出": "Hyd.Sta. L Traverse Cyl. Extend",
    "液压站左横移油缸缩回": "Hyd.Sta. L Traverse Cyl. Retract",
    "液压站右横移油缸伸出": "Hyd.Sta. R Traverse Cyl. Extend",
    "液压站右横移油缸缩回": "Hyd.Sta. R Traverse Cyl. Retract",
    "液压站右升降油缸缩回": "Hyd.Sta. R Lift Cyl. Retract",
    "右横移电磁阀伸出": "R Traverse Solenoid Ext.",
    "右横移电磁阀缩回": "R Traverse Solenoid Retr.",
    "黄油泵": "Lube Pump",

    # ---- 伺服 / 编码器 ----
    "左编码器A相": "L Encoder Ph. A",
    "左编码器B相": "L Encoder Ph. B",
    "右编码器A相": "R Encoder Ph. A",
    "右编码器B相": "R Encoder Ph. B",
    "左横移伺服方向": "L Traverse Servo Dir.",
    "右横移伺服方向": "R Traverse Servo Dir.",
    "右横移伺服脉冲": "R Traverse Servo Pulse",
    "左横移伺服工件原点检测": "L Traverse Servo Wkpc. Home Det.",
    "右横移伺服工件原点检测": "R Traverse Servo Wkpc. Home Det.",
    "左拉线编码器": "L Draw-Wire Encoder",
    "右拉线编码器": "R Draw-Wire Encoder",

    # ---- 端子 / 柜内 ----
    "双排输入端子": "Dual-Row In Term.",
    "双排输出端子": "Dual-Row Out Term.",
    "柜内端子排": "Cab. Terminal Strip",
    "柜内零排": "Cab. Neut. Bar",
    "柜内零线排": "Cab. Neut. Bar",
    "柜内接线端子": "Cab. Terminal Block",

    # ---- 信号灯 ----
    "三色灯": "Sig. Tower",
    "三色灯红": "Tower Red",
    "三色灯绿": "Tower Grn.",
    "三色灯黄": "Tower Yel.",

    # ---- 传感器 ----
    "槽型光电": "Slot Sensor",
    "对射传感器": "Thru-Beam Sensor",
    "接近开关": "Prox. Switch",
    "安全光栅 光幕": "Safety Light Curtain",

    # ---- 流程信号 ----
    "出料请求": "Unload Req.",
    "要料请求": "Material Req.",
    "齿轮箱有料检测": "Gearbox In-Pos. Det.",

    # ---- 品牌 ----
    "明纬": "MW",

    # ---- 指示灯颜色（空间极窄时） ----
    "黄": "Yel.",
    "绿": "Grn.",

    # ---- 报警灯（2026-09-20 修订版新增） ----
    "APT声光一体单灯警示灯": "APT Sound-Light Lamp",
    "CPU拓展模块/拉线编码器/报警灯": "CPU Exp. Mod./Draw-Wire Enc./Alarm Lamp",
    "CPU拓展模块/拉线编码器/": "CPU Exp. Mod./Draw-Wire Enc./",
    "红色报警灯": "Red Alarm Lamp",
    "红灯": "Red",
    "三色灯/交换机/触摸屏": "Sig. Tower/Switch/HMI",

    # ---- 光电器件端子名（空间紧时用收发缩写） ----
    "发射端": "Tx",
    "接收端": "Rx",

    # ---- 排版优化批次（2026-09-20）：让紧格标签尽量保持原字号 ----
    # 断路器族：保留极数数字，去掉冗长的 Circuit
    "4级断路器": "4P Breaker",
    "2级断路器": "2P Breaker",
    "1级断路器": "1P Breaker",
    "伺服断路器/1": "Servo CB/1",
    "伺服断路器/2": "Servo CB/2",
    "五孔插座断路器": "5-Hole Socket CB",
    "主空开": "Main CB",

    # 柜内端子/母排
    "柜内接线端子": "Cab. Term. Block",
    "柜内端子排": "Cab. Term. Strip",
    "柜内零排": "Cab. Neut. Bar",
    "24V+端子排": "24V+ Term. Strip",

    # 按钮 / 灯
    "三色灯底座": "Sig. Tower Base",

    # 传感器 / 编码器（保持 A/B 相标识）
    "接近开关": "Prox. Switch",
    "对射传感器": "Thru-Beam Sensor",
    "右编码器A相": "R Encoder Ph. A",
    "右编码器B相": "R Encoder Ph. B",
    "左编码器A相": "L Encoder Ph. A",
    "左编码器B相": "L Encoder Ph. B",
    "左拉线编码器": "L Draw-Wire Encoder",
    "右拉线编码器": "R Draw-Wire Encoder",

    # 升降 / 伺服信号
    "右升降方向": "R Lift Dir.",
    "左升降方向": "L Lift Dir.",
    "右升降原点": "R Lift Home",
    "左升降原点": "L Lift Home",
    "右升降脉冲": "R Lift Pulse",
    "左升降脉冲": "L Lift Pulse",
    "本地伺服上升": "Local Servo Up",
    "本地伺服下降": "Local Servo Down",

    # 电源 / 通信 / 结构
    "开关电源": "Pwr. Supply",
    "开关电源断路器": "Pwr. Supply CB",
    "工业交换机": "Ind. Switch",
    "外部箱体": "Ext. Enclosure",
    "用于编码器电缆连接": "For Encoder Cable",
    "铭牌区（内容以实物为准）": "Nameplate Area",
    "右安装版": "R Mounting Plate",
    "左安装版": "L Mounting Plate",
    "备用/开机": "Spare/On",

    # ---- 轴承退卸机（21 页）：窄格器件名 ----
    "屏蔽线": "Shield",
    "安全光栅": "Light Curtain",
    "光栅检测1": "Curtain Det. 1",
    "光栅检测2": "Curtain Det. 2",
    "液压站航插": "Hyd. Sta. Plug",

    # ---- 图框标题 / 窄栏长名（轴承退卸机 2026-11-04） ----
    "按钮接线图": "PB Wiring Diag.",
    "中间继电器接线图": "Interp. Relay Wrg.",
    "电气柜布局图": "Cab. Layout",
    "左横移前进伺服": "L Trav. Fwd Servo",
    "右横移前进伺服": "R Trav. Fwd Servo",
    "CPU拓展模块/1": "CPU Exp. Mod./1",
}
