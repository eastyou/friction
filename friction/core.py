# -*- coding: utf-8 -*-
"""摩擦力学习工具：核心逻辑（计算、场景匹配、测验与练习题目生成）。

说明：滑动摩擦力 f = μN 为初中教学简化公式，真实摩擦情况更复杂。
"""

import math
import random
import re
from dataclasses import dataclass
from typing import Any, List, Sequence

from .data import INCREASE_SCENARIOS, INCREASE_TIPS, REDUCE_SCENARIOS, REDUCE_TIPS

_INT_RE = re.compile(r"[+-]?\d+")


@dataclass
class QuizItem:
    """一道四选一测验题。"""

    question: str
    options: List[str]
    answer: str


@dataclass
class Question:
    """一道练习纸题目。kind 取值：type/calc/method/analysis。"""

    kind: str
    text: str
    answer: str


# ---------------------------------------------------------------------------
# 参数校验（外部输入：数值、整数）
# ---------------------------------------------------------------------------

def _parse_number(text: Any, name: str) -> float:
    """把输入转成有限 float，bool 与 NaN/Inf 一律拒绝。"""
    if isinstance(text, bool):
        raise ValueError("参数 %s 不能是布尔值" % name)
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise ValueError("参数 %s 必须是数值" % name)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("参数 %s 必须是有限数值" % name)
    return value


def _parse_int(text: Any, name: str, low: int, high: int) -> int:
    """把输入转成指定范围内的整数，bool 与小数文本一律拒绝。"""
    if isinstance(text, bool):
        raise ValueError("参数 %s 不能是布尔值" % name)
    if isinstance(text, int):
        value = text
    else:
        try:
            s = str(text).strip()
        except Exception:
            raise ValueError("参数 %s 必须是整数" % name)
        if not _INT_RE.fullmatch(s):
            raise ValueError("参数 %s 必须是整数" % name)
        value = int(s)
    if value < low or value > high:
        raise ValueError("参数 %s 必须在 [%d, %d] 范围内" % (name, low, high))
    return value


def _validate_force(force: Any) -> float:
    """校验压力 N：有限且 0 < force <= 1e6。"""
    value = _parse_number(force, "force")
    if value <= 0 or value > 1e6:
        raise ValueError("参数 force 必须在 (0, 1e6] 范围内")
    return value


def _validate_mu(mu: Any) -> float:
    """校验摩擦系数 μ：有限且 0 < mu <= 2。"""
    value = _parse_number(mu, "mu")
    if value <= 0 or value > 2.0:
        raise ValueError("参数 mu 必须在 (0, 2] 范围内")
    return value


def _validate_count(count: Any) -> int:
    """校验题目数量：1 <= count <= 30。"""
    return _parse_int(count, "count", 1, 30)


def _validate_seed(seed: Any) -> int:
    """校验随机种子：0 <= seed <= 2**31 - 1。"""
    return _parse_int(seed, "seed", 0, 2 ** 31 - 1)


# ---------------------------------------------------------------------------
# 滑动摩擦力计算
# ---------------------------------------------------------------------------

def sliding_friction(force: float, mu: float) -> float:
    """按教学简化公式 f = μN 计算滑动摩擦力，结果保留 1 位小数且不小于 0。"""
    force_value = _validate_force(force)
    mu_value = _validate_mu(mu)
    result = mu_value * force_value
    rounded = round(result, 1)
    if rounded < 0:
        rounded = 0.0
    return rounded


# ---------------------------------------------------------------------------
# 场景匹配
# ---------------------------------------------------------------------------

def _strip_whitespace(text: str) -> str:
    """去掉字符串中的全部空白字符。"""
    return "".join(text.split())


def normalize_scenario(text: str, scenarios: Sequence[str]) -> str:
    """在场景库中匹配场景名。

    规则：先去除输入中的全部空白，再依次尝试精确匹配、输入包含场景、
    场景包含输入（模糊包含匹配），命中多个时取场景名最长者；
    完全未知时抛出中文 ValueError 并列出可选场景。
    """
    if not isinstance(text, str):
        raise ValueError("场景必须是文本")
    if not text.strip():
        raise ValueError("场景不能为空，可选场景：%s" % "、".join(scenarios))
    if not scenarios:
        raise ValueError("场景库为空")

    clean_text = _strip_whitespace(text)
    cleaned = [_strip_whitespace(s) for s in scenarios]

    # 精确匹配（去空白后完全一致）
    for s in scenarios:
        if _strip_whitespace(s) == clean_text:
            return s

    hits: List[str] = []
    # 模糊包含匹配：用户输入是某个场景的子串
    for s, cs in zip(scenarios, cleaned):
        if clean_text in cs:
            hits.append(s)
    # 反向包含：某个场景是用户输入的子串（用户输入了包含场景的长句）
    for s, cs in zip(scenarios, cleaned):
        if cs in clean_text:
            hits.append(s)
    if hits:
        hits.sort(key=lambda s: len(_strip_whitespace(s)), reverse=True)
        return hits[0]

    raise ValueError("未知场景：%s，可选场景：%s" % (text, "、".join(scenarios)))


def increase_tip(scenario: str) -> str:
    """返回指定场景的增大摩擦建议，场景名支持模糊匹配。"""
    matched = normalize_scenario(scenario, INCREASE_SCENARIOS)
    tip = INCREASE_TIPS.get(matched, "")
    if not tip:
        raise ValueError("场景「%s」暂无增大摩擦建议" % matched)
    return "场景：%s\n建议（增大摩擦）：%s" % (matched, tip)


def reduce_tip(scenario: str) -> str:
    """返回指定场景的减小摩擦建议，场景名支持模糊匹配。"""
    matched = normalize_scenario(scenario, REDUCE_SCENARIOS)
    tip = REDUCE_TIPS.get(matched, "")
    if not tip:
        raise ValueError("场景「%s」暂无减小摩擦建议" % matched)
    return "场景：%s\n建议（减小摩擦）：%s" % (matched, tip)


# ---------------------------------------------------------------------------
# 测验题（四选一）
# ---------------------------------------------------------------------------

@dataclass
class _QuizTemplate:
    """四选一题目模板：题干、正确答案与候选干扰项。"""

    question: str
    correct: str
    distractors: List[str]


_QUIZ_TEMPLATES: List[_QuizTemplate] = [
    _QuizTemplate(
        "下列情景中属于滑动摩擦的是",
        "冰刀在冰面上向前滑行",
        ["推箱子未推动时箱子与地面之间", "自行车轮子在地面上滚动", "门轴转动时"],
    ),
    _QuizTemplate(
        "下列情景中属于静摩擦的是",
        "手握杯子保持静止",
        ["滑雪板在雪地上滑行", "乒乓球在地面滚动", "擦黑板时黑板擦滑动"],
    ),
    _QuizTemplate(
        "下列情景中属于滚动摩擦的是",
        "推车时轮子在地面滚动",
        ["钢笔在纸上写字", "箱子被推动前没有动", "冰壶在冰面滑动"],
    ),
    _QuizTemplate(
        "滑动摩擦力的大小主要与下列哪两个因素有关",
        "压力大小与接触面粗糙程度",
        ["物体颜色与形状", "温度与光照", "运动速度与方向"],
    ),
    _QuizTemplate(
        "其他条件不变，增大压力时滑动摩擦力会",
        "变大",
        ["变小", "不变", "变为零"],
    ),
    _QuizTemplate(
        "其他条件不变，接触面越粗糙，滑动摩擦力会",
        "越大",
        ["越小", "不变", "无法判断"],
    ),
    _QuizTemplate(
        "相同条件下，滚动摩擦与滑动摩擦相比",
        "滚动摩擦比滑动摩擦小",
        ["滚动摩擦比滑动摩擦大", "两者一样大", "滚动摩擦不存在"],
    ),
    _QuizTemplate(
        "下列做法中能增大摩擦力的是",
        "在鞋底刻上花纹",
        ["给轮轴加润滑油", "用滚动代替滑动", "把接触面磨得很光滑"],
    ),
    _QuizTemplate(
        "下列做法中能减小摩擦力的是",
        "给门轴加润滑油",
        ["在鞋底刻上花纹", "增大物体的压力", "把接触面做得更粗糙"],
    ),
    _QuizTemplate(
        "把滑动改为滚动可以",
        "减小摩擦力",
        ["增大摩擦力", "使摩擦力消失", "对摩擦力没有影响"],
    ),
    _QuizTemplate(
        "下雪天给轮胎装防滑链是为了",
        "增大摩擦力防止打滑",
        ["减小摩擦力", "让汽车更省油", "降低轮胎温度"],
    ),
    _QuizTemplate(
        "搬运重物时在箱底垫几根圆木棍是为了",
        "用滚动代替滑动来减小摩擦力",
        ["增大摩擦力", "增大对地面的压力", "使箱子更轻"],
    ),
    _QuizTemplate(
        "鞋底凹凸不平的花纹是为了",
        "增大摩擦力防止滑倒",
        ["减小摩擦力", "减小对地面的压强", "让鞋子更好看"],
    ),
]


def _build_options(template: _QuizTemplate, rng: random.Random) -> List[str]:
    """由模板生成四个互不相同的选项并随机排序。"""
    options: List[str] = [template.correct]
    for distractor in template.distractors:
        if distractor not in options:
            options.append(distractor)
        if len(options) == 4:
            break
    if len(options) < 4:
        raise ValueError("题目模板干扰项不足")
    rng.shuffle(options)
    return options


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成 count 道四选一测验题，同 seed 结果一致。"""
    count_value = _validate_count(count)
    seed_value = _validate_seed(seed)
    rng = random.Random(seed_value)
    if count_value <= len(_QUIZ_TEMPLATES):
        chosen = rng.sample(_QUIZ_TEMPLATES, count_value)
    else:
        chosen = [rng.choice(_QUIZ_TEMPLATES) for _ in range(count_value)]
    items: List[QuizItem] = []
    for template in chosen:
        options = _build_options(template, rng)
        items.append(QuizItem(question=template.question, options=options, answer=template.correct))
    return items


# ---------------------------------------------------------------------------
# 练习纸题目（四种题型混合）
# ---------------------------------------------------------------------------

_TYPE_POOL: List[List[str]] = [
    ["推箱子未推动时，箱子与地面之间的摩擦", "静摩擦"],
    ["冰刀在冰面上滑行时与冰面之间的摩擦", "滑动摩擦"],
    ["自行车轮子在地面滚动时与地面之间的摩擦", "滚动摩擦"],
    ["手握水杯保持静止时手与水杯之间的摩擦", "静摩擦"],
    ["铅笔在纸上写字时笔尖与纸之间的摩擦", "滑动摩擦"],
    ["推车前进时车轮与地面之间的摩擦", "滚动摩擦"],
    ["物体静止在斜坡上没有下滑，物体与斜面之间的摩擦", "静摩擦"],
    ["滑雪板在雪地上滑行时与雪地之间的摩擦", "滑动摩擦"],
    ["滑板在平地上滑行时轮子与地面之间的摩擦", "滚动摩擦"],
    ["人爬树时手与树干之间的摩擦", "静摩擦"],
]

_METHOD_POOL: List[List[str]] = [
    ["雪天路面滑，汽车容易打滑", "给轮胎装防滑链，增大摩擦力"],
    ["门轴转动时发出吱吱声", "给门轴加润滑油，减小摩擦力"],
    ["鞋底磨光了，走路容易滑倒", "换鞋底有花纹的新鞋，增大摩擦力"],
    ["推沉重的箱子很费力", "在箱底垫圆木棍，用滚动代替滑动，减小摩擦力"],
    ["拧瓶盖时手滑拧不开", "用毛巾包住瓶盖，增大摩擦力"],
    ["机器零件之间摩擦发热磨损", "加润滑油或使用滚动轴承，减小摩擦力"],
    ["雨天地面湿滑，走路容易摔倒", "穿防滑鞋，增大摩擦力"],
    ["拉链卡住了拉不动", "在拉链上涂蜡，减小摩擦力"],
]

_ANALYSIS_POOL: List[List[str]] = [
    ["为什么下雪天要给轮胎装上防滑链？", "防滑链增大了轮胎与冰雪路面的粗糙程度，从而增大摩擦力，防止打滑，行车更安全。"],
    ["为什么车轮胎上要做凹凸的花纹？", "花纹增大了轮胎与地面之间的粗糙程度，从而增大摩擦力，使汽车不容易打滑，刹车也更稳。"],
    ["为什么给自行车链条加润滑油后踩起来更轻松？", "润滑油使链条之间的接触面更光滑，减小了摩擦力，链条转动更顺畅，踩起来更省力。"],
    ["为什么搬运重物时在箱子底下垫圆木棍会更省力？", "圆木棍让箱子由滑动变为滚动，滚动摩擦远小于滑动摩擦，所以推起来更省力。"],
    ["为什么推箱子没推动时，箱子与地面之间也有摩擦？", "箱子受到推力但没有动，说明静摩擦力与推力平衡，静摩擦发生在两个相对静止但有相对运动趋势的物体之间。"],
    ["为什么冰面上容易滑倒？", "冰面很光滑，接触面粗糙程度很小，摩擦力很小，脚容易打滑，所以容易滑倒。"],
    ["为什么鞋底磨光滑后要尽快换新鞋？", "光滑的鞋底与地面之间摩擦很小，走路容易打滑摔倒，换新鞋后鞋底花纹增大摩擦，更安全。"],
]

_KINDS: List[str] = ["type", "calc", "method", "analysis"]

_MU_CANDIDATES: List[float] = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def _fmt_num(value: float) -> str:
    """把数值格式化为无多余尾零的字符串。"""
    if float(value).is_integer():
        return str(int(value))
    text = ("%.10f" % value).rstrip("0").rstrip(".")
    return text


def make_questions(count: int, seed: int) -> List[Question]:
    """生成 count 道练习纸题目（四类题型轮流混合），同 seed 结果一致。"""
    count_value = _validate_count(count)
    seed_value = _validate_seed(seed)
    rng = random.Random(seed_value)
    questions: List[Question] = []
    for i in range(count_value):
        kind = _KINDS[i % len(_KINDS)]
        if kind == "type":
            scene, answer = rng.choice(_TYPE_POOL)
            text = "判断摩擦类型：%s，属于哪种摩擦？" % scene
            questions.append(Question(kind="type", text=text, answer=answer))
        elif kind == "calc":
            force = rng.randint(1, 1000)
            mu = rng.choice(_MU_CANDIDATES)
            result = round(mu * force, 1)
            text = "计算摩擦力：物体受到 %d N 的压力，接触面摩擦系数为 %s，求滑动摩擦力（f = μN）。" % (force, _fmt_num(mu))
            answer = "f = μN = %s × %d = %s N" % (_fmt_num(mu), force, _fmt_num(result))
            questions.append(Question(kind="calc", text=text, answer=answer))
        elif kind == "method":
            scene, answer = rng.choice(_METHOD_POOL)
            text = "方法选择：%s，应当采用哪种增大或减小摩擦的方法？" % scene
            questions.append(Question(kind="method", text=text, answer=answer))
        else:
            scene, answer = rng.choice(_ANALYSIS_POOL)
            text = "生活场景分析：%s" % scene
            questions.append(Question(kind="analysis", text=text, answer=answer))
    return questions
