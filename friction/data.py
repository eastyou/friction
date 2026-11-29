# -*- coding: utf-8 -*-
"""摩擦力学习工具：内置数据（三种摩擦类型与增大/减小摩擦场景库）。

本模块只存放静态数据与数据校验逻辑，不涉及计算与渲染。
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class FrictionType:
    """一种摩擦类型。"""

    name: str
    definition: str
    example: str


# 三种摩擦类型对比
TYPES: List[FrictionType] = [
    FrictionType(
        name="静摩擦",
        definition="两个接触面相对静止但有相对运动趋势时产生的摩擦",
        example="推箱子未推动时，箱子与地面之间的摩擦",
    ),
    FrictionType(
        name="滑动摩擦",
        definition="一个物体在另一个物体表面上滑动时产生的摩擦",
        example="冰刀在冰面上向前滑行时与冰面之间的摩擦",
    ),
    FrictionType(
        name="滚动摩擦",
        definition="一个物体在另一个物体表面上滚动时产生的摩擦",
        example="自行车轮子在地面上滚动时与地面之间的摩擦",
    ),
]

# 增大摩擦场景库（至少 8 个）
INCREASE_SCENARIOS: List[str] = [
    "下雪天给轮胎装防滑链",
    "鞋底磨光滑了容易滑倒",
    "拧瓶盖时手滑拧不开",
    "爬坡时汽车打滑上不去",
    "雨天地面湿滑走路易滑倒",
    "搬重物时手与物体打滑",
    "黑板擦擦不干净粉笔字",
    "跑步时鞋底与地面打滑",
    "用绳子捆扎货物容易松脱",
]

# 减小摩擦场景库（至少 6 个）
REDUCE_SCENARIOS: List[str] = [
    "推箱子费力",
    "搬运重物时地面摩擦大",
    "门轴转动发出响声",
    "自行车链条摩擦大",
    "拉链卡住拉不动",
    "机器零件摩擦发热磨损",
    "抽屉拉动困难",
]

# 每个增大摩擦场景对应的教学建议
INCREASE_TIPS: Dict[str, str] = {
    "下雪天给轮胎装防滑链": "防滑链增大了轮胎与冰雪路面之间的粗糙程度，从而增大摩擦力，防止轮胎打滑，行车更安全。",
    "鞋底磨光滑了容易滑倒": "更换鞋底有花纹的新鞋，增大鞋底与地面之间的粗糙程度，增大摩擦力，减少滑倒风险。",
    "拧瓶盖时手滑拧不开": "用毛巾包住瓶盖再拧，增大手与瓶盖之间的粗糙程度，增大摩擦力，更容易拧开。",
    "爬坡时汽车打滑上不去": "在车轮下垫防滑垫或撒沙土，增大轮胎与坡面之间的粗糙程度，增大摩擦力，帮助汽车爬坡。",
    "雨天地面湿滑走路易滑倒": "穿防滑鞋、放慢脚步，增大鞋底与湿滑地面之间的粗糙程度，增大摩擦力，防止滑倒。",
    "搬重物时手与物体打滑": "戴上防滑手套，增大手与物体之间的粗糙程度，增大摩擦力，搬运更稳当。",
    "黑板擦擦不干净粉笔字": "更换粗糙的黑板擦并适当增大擦拭时的压力，增大擦与黑板之间的摩擦力，擦得更干净。",
    "跑步时鞋底与地面打滑": "穿抓地力强的运动鞋，增大鞋底与地面之间的粗糙程度，增大摩擦力，跑步更稳。",
    "用绳子捆扎货物容易松脱": "把绳子拉紧或缠绕两圈，增大绳子与货物之间的压力，增大摩擦力，捆扎更牢固。",
}

# 每个减小摩擦场景对应的教学建议
REDUCE_TIPS: Dict[str, str] = {
    "推箱子费力": "在箱子底部垫上圆木棍或装上小轮子，用滚动代替滑动，减小摩擦力，推起来更省力。",
    "搬运重物时地面摩擦大": "把重物放在小车上用轮子搬运，滚动摩擦远小于滑动摩擦，从而减小摩擦力。",
    "门轴转动发出响声": "在门轴处加润滑油，使接触面更光滑，减小摩擦力，同时消除噪声。",
    "自行车链条摩擦大": "给链条加润滑油，使链条之间的接触面更光滑，减小摩擦力，转动更顺畅。",
    "拉链卡住拉不动": "在拉链上涂少量蜡或肥皂，使接触面更光滑，减小摩擦力，拉动更轻松。",
    "机器零件摩擦发热磨损": "加润滑油或改用滚动轴承，用滚动代替滑动，减小摩擦力，减少发热与磨损。",
    "抽屉拉动困难": "在抽屉滑轨上涂蜡或加滚珠轴承，使表面更光滑，减小摩擦力，拉动更轻松。",
}


def _strip_whitespace(text: str) -> str:
    """去掉字符串中的全部空白字符。"""
    return "".join(text.split())


def _validate_data() -> None:
    """模块加载时校验内置数据的完整性与一致性。"""
    if not TYPES:
        raise ValueError("内置摩擦类型不能为空")
    if len({t.name for t in TYPES}) != len(TYPES):
        raise ValueError("摩擦类型名称存在重复")
    if not all(t.name.strip() and t.definition.strip() and t.example.strip() for t in TYPES):
        raise ValueError("摩擦类型存在空字段")
    if len(TYPES) != 3:
        raise ValueError("摩擦类型必须恰好为静摩擦、滑动摩擦、滚动摩擦三种")

    if len(INCREASE_SCENARIOS) < 8:
        raise ValueError("增大摩擦场景库至少需要 8 个场景")
    if len(REDUCE_SCENARIOS) < 6:
        raise ValueError("减小摩擦场景库至少需要 6 个场景")

    for label, scenarios in (
        ("增大摩擦", INCREASE_SCENARIOS),
        ("减小摩擦", REDUCE_SCENARIOS),
    ):
        cleaned = [_strip_whitespace(s) for s in scenarios]
        if any(not c for c in cleaned):
            raise ValueError("%s场景库中存在空白场景名" % label)
        if len(set(cleaned)) != len(cleaned):
            raise ValueError("%s场景库存在重复场景" % label)

    if set(INCREASE_SCENARIOS) != set(INCREASE_TIPS.keys()):
        raise ValueError("增大摩擦场景与建议对应关系不完整")
    if set(REDUCE_SCENARIOS) != set(REDUCE_TIPS.keys()):
        raise ValueError("减小摩擦场景与建议对应关系不完整")
    if not all(v.strip() for v in INCREASE_TIPS.values()):
        raise ValueError("增大摩擦建议存在空文本")
    if not all(v.strip() for v in REDUCE_TIPS.values()):
        raise ValueError("减小摩擦建议存在空文本")


_validate_data()
