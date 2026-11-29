# -*- coding: utf-8 -*-
"""摩擦力学习工具：HTML/SVG 渲染（知识卡、练习纸、演示页）。

HTML/SVG 一律使用字符串拼接，全部动态文本经过 html.escape 转义。
"""

import html
import os
from typing import Sequence

from typing import List

from .data import INCREASE_SCENARIOS, INCREASE_TIPS, REDUCE_SCENARIOS, REDUCE_TIPS
from .core import Question

_KIND_LABELS = {
    "type": "摩擦类型判断",
    "calc": "计算摩擦力",
    "method": "增大减小摩擦方法选择",
    "analysis": "生活场景分析",
}

_PAGE_CSS = (
    "body{font-family:'PingFang SC','Microsoft YaHei',sans-serif;margin:0;background:#f4f6f8;color:#222}"
    "h1,h2{text-align:center}"
    ".page{max-width:820px;margin:0 auto;padding:24px}"
)


# ---------------------------------------------------------------------------
# 写文件（统一 UTF-8，OSError 转中文 ValueError）
# ---------------------------------------------------------------------------

def write_html(path: str, content: str) -> None:
    """把 HTML 内容以 UTF-8 写入文件；失败时抛中文 ValueError。"""
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as exc:
        raise ValueError("写入文件失败：%s（%s）" % (path, exc))


# ---------------------------------------------------------------------------
# 知识卡
# ---------------------------------------------------------------------------

def render_cards() -> str:
    """生成知识卡 HTML：正面为生活场景，背面为增大/减小摩擦方法。"""
    cards: List[tuple] = []
    for scenario in INCREASE_SCENARIOS:
        cards.append((scenario, "增大摩擦", INCREASE_TIPS[scenario]))
    for scenario in REDUCE_SCENARIOS:
        cards.append((scenario, "减小摩擦", REDUCE_TIPS[scenario]))

    parts: List[str] = []
    for index, (scenario, label, tip) in enumerate(cards):
        safe_scenario = html.escape(scenario)
        safe_label = html.escape(label)
        safe_tip = html.escape(tip)
        parts.append(
            '<div class="card"><div class="card-inner">'
            '<div class="card-front"><span class="tag">%s</span><p>%s</p></div>'
            '<div class="card-back"><p>方法（%s）：%s</p></div>'
            "</div></div>" % (safe_label, safe_scenario, safe_label, safe_tip)
        )

    body = "\n".join(parts)
    return _page(
        "摩擦力知识卡",
        "摩擦力知识卡 - 正面场景，背面增大/减小摩擦方法",
        _CARD_CSS,
        '<h1>摩擦力知识卡</h1>\n<p class="hint">悬停或点击卡片查看背面的方法。</p>\n'
        '<div class="grid">\n%s\n</div>' % body,
    )


_CARD_CSS = (
    ".grid{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}"
    ".card{width:230px;height:150px;perspective:800px}"
    ".card-inner{position:relative;width:100%;height:100%;transition:transform .5s;transform-style:preserve-3d}"
    ".card:hover .card-inner{transform:rotateY(180deg)}"
    ".card-front,.card-back{position:absolute;inset:0;border-radius:10px;padding:12px;"
    "backface-visibility:hidden;box-sizing:border-box;display:flex;flex-direction:column;"
    "justify-content:center;align-items:center;text-align:center}"
    ".card-front{background:#e8f1fb;border:1px solid #bcd4ee;color:#1a3d6d}"
    ".card-back{background:#fff4e6;border:1px solid #f0c98a;color:#6d3d0a;transform:rotateY(180deg)}"
    ".tag{font-size:12px;color:#8a6d3b;background:#fdf0dc;border-radius:4px;padding:2px 8px;margin-bottom:6px}"
    ".card p{margin:4px 0;font-size:14px;line-height:1.5}"
    ".hint{text-align:center;color:#666}"
)


# ---------------------------------------------------------------------------
# 练习纸
# ---------------------------------------------------------------------------

def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML，answers=True 时附带参考答案页。"""
    body: List[str] = []
    body.append('<div class="sheet">')
    body.append("<h1>摩擦力练习纸</h1>")
    body.append('<p class="meta">姓名：____________　班级：____________　日期：____________</p>')
    body.append('<div class="qlist">')
    for index, question in enumerate(questions, 1):
        label = _KIND_LABELS.get(question.kind, question.kind)
        safe_label = html.escape(label)
        safe_text = html.escape(question.text)
        body.append(
            '<div class="q"><span class="no">%d</span><span class="kind">【%s】</span>%s</div>'
            % (index, safe_label, safe_text)
        )
    body.append("</div>")
    if answers:
        body.append('<div class="answers">')
        body.append("<h2>参考答案</h2>")
        body.append('<div class="qlist">')
        for index, question in enumerate(questions, 1):
            safe_answer = html.escape(question.answer)
            body.append('<div class="q"><span class="no">%d</span>%s</div>' % (index, safe_answer))
        body.append("</div>")
        body.append("</div>")
    body.append("</div>")
    return _page(
        "摩擦力练习纸",
        "摩擦力练习纸（A4）",
        _SHEET_CSS,
        "\n".join(body),
    )


_SHEET_CSS = (
    "@page{size:A4;margin:18mm}"
    ".sheet{max-width:800px;margin:0 auto;background:#fff;padding:28px}"
    ".meta{text-align:right;color:#555;margin-bottom:20px}"
    ".qlist{display:flex;flex-direction:column;gap:18px}"
    ".q{font-size:15px;line-height:1.7;padding-bottom:14px;border-bottom:1px dashed #ccc}"
    ".no{display:inline-block;width:26px;font-weight:bold;color:#1a3d6d}"
    ".kind{color:#8a5a1a;font-size:13px;margin-right:6px}"
    ".answers{page-break-before:always;margin-top:32px}"
    ".answers h2{color:#1a6d3d}"
)


# ---------------------------------------------------------------------------
# 演示页
# ---------------------------------------------------------------------------

def _svg_sliding() -> str:
    """滑动摩擦示意 SVG：物体向右运动，摩擦力向左，压力与支持力竖直。"""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="340" height="250" viewBox="0 0 340 250">'
        '<line x1="20" y1="200" x2="320" y2="200" stroke="#555555" stroke-width="4"/>'
        '<rect x="110" y="130" width="100" height="70" fill="#cfe8ff" stroke="#333333" stroke-width="2"/>'
        '<text x="160" y="173" text-anchor="middle" font-size="15">物体</text>'
        '<text x="160" y="222" text-anchor="middle" font-size="12" fill="#666666">地面</text>'
        '<line x1="235" y1="165" x2="295" y2="165" stroke="#1a7f37" stroke-width="3"/>'
        '<polygon points="295,165 285,159 285,171" fill="#1a7f37"/>'
        '<text x="266" y="152" text-anchor="middle" font-size="14" fill="#1a7f37">v</text>'
        '<line x1="85" y1="165" x2="25" y2="165" stroke="#d1242f" stroke-width="3"/>'
        '<polygon points="25,165 35,159 35,171" fill="#d1242f"/>'
        '<text x="55" y="152" text-anchor="middle" font-size="14" fill="#d1242f">f</text>'
        '<line x1="100" y1="110" x2="100" y2="192" stroke="#7a5cd6" stroke-width="3"/>'
        '<polygon points="100,192 94,182 106,182" fill="#7a5cd6"/>'
        '<text x="100" y="100" text-anchor="middle" font-size="14" fill="#7a5cd6">N</text>'
        '<line x1="220" y1="192" x2="220" y2="110" stroke="#7a5cd6" stroke-width="3"/>'
        '<polygon points="220,110 214,120 226,120" fill="#7a5cd6"/>'
        '<text x="220" y="100" text-anchor="middle" font-size="14" fill="#7a5cd6">F</text>'
        "</svg>"
    )


def _svg_rolling() -> str:
    """滚动摩擦示意 SVG：车轮滚动前进，摩擦力较小（箭头更短）。"""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="340" height="250" viewBox="0 0 340 250">'
        '<line x1="20" y1="195" x2="320" y2="195" stroke="#555555" stroke-width="4"/>'
        '<circle cx="160" cy="150" r="45" fill="#fff3d6" stroke="#333333" stroke-width="2"/>'
        '<line x1="160" y1="105" x2="160" y2="195" stroke="#333333" stroke-width="1.5"/>'
        '<line x1="115" y1="150" x2="205" y2="150" stroke="#333333" stroke-width="1.5"/>'
        '<circle cx="160" cy="150" r="6" fill="#333333"/>'
        '<text x="160" y="240" text-anchor="middle" font-size="12" fill="#666666">地面</text>'
        '<text x="160" y="90" text-anchor="middle" font-size="14">车轮</text>'
        '<line x1="230" y1="150" x2="295" y2="150" stroke="#1a7f37" stroke-width="3"/>'
        '<polygon points="295,150 285,144 285,156" fill="#1a7f37"/>'
        '<text x="264" y="138" text-anchor="middle" font-size="14" fill="#1a7f37">v</text>'
        '<line x1="100" y1="150" x2="55" y2="150" stroke="#d1242f" stroke-width="3"/>'
        '<polygon points="55,150 65,144 65,156" fill="#d1242f"/>'
        '<text x="77" y="138" text-anchor="middle" font-size="14" fill="#d1242f">f</text>'
        "</svg>"
    )


def render_demo() -> str:
    """生成演示页 HTML：滑动与滚动摩擦 SVG 示意 + 轮胎花纹解释。"""
    paragraphs = [
        "轮胎表面凹凸不平的花纹增大了轮胎与地面之间的粗糙程度，从而增大了摩擦力。",
        "摩擦力越大，汽车起步、刹车和转弯时越不容易打滑，行驶更安全。",
        "如果轮胎表面被磨得光滑，摩擦力会明显减小，在雨天或急刹车时轮胎容易打滑，甚至失去控制。",
        "这也说明：粗糙程度是影响滑动摩擦力的重要因素之一（f = μN 中的摩擦系数 μ 就与接触面粗糙程度有关）。",
    ]
    safe_paragraphs = "\n".join(
        '<p>%s</p>' % html.escape(text) for text in paragraphs
    )
    body = (
        "<h1>摩擦力演示</h1>\n"
        "<h2>滑动摩擦与滚动摩擦示意</h2>\n"
        '<div class="figures">\n'
        '<figure>%s<figcaption>滑动摩擦：物体向右运动，摩擦力 f 向左阻碍运动，摩擦力较大</figcaption></figure>\n'
        '<figure>%s<figcaption>滚动摩擦：车轮滚动前进，滚动摩擦比滑动摩擦小得多</figcaption></figure>\n'
        "</div>\n"
        "<h2>轮胎花纹为什么是凹凸的</h2>\n"
        '<div class="explain">%s</div>' % (_svg_sliding(), _svg_rolling(), safe_paragraphs)
    )
    return _page(
        "摩擦力演示",
        "摩擦力演示 - 滑动摩擦与滚动摩擦示意",
        _DEMO_CSS,
        body,
    )


_DEMO_CSS = (
    ".figures{display:flex;flex-wrap:wrap;gap:24px;justify-content:center;margin:16px 0}"
    "figure{margin:0;text-align:center}"
    "figcaption{font-size:13px;color:#555;max-width:340px;margin-top:6px}"
    "svg{border:1px solid #ddd;border-radius:8px;background:#fff}"
    ".explain{max-width:720px;margin:0 auto;line-height:1.9;font-size:15px}"
)


# ---------------------------------------------------------------------------
# 页面骨架
# ---------------------------------------------------------------------------

def _page(title: str, description: str, css: str, body: str) -> str:
    """拼装完整的 HTML 页面。"""
    safe_title = html.escape(title)
    safe_description = html.escape(description)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        "<title>%s</title>\n"
        '<meta name="description" content="%s">\n'
        "<style>%s</style>\n"
        "</head>\n"
        "<body>\n"
        "%s\n"
        "</body>\n"
        "</html>" % (safe_title, safe_description, css, body)
    )
