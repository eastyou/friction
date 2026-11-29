# -*- coding: utf-8 -*-
"""friction 项目测试：仅使用 unittest，覆盖数据、计算、场景匹配、题目生成、渲染与 CLI。"""

import io
import math
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from html.parser import HTMLParser
from typing import List, Optional, Tuple

import friction
from friction import (
    INCREASE_SCENARIOS,
    REDUCE_SCENARIOS,
    TYPES,
    increase_tip,
    make_questions,
    make_quiz,
    normalize_scenario,
    reduce_tip,
    sliding_friction,
)
from friction.cli import main
from friction.core import Question, QuizItem
from friction.render import render_cards, render_demo, render_sheet, write_html


def run_main(argv: List[str]) -> Tuple[int, str, str]:
    """调用 CLI 主函数并捕获 stdout/stderr。"""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def assert_parseable(text: str) -> None:
    """用 html.parser 解析，确认不抛异常。"""
    parser = HTMLParser()
    parser.feed(text)
    parser.close()


class DataValidationTests(unittest.TestCase):
    """内置数据校验。"""

    def test_types_has_three(self) -> None:
        self.assertEqual(len(TYPES), 3)

    def test_types_names_unique(self) -> None:
        names = [t.name for t in TYPES]
        self.assertEqual(len(set(names)), len(names))

    def test_types_fields_nonempty(self) -> None:
        for friction_type in TYPES:
            self.assertTrue(friction_type.name.strip())
            self.assertTrue(friction_type.definition.strip())
            self.assertTrue(friction_type.example.strip())

    def test_types_names_expected(self) -> None:
        names = {t.name for t in TYPES}
        self.assertEqual(names, {"静摩擦", "滑动摩擦", "滚动摩擦"})

    def test_increase_scenarios_min_eight(self) -> None:
        self.assertGreaterEqual(len(INCREASE_SCENARIOS), 8)

    def test_reduce_scenarios_min_six(self) -> None:
        self.assertGreaterEqual(len(REDUCE_SCENARIOS), 6)

    def test_increase_scenarios_unique(self) -> None:
        self.assertEqual(len(set(INCREASE_SCENARIOS)), len(INCREASE_SCENARIOS))

    def test_reduce_scenarios_unique(self) -> None:
        self.assertEqual(len(set(REDUCE_SCENARIOS)), len(REDUCE_SCENARIOS))

    def test_scenarios_no_blank(self) -> None:
        for scenario in INCREASE_SCENARIOS + REDUCE_SCENARIOS:
            self.assertTrue("".join(scenario.split()))

    def test_increase_tips_match(self) -> None:
        from friction.data import INCREASE_TIPS

        self.assertEqual(set(INCREASE_SCENARIOS), set(INCREASE_TIPS.keys()))

    def test_reduce_tips_match(self) -> None:
        from friction.data import REDUCE_TIPS

        self.assertEqual(set(REDUCE_SCENARIOS), set(REDUCE_TIPS.keys()))


class SlidingFrictionTests(unittest.TestCase):
    """滑动摩擦力 f = μN 计算。"""

    def test_normal(self) -> None:
        self.assertEqual(sliding_friction(50, 0.3), 15.0)

    def test_one_decimal(self) -> None:
        result = sliding_friction(0.25, 0.3)
        self.assertEqual(result, round(0.25 * 0.3, 1))

    def test_nonnegative(self) -> None:
        for force in (0.001, 1, 100, 1e6):
            for mu in (0.001, 0.5, 2.0):
                self.assertGreaterEqual(sliding_friction(force, mu), 0.0)

    def test_force_max_ok(self) -> None:
        self.assertEqual(sliding_friction(1e6, 0.5), 500000.0)

    def test_force_boundary_one_ok(self) -> None:
        self.assertEqual(sliding_friction(1, 1), 1.0)

    def test_force_zero_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(0, 0.3)

    def test_force_negative_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(-5, 0.3)

    def test_force_over_max_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(1e6 + 1, 0.3)

    def test_mu_zero_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(50, 0)

    def test_mu_negative_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(50, -0.1)

    def test_mu_over_two_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(50, 2.1)

    def test_mu_two_ok(self) -> None:
        self.assertEqual(sliding_friction(10, 2), 20.0)

    def test_nan_force_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(float("nan"), 0.3)

    def test_inf_mu_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(50, float("inf"))

    def test_bool_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction(True, 0.3)
        with self.assertRaises(ValueError):
            sliding_friction(50, False)

    def test_string_numeric_ok(self) -> None:
        self.assertEqual(sliding_friction("50", "0.3"), 15.0)

    def test_string_garbage_invalid(self) -> None:
        with self.assertRaises(ValueError):
            sliding_friction("abc", 0.3)


class ScenarioTests(unittest.TestCase):
    """场景名匹配（去空白 + 模糊包含）。"""

    def test_exact_increase(self) -> None:
        self.assertEqual(normalize_scenario("下雪天给轮胎装防滑链", INCREASE_SCENARIOS), "下雪天给轮胎装防滑链")

    def test_exact_reduce(self) -> None:
        self.assertEqual(normalize_scenario("推箱子费力", REDUCE_SCENARIOS), "推箱子费力")

    def test_whitespace_stripped(self) -> None:
        self.assertEqual(
            normalize_scenario(" 下雪天给轮胎装防滑链 ", INCREASE_SCENARIOS),
            "下雪天给轮胎装防滑链",
        )

    def test_partial_increase(self) -> None:
        self.assertEqual(normalize_scenario("防滑链", INCREASE_SCENARIOS), "下雪天给轮胎装防滑链")

    def test_partial_reduce(self) -> None:
        self.assertEqual(normalize_scenario("箱", REDUCE_SCENARIOS), "推箱子费力")

    def test_contains_scenario(self) -> None:
        text = "跑步时鞋底与地面打滑应该怎么防滑"
        self.assertEqual(normalize_scenario(text, INCREASE_SCENARIOS), "跑步时鞋底与地面打滑")

    def test_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_scenario("在月球上行走", INCREASE_SCENARIOS)

    def test_unknown_message_lists_options(self) -> None:
        with self.assertRaises(ValueError) as cm:
            normalize_scenario("在月球上行走", INCREASE_SCENARIOS)
        message = str(cm.exception)
        self.assertIn("可选场景", message)
        self.assertIn("防滑链", message)

    def test_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_scenario("   ", INCREASE_SCENARIOS)

    def test_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_scenario(123, INCREASE_SCENARIOS)

    def test_increase_tip_normal(self) -> None:
        tip = increase_tip("下雪天给轮胎装防滑链")
        self.assertIn("增大", tip)
        self.assertIn("防滑链", tip)

    def test_increase_tip_partial(self) -> None:
        tip = increase_tip("防滑链")
        self.assertIn("下雪天给轮胎装防滑链", tip)

    def test_increase_tip_contains_keyword(self) -> None:
        tip = increase_tip("雨天地面湿滑走路易滑倒")
        self.assertIn("增大摩擦", tip)

    def test_reduce_tip_normal(self) -> None:
        tip = reduce_tip("推箱子费力")
        self.assertIn("减小", tip)
        self.assertIn("滚动", tip)

    def test_reduce_tip_partial(self) -> None:
        tip = reduce_tip("箱")
        self.assertIn("推箱子费力", tip)

    def test_reduce_tip_contains_keyword(self) -> None:
        tip = reduce_tip("门轴转动发出响声")
        self.assertIn("减小摩擦", tip)


class QuizTests(unittest.TestCase):
    """四选一测验题生成。"""

    def test_make_quiz_count(self) -> None:
        items = make_quiz(10, 1)
        self.assertEqual(len(items), 10)

    def test_make_quiz_seed_reproducible(self) -> None:
        first = make_quiz(10, 7)
        second = make_quiz(10, 7)
        self.assertEqual(first, second)

    def test_make_quiz_different_seed(self) -> None:
        def key(items: List[QuizItem]) -> List[tuple]:
            return [(q.question, tuple(q.options)) for q in items]

        self.assertNotEqual(key(make_quiz(10, 1)), key(make_quiz(10, 2)))

    def test_make_quiz_four_options(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(item.options), 4)

    def test_make_quiz_options_unique(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(set(item.options)), 4)

    def test_make_quiz_contains_answer(self) -> None:
        for item in make_quiz(10, 1):
            self.assertIn(item.answer, item.options)
            self.assertTrue(item.question)

    def test_make_quiz_count_one(self) -> None:
        self.assertEqual(len(make_quiz(1, 1)), 1)

    def test_make_quiz_count_thirty(self) -> None:
        self.assertEqual(len(make_quiz(30, 1)), 30)

    def test_make_quiz_count_zero_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_make_quiz_count_over_max_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_make_quiz_count_negative_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(-1, 1)

    def test_make_quiz_seed_zero_ok(self) -> None:
        self.assertEqual(len(make_quiz(5, 0)), 5)

    def test_make_quiz_seed_max_ok(self) -> None:
        self.assertEqual(len(make_quiz(5, 2 ** 31 - 1)), 5)

    def test_make_quiz_seed_negative_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, -1)

    def test_make_quiz_seed_over_max_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 2 ** 31)

    def test_make_quiz_count_bool_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(True, 1)

    def test_make_quiz_count_float_string_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz("3.5", 1)

    def test_make_quiz_count_string_valid(self) -> None:
        self.assertEqual(len(make_quiz("5", 1)), 5)


class QuestionsTests(unittest.TestCase):
    """练习纸题目生成。"""

    def test_make_questions_count(self) -> None:
        self.assertEqual(len(make_questions(8, 1)), 8)

    def test_make_questions_seed_reproducible(self) -> None:
        self.assertEqual(make_questions(8, 3), make_questions(8, 3))

    def test_make_questions_covers_four_kinds(self) -> None:
        kinds = {q.kind for q in make_questions(8, 1)}
        self.assertEqual(kinds, {"type", "calc", "method", "analysis"})

    def test_make_questions_kinds_valid(self) -> None:
        for q in make_questions(8, 1):
            self.assertIn(q.kind, {"type", "calc", "method", "analysis"})

    def test_make_questions_text_nonempty(self) -> None:
        for q in make_questions(8, 1):
            self.assertTrue(q.text.strip())

    def test_make_questions_answer_nonempty(self) -> None:
        for q in make_questions(8, 1):
            self.assertTrue(q.answer.strip())

    def test_make_questions_count_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_make_questions_seed_invalid(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(8, -1)


class RenderTests(unittest.TestCase):
    """HTML/SVG 渲染。"""

    def test_render_cards_contains_increase(self) -> None:
        self.assertIn("防滑链", render_cards())

    def test_render_cards_contains_reduce(self) -> None:
        self.assertIn("推箱子费力", render_cards())

    def test_render_cards_parseable(self) -> None:
        assert_parseable(render_cards())

    def test_render_sheet_parseable(self) -> None:
        questions = make_questions(8, 1)
        assert_parseable(render_sheet(questions, False))

    def test_render_sheet_with_answers(self) -> None:
        questions = make_questions(8, 1)
        self.assertIn("参考答案", render_sheet(questions, True))

    def test_render_sheet_without_answers(self) -> None:
        questions = make_questions(8, 1)
        self.assertNotIn("参考答案", render_sheet(questions, False))

    def test_render_sheet_escapes_html(self) -> None:
        questions = [
            Question(kind="type", text="<script>alert(1)</script>", answer="<b>静摩擦</b>")
        ]
        html_text = render_sheet(questions, True)
        self.assertNotIn("<script>", html_text)
        self.assertIn("&lt;script&gt;", html_text)
        self.assertIn("&lt;b&gt;", html_text)

    def test_render_sheet_kind_label(self) -> None:
        questions = [Question(kind="method", text="测试", answer="答案")]
        self.assertIn("增大减小摩擦方法选择", render_sheet(questions, False))

    def test_render_demo_parseable(self) -> None:
        assert_parseable(render_demo())

    def test_render_demo_contains_svg(self) -> None:
        html_text = render_demo()
        self.assertGreaterEqual(html_text.count("<svg"), 2)

    def test_render_demo_contains_tire(self) -> None:
        self.assertIn("轮胎花纹", render_demo())

    def test_render_demo_svg_structure(self) -> None:
        html_text = render_demo()
        self.assertIn("滑动摩擦", html_text)
        self.assertIn("滚动摩擦", html_text)


class WriteHtmlTests(unittest.TestCase):
    """写文件封装。"""

    def test_write_html_creates_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "out.html")
            write_html(path, "<html></html>")
            self.assertTrue(os.path.isfile(path))

    def test_write_html_content_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "out.html")
            content = "<p>摩擦力</p>"
            write_html(path, content)
            with open(path, "r", encoding="utf-8") as f:
                self.assertEqual(f.read(), content)

    def test_write_html_bad_dir_raises(self) -> None:
        with self.assertRaises(ValueError):
            write_html("/nonexistent_dir_xyz/out.html", "<html></html>")

    def test_write_html_returns_none(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "out.html")
            self.assertIsNone(write_html(path, "<html></html>"))


class CliTests(unittest.TestCase):
    """命令行子命令与退出码。"""

    def test_main_types_success(self) -> None:
        code, out, _ = run_main(["types"])
        self.assertEqual(code, 0)
        self.assertIn("静摩擦", out)

    def test_main_types_output(self) -> None:
        _, out, _ = run_main(["types"])
        for name in ("静摩擦", "滑动摩擦", "滚动摩擦"):
            self.assertIn(name, out)

    def test_main_calc_success(self) -> None:
        code, out, _ = run_main(["calc", "--force", "50", "--mu", "0.3"])
        self.assertEqual(code, 0)
        self.assertIn("15.0", out)

    def test_main_calc_invalid_force(self) -> None:
        code, _, err = run_main(["calc", "--force", "0", "--mu", "0.3"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_calc_invalid_mu(self) -> None:
        code, _, _ = run_main(["calc", "--force", "50", "--mu", "3"])
        self.assertEqual(code, 2)

    def test_main_calc_nan(self) -> None:
        code, _, err = run_main(["calc", "--force", "nan", "--mu", "0.3"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_error_stderr_prefix(self) -> None:
        code, _, err = run_main(["increase", "--scenario", "在月球上行走"])
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("错误："))

    def test_main_increase_success(self) -> None:
        code, out, _ = run_main(["increase", "--scenario", "下雪天给轮胎装防滑链"])
        self.assertEqual(code, 0)
        self.assertIn("增大摩擦", out)

    def test_main_increase_unknown(self) -> None:
        code, _, err = run_main(["increase", "--scenario", "在月球上行走"])
        self.assertEqual(code, 2)
        self.assertIn("可选场景", err)

    def test_main_increase_partial(self) -> None:
        code, out, _ = run_main(["increase", "--scenario", "防滑链"])
        self.assertEqual(code, 0)
        self.assertIn("下雪天给轮胎装防滑链", out)

    def test_main_reduce_success(self) -> None:
        code, out, _ = run_main(["reduce", "--scenario", "推箱子费力"])
        self.assertEqual(code, 0)
        self.assertIn("减小摩擦", out)

    def test_main_reduce_unknown(self) -> None:
        code, _, _ = run_main(["reduce", "--scenario", "在月球上行走"])
        self.assertEqual(code, 2)

    def test_main_quiz_success(self) -> None:
        code, out, _ = run_main(["quiz", "--count", "3", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("第 1 题", out)

    def test_main_quiz_invalid_count(self) -> None:
        code, _, err = run_main(["quiz", "--count", "0", "--seed", "1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_quiz_invalid_seed(self) -> None:
        code, _, _ = run_main(["quiz", "--count", "3", "--seed", "-5"])
        self.assertEqual(code, 2)

    def test_main_cards_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "cards.html")
            code, out, _ = run_main(["cards", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(path))

    def test_main_sheet_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sheet.html")
            code, _, _ = run_main(["sheet", "--count", "4", "--seed", "1", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(path))

    def test_main_sheet_answers_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sheet.html")
            code, _, _ = run_main(["sheet", "--count", "4", "--seed", "1", "-o", path, "--answers"])
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("参考答案", f.read())

    def test_main_sheet_invalid_count(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sheet.html")
            code, _, _ = run_main(["sheet", "--count", "99", "-o", path])
            self.assertEqual(code, 2)

    def test_main_demo_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "demo.html")
            code, out, _ = run_main(["demo", "-o", path])
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            self.assertTrue(os.path.isfile(path))

    def test_main_cards_bad_output(self) -> None:
        code, _, err = run_main(["cards", "-o", "/nonexistent_dir_xyz/cards.html"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_no_command_system_exit(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main([])
        self.assertEqual(cm.exception.code, 2)

    def test_main_unknown_command_system_exit(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main(["frobnicate"])
        self.assertEqual(cm.exception.code, 2)

    def test_main_help_system_exit_zero(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main(["--help"])
        self.assertEqual(cm.exception.code, 0)


class ApiExposureTests(unittest.TestCase):
    """包级 API 暴露。"""

    def test_version(self) -> None:
        self.assertEqual(friction.__version__, "0.1.0")

    def test_main_api_available(self) -> None:
        self.assertTrue(callable(friction.make_quiz))
        self.assertTrue(callable(friction.make_questions))
        self.assertTrue(callable(friction.render_cards))
        self.assertTrue(callable(friction.render_sheet))
        self.assertTrue(callable(friction.render_demo))
        self.assertTrue(callable(friction.sliding_friction))
        self.assertTrue(callable(friction.increase_tip))
        self.assertTrue(callable(friction.reduce_tip))


if __name__ == "__main__":
    unittest.main()
