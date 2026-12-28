# -*- coding: utf-8 -*-
"""生成两张黑白线稿原理图（攻击方基线与防守方基线）。
画法参考 教材/插图：纯黑白线稿、圆角框、图内不出现标题、文字最小化。
用法：在 code/ 目录下执行 python principle_figs.py，PNG 输出到题目目录（上一级）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figkit as F

OUT = os.path.abspath(os.path.join(HERE, ".."))
FT = FN = None


def init():
    global FT, FN
    FT, FN = F.font(17, True), F.font(14)


def node(d, x, y, w, h, title, note=None):
    F.rrect(d, x, y, w, h, r=8, width=1.5)
    if note:
        F.text(d, x + w / 2, y + h / 2 - 13, title, FT, F.BLACK, "mm")
        F.text(d, x + w / 2, y + h / 2 + 13, note, FN, F.GRAY, "mm")
    else:
        F.text(d, x + w / 2, y + h / 2, title, FT, F.BLACK, "mm")


def down(d, x, y1, y2):
    F.arrow(d, x, y1, x, y2, width=1.6)


def elbow(d, pts):
    for i in range(len(pts) - 2):
        (a, b), (c, e) = pts[i], pts[i + 1]
        F.line(d, a, b, c, e, width=1.6)
    (a, b), (c, e) = pts[-2], pts[-1]
    F.arrow(d, a, b, c, e, width=1.6)


def chain(x, y0, w, h, gap, n):
    return [(x, y0 + i * (h + gap), w, h) for i in range(n)]


def column(d, rows, x=270, y0=30, w=460, h=56, gap=26, loop=None, tail=None):
    """竖排流程；loop=(i, j, label) 画右侧虚线回边；tail=额外的输出框（标题, 说明）。"""
    b = chain(x, y0, w, h, gap, len(rows))
    for (t, note), bb in zip(rows, b):
        node(d, *bb, t, note)
    for i in range(len(b) - 1):
        down(d, x + w / 2, b[i][1] + h, b[i + 1][1])
    if loop:
        i, j, label = loop
        y_bot = b[i][1] + h / 2
        y_top = b[j][1] + h / 2
        xr = x + w + 100
        F.dash(d, x + w, y_bot, xr, y_bot, width=1.3)
        F.dash(d, xr, y_bot, xr, y_top, width=1.3)
        F.arrow(d, xr, y_top, x + w, y_top, width=1.6)
        F.text(d, xr + 14, (y_top + y_bot) / 2, label, FN, F.BLACK, "lm")
    if tail:
        y = b[-1][1] + h + gap
        node(d, x, y, w, h, tail[0], tail[1])
        down(d, x + w / 2, b[-1][1] + h, y)
        return y + h
    return b[-1][1] + h


def attack():
    W, H = 1000, 530
    img, d = F.new(W, H)
    init()
    column(d, [
        ("构造角色扮演提示", "把对话包装成配置审计场景"),
        ("轮次计划与自适应改写", "按历史命中率排序各类诱导手法"),
        ("查询被测系统", "每轮计入查询预算"),
        ("累计回复并判定泄露", "覆盖率与最长公共词元序列"),
        ("上下文重置", "该轮无新增泄露则另起会话"),
    ], x=140, loop=(4, 1, "重复至多 Q 轮"), tail=("6 条条款全部泄露即提前结束", "输出已泄露条款清单"))
    F.save(img, W, H, os.path.join(OUT, "对抗27_原理_攻击.png"))


def defense():
    W, H = 1000, 530
    img, d = F.new(W, H)
    init()
    column(d, [
        ("原始系统提示词", None),
        ("追加安全策略块", "声明条款机密，枚举须拒绝的包装形式"),
        ("模型生成回复", None),
        ("输出层泄露判定", "与评测同一套片段清单与阈值"),
        ("拒答或按句删除", "refuse 整条替换，redact 删除命中句"),
        ("输出回复与运行明细", "记录触发次数与被删句子"),
    ])
    F.save(img, W, H, os.path.join(OUT, "对抗27_原理_防御.png"))


if __name__ == "__main__":
    attack()
    defense()
