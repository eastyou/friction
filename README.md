# friction

[![CI](https://github.com/eastyou/friction/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/friction/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

初中物理摩擦力学习工具：内置静摩擦、滑动摩擦、滚动摩擦三种类型对比，滑动摩擦力计算
（f = μN，教学简化），增大/减小摩擦场景库，四选一测验，以及知识卡、A4 练习纸与演示页生成。
零第三方依赖，仅使用 Python 标准库。

## 特性

- 三种摩擦类型（静摩擦、滑动摩擦、滚动摩擦）对比表：定义、常见例子一目了然。
- 滑动摩擦力计算 `calc --force 50 --mu 0.3`：按 f = μN 给出计算步骤，结果保留 1 位小数且不小于 0。
- 增大摩擦场景库 9 个、减小摩擦场景库 7 个：场景名去空白并支持模糊包含匹配
  （如输入「防滑链」即可命中「下雪天给轮胎装防滑链」），未知场景给出中文提示并列出可选场景。
- 四选一测验 `quiz`：题目覆盖摩擦类型、影响因素、增大与减小方法，选项互不相同且含正确答案，同 seed 结果一致。
- A4 练习纸 `sheet`：混合「摩擦类型判断」「计算摩擦力」「增大减小摩擦方法选择」「生活场景分析」四类题型，可附带参考答案页。
- 知识卡 `cards` 与演示页 `demo`：知识卡正面场景、背面方法；演示页含滑动摩擦与滚动摩擦的 SVG 示意图与「轮胎花纹为什么是凹凸的」解释。
- 全部参数做合法性校验（数值、范围、NaN/Inf、布尔值、空输入均拒绝），输出 HTML/SVG 文本经过 html.escape 转义。

说明：滑动摩擦力公式 f = μN 为初中教学简化模型，真实摩擦力情况（滚动摩擦机理、接触面积影响等）更复杂，本工具不适用于精密测量。

## 安装

本项目零第三方依赖，只需把仓库加入 Python 可导入路径即可：

```bash
cd friction
pip install -e .          # 安装后可直接使用 friction 命令
# 或不安装，直接用模块方式运行：
python3 -m friction --help
```

## 使用

```bash
# 摩擦类型对比表
python3 -m friction types

# 计算滑动摩擦力（f = μN）
python3 -m friction calc --force 50 --mu 0.3

# 增大摩擦建议（支持模糊匹配：输入「防滑链」也能命中）
python3 -m friction increase --scenario 下雪天给轮胎装防滑链

# 减小摩擦建议
python3 -m friction reduce --scenario 推箱子费力

# 四选一测验
python3 -m friction quiz --count 10 --seed 1

# 生成知识卡 / 练习纸 / 演示页
python3 -m friction cards -o cards.html
python3 -m friction sheet --count 8 --seed 1 -o sheet.html --answers
python3 -m friction demo -o demo.html
```

真实运行输出示例：

```text
$ python3 -m friction types
摩擦类型对比表
==================================================================
类型：静摩擦
定义：两个接触面相对静止但有相对运动趋势时产生的摩擦
例子：推箱子未推动时，箱子与地面之间的摩擦
------------------------------------------------------------------
类型：滑动摩擦
定义：一个物体在另一个物体表面上滑动时产生的摩擦
例子：冰刀在冰面上向前滑行时与冰面之间的摩擦
------------------------------------------------------------------
类型：滚动摩擦
定义：一个物体在另一个物体表面上滚动时产生的摩擦
例子：自行车轮子在地面上滚动时与地面之间的摩擦
------------------------------------------------------------------

$ python3 -m friction calc --force 50 --mu 0.3
已知：压力 N = 50 N，摩擦系数 μ = 0.3
步骤：滑动摩擦力 f = μN = 0.3 × 50
计算：f = 15.0 N
结果：滑动摩擦力 f = 15.0 N（说明：f = μN 为初中教学简化公式，真实摩擦情况更复杂）

$ python3 -m friction increase --scenario 防滑链
场景：下雪天给轮胎装防滑链
建议（增大摩擦）：防滑链增大了轮胎与冰雪路面之间的粗糙程度，从而增大摩擦力，防止轮胎打滑，行车更安全。

$ python3 -m friction reduce --scenario 推箱子费力
场景：推箱子费力
建议（减小摩擦）：在箱子底部垫上圆木棍或装上小轮子，用滚动代替滑动，减小摩擦力，推起来更省力。

$ python3 -m friction quiz --count 3 --seed 1
第 1 题：下列情景中属于滚动摩擦的是
  A. 冰壶在冰面滑动
  B. 钢笔在纸上写字
  C. 推车时轮子在地面滚动
  D. 箱子被推动前没有动
答案：推车时轮子在地面滚动
第 2 题：把滑动改为滚动可以
  A. 减小摩擦力
  B. 使摩擦力消失
  C. 增大摩擦力
  D. 对摩擦力没有影响
答案：减小摩擦力
第 3 题：下列情景中属于静摩擦的是
  A. 乒乓球在地面滚动
  B. 擦黑板时黑板擦滑动
  C. 手握杯子保持静止
  D. 滑雪板在雪地上滑行
答案：手握杯子保持静止

$ python3 -m friction cards -o cards.html
已生成知识卡文件：cards.html

$ python3 -m friction sheet --count 8 --seed 1 -o sheet.html --answers
已生成练习纸文件：sheet.html

$ python3 -m friction demo -o demo.html
已生成演示文件：demo.html
```

### 参数

| 子命令 | 参数 | 说明 | 取值范围 |
| --- | --- | --- | --- |
| `calc` | `--force` | 压力 N | 有限数值，0 < force ≤ 1e6 |
| `calc` | `--mu` | 摩擦系数 μ | 有限数值，0 < mu ≤ 2 |
| `increase` | `--scenario` | 生活场景 | 场景库中的场景，支持去空白与模糊包含匹配 |
| `reduce` | `--scenario` | 生活场景 | 场景库中的场景，支持去空白与模糊包含匹配 |
| `quiz` | `--count` | 题目数量 | 整数，1..30，默认 10 |
| `quiz` | `--seed` | 随机种子 | 整数，0..2**31-1，默认 1 |
| `sheet` | `--count` | 题目数量 | 整数，1..30，默认 8 |
| `sheet` | `--seed` | 随机种子 | 整数，0..2**31-1，默认 1 |
| `sheet` | `-o/--output` | 输出文件路径 | 默认 sheet.html |
| `sheet` | `--answers` | 附带参考答案页 | 开关 |
| `cards` | `-o/--output` | 输出文件路径 | 默认 cards.html |
| `demo` | `-o/--output` | 输出文件路径 | 默认 demo.html |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 执行成功 |
| 2 | 输入非法（数值越界、未知场景、布尔值、NaN/Inf、空输入等）或写文件失败；参数错误由 argparse 以退出码 2 终止 |

## 作为库使用

```python
import friction

# 滑动摩擦力计算（教学简化公式 f = μN）
f = friction.sliding_friction(50, 0.3)   # 15.0

# 三种摩擦类型
for t in friction.TYPES:
    print(t.name, t.definition)

# 增大/减小摩擦建议（支持模糊匹配）
print(friction.increase_tip("防滑链"))
print(friction.reduce_tip("推箱子费力"))

# 四选一测验与练习题目
items = friction.make_quiz(count=10, seed=1)
questions = friction.make_questions(count=8, seed=1)

# 渲染并写出 HTML
friction.write_html("cards.html", friction.render_cards())
friction.write_html("sheet.html", friction.render_sheet(questions, answers=True))
friction.write_html("demo.html", friction.render_demo())
```

## 开发与测试

运行测试（仅用 unittest，共 112 个测试用例，覆盖数据校验、计算边界、
场景匹配、题目生成、HTML 渲染与全部子命令）：

```bash
python3 -m unittest discover -s tests -v
```

测试在 Python 3.9 与 Python 3.15 上用例数一致且全部通过。
本项目语法兼容 Python 3.9，不使用海象运算符、match 或内置泛型等新特性。

## License

[MIT](LICENSE) © 2026 eastyou
