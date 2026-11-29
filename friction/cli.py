# -*- coding: utf-8 -*-
"""摩擦力学习工具：命令行入口。

子命令：types / calc / increase / reduce / quiz / cards / sheet / demo。
"""

import argparse
import sys
from typing import List, Optional, Sequence

from .core import (
    QuizItem,
    increase_tip,
    make_questions,
    make_quiz,
    normalize_scenario,
    reduce_tip,
    sliding_friction,
    _validate_count,
    _validate_force,
    _validate_mu,
    _validate_seed,
)
from .data import INCREASE_SCENARIOS, REDUCE_SCENARIOS, TYPES
from .render import render_cards, render_demo, render_sheet, write_html


def _ensure_utf8_console() -> None:
    """尽量把 stdout/stderr 调整为 UTF-8，失败则忽略。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="friction",
        description="初中物理：摩擦力学习工具（摩擦类型、滑动摩擦力计算、增大与减小摩擦场景库、测验与演示）。",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_types = sub.add_parser("types", help="输出三种摩擦类型的对比表")
    p_types.set_defaults(command="types")

    p_calc = sub.add_parser("calc", help="按 f = μN 计算滑动摩擦力")
    p_calc.add_argument("--force", required=True, help="压力 N（0 < force <= 1e6）")
    p_calc.add_argument("--mu", required=True, help="摩擦系数 μ（0 < mu <= 2）")
    p_calc.set_defaults(command="calc")

    p_inc = sub.add_parser("increase", help="给出增大摩擦的建议")
    p_inc.add_argument("--scenario", required=True, help="生活场景（支持模糊匹配）")
    p_inc.set_defaults(command="increase")

    p_red = sub.add_parser("reduce", help="给出减小摩擦的建议")
    p_red.add_argument("--scenario", required=True, help="生活场景（支持模糊匹配）")
    p_red.set_defaults(command="reduce")

    p_quiz = sub.add_parser("quiz", help="生成四选一测验题")
    p_quiz.add_argument("--count", type=str, default="10", help="题目数量（1..30），默认 10")
    p_quiz.add_argument("--seed", type=str, default="1", help="随机种子（0..2**31-1），默认 1")
    p_quiz.set_defaults(command="quiz")

    p_cards = sub.add_parser("cards", help="生成知识卡 HTML")
    p_cards.add_argument("-o", "--output", default="cards.html", help="输出文件路径，默认 cards.html")
    p_cards.set_defaults(command="cards")

    p_sheet = sub.add_parser("sheet", help="生成 A4 练习纸 HTML")
    p_sheet.add_argument("--count", type=str, default="8", help="题目数量（1..30），默认 8")
    p_sheet.add_argument("--seed", type=str, default="1", help="随机种子（0..2**31-1），默认 1")
    p_sheet.add_argument("-o", "--output", default="sheet.html", help="输出文件路径，默认 sheet.html")
    p_sheet.add_argument("--answers", action="store_true", help="附带参考答案页")
    p_sheet.set_defaults(command="sheet")

    p_demo = sub.add_parser("demo", help="生成演示页 HTML")
    p_demo.add_argument("-o", "--output", default="demo.html", help="输出文件路径，默认 demo.html")
    p_demo.set_defaults(command="demo")

    return parser


def _render_types() -> str:
    """生成摩擦类型对比表文本。"""
    lines: List[str] = ["摩擦类型对比表", "=" * 66]
    for friction_type in TYPES:
        lines.append("类型：%s" % friction_type.name)
        lines.append("定义：%s" % friction_type.definition)
        lines.append("例子：%s" % friction_type.example)
        lines.append("-" * 66)
    return "\n".join(lines)


def _render_calc(force: float, mu: float) -> str:
    """生成滑动摩擦力计算步骤文本。"""
    friction = sliding_friction(force, mu)
    force_text = _fmt_num(force)
    mu_text = _fmt_num(mu)
    lines = [
        "已知：压力 N = %s N，摩擦系数 μ = %s" % (force_text, mu_text),
        "步骤：滑动摩擦力 f = μN = %s × %s" % (mu_text, force_text),
        "计算：f = %.1f N" % friction,
        "结果：滑动摩擦力 f = %.1f N（说明：f = μN 为初中教学简化公式，真实摩擦情况更复杂）"
        % friction,
    ]
    return "\n".join(lines)


def _fmt_num(value: float) -> str:
    """把数值格式化为无多余尾零的字符串。"""
    if float(value).is_integer():
        return str(int(value))
    return ("%.10f" % value).rstrip("0").rstrip(".")


def _render_quiz(items: Sequence[QuizItem]) -> str:
    """把测验题渲染为文本。"""
    letters = ["A", "B", "C", "D"]
    lines: List[str] = []
    for index, item in enumerate(items, 1):
        lines.append("第 %d 题：%s" % (index, item.question))
        for letter, option in zip(letters, item.options):
            lines.append("  %s. %s" % (letter, option))
        lines.append("答案：%s" % item.answer)
    return "\n".join(lines)


def _run(args: argparse.Namespace) -> int:
    """按子命令分派执行，成功返回 0。"""
    command = args.command
    if command == "types":
        print(_render_types())
        return 0

    if command == "calc":
        force = _validate_force(args.force)
        mu = _validate_mu(args.mu)
        print(_render_calc(force, mu))
        return 0

    if command == "increase":
        scenario = normalize_scenario(args.scenario, INCREASE_SCENARIOS)
        print(increase_tip(scenario))
        return 0

    if command == "reduce":
        scenario = normalize_scenario(args.scenario, REDUCE_SCENARIOS)
        print(reduce_tip(scenario))
        return 0

    if command == "quiz":
        count = _validate_count(args.count)
        seed = _validate_seed(args.seed)
        items = make_quiz(count, seed)
        print(_render_quiz(items))
        return 0

    if command == "cards":
        write_html(args.output, render_cards())
        print("已生成知识卡文件：%s" % args.output)
        return 0

    if command == "sheet":
        count = _validate_count(args.count)
        seed = _validate_seed(args.seed)
        questions = make_questions(count, seed)
        write_html(args.output, render_sheet(questions, args.answers))
        print("已生成练习纸文件：%s" % args.output)
        return 0

    if command == "demo":
        write_html(args.output, render_demo())
        print("已生成演示文件：%s" % args.output)
        return 0

    raise ValueError("未知子命令：%s" % command)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行入口：成功返回 0，输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
