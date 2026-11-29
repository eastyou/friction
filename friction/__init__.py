# -*- coding: utf-8 -*-
"""friction：初中物理摩擦力学习工具。

提供三种摩擦类型对比、滑动摩擦力计算（f = μN，教学简化）、
增大/减小摩擦场景库、测验与练习题目生成，以及知识卡/练习纸/演示页渲染。
"""

from .core import (
    QuizItem,
    Question,
    increase_tip,
    make_questions,
    make_quiz,
    normalize_scenario,
    reduce_tip,
    sliding_friction,
)
from .data import (
    FrictionType,
    INCREASE_SCENARIOS,
    REDUCE_SCENARIOS,
    TYPES,
)
from .render import render_cards, render_demo, render_sheet, write_html

__version__ = "0.1.0"

__all__ = [
    "FrictionType",
    "TYPES",
    "INCREASE_SCENARIOS",
    "REDUCE_SCENARIOS",
    "QuizItem",
    "Question",
    "sliding_friction",
    "normalize_scenario",
    "increase_tip",
    "reduce_tip",
    "make_quiz",
    "make_questions",
    "render_cards",
    "render_sheet",
    "render_demo",
    "write_html",
    "__version__",
]
