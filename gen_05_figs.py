#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《缓存与高并发》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 5 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "05-缓存与高并发-figs"


# ── 图形组件 ──────────────────────────────────────────────────

def flow_box(parts, x, y, w, h, lines, color=TEAL, size=15, align="middle", fill=CARD, weight="600"):
    parts.append(rect(x, y, w, h, fill, color, r=12, sw=1.5))
    if isinstance(lines, str):
        lines = [lines]
    lh = size + 5
    top = y + h / 2 - (len(lines) * lh) / 2 + size * 0.85
    for i, line in enumerate(lines):
        if align == "middle":
            parts.append(txt(x + w / 2, top + i * lh, line, size, INK, weight, anchor="middle"))
        else:
            parts.append(txt(x + 14, top + i * lh, line, size, INK, weight))
    return y + h


def diamond(parts, cx, cy, w, h, lines, color=BLUE, size=14.5, fill=CARD):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{color}" stroke-width="1.6"/>')
    if isinstance(lines, str):
        lines = [lines]
    lh = size + 4
    top = cy - (len(lines) * lh) / 2 + size * 0.85
    for i, line in enumerate(lines):
        parts.append(txt(cx, top + i * lh, line, size, INK, "600", anchor="middle"))


def text_width(s, size):
    return sum((size if ord(c) > 0x2000 else size * 0.55) for c in s)


def seq_arrow(parts, x1, x2, y, label, color, dashed=False, size=13.5, label_x=None):
    parts.append(arrow(x1, y, x2, y, color=color, sw=2, dash=("5,4" if dashed else None), head=9))
    if label:
        tx = label_x if label_x is not None else (x1 + x2) / 2
        w = text_width(label, size) + 12
        parts.append(rect(tx - w / 2, y - 22, w, 18, BG, BG, r=4, sw=0))
        parts.append(txt(tx, y - 9, label, size, color, "600", anchor="middle"))


def seq_note(parts, y, text, size=14, h=33):
    parts.append(rect(M, y, W - 2 * M, h, PAPER, "#cfd6d4", r=8, sw=1.2))
    parts.append(txt(M + 14, y + h / 2 + 5, text, size, INK, "600"))
    return y + h


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 多级缓存", "越近越快，也越难一致",
                  ["本地缓存 → 分布式缓存 → DB 页缓存 → 存储设备",
                   "每往下一层：容量更大、延迟更高、越靠近事实源"])
    layers = [
        ("应用本地缓存（Caffeine / 本地内存）", "~ns–μs；容量小；多实例要失效 / 短 TTL", TEAL),
        ("分布式缓存（Redis / Memcached）", "~ms；跨实例共享；分片 + 高可用 + 序列化", BLUE),
        ("数据库 Buffer Pool / OS Page Cache", "内存缓存；由数据库 / 系统管理", AMBER),
        ("存储设备（NVMe / SSD / HDD）", "持久化最终落点；事实源", GREY),
    ]
    for i, (title, desc, color) in enumerate(layers):
        y = flow_box(b, M, y, W - 2 * M, 58, [title, desc], color=color, size=14.5)
        if i < len(layers) - 1:
            b.append(arrow(W / 2, y, W / 2, y + 22, color=GREY))
            b.append(txt(W / 2 + 8, y + 16, "miss ↓ 回源", 12.5, SUB, "600"))
            y += 22
    y += 12
    y = footer_box(b, y, [
        "读延迟 ≈ 命中率×缓存延迟 + (1-命中率)×回源延迟",
        "多级 = 一致性成本叠加：失效要逐层传播",
        "缓存不是事实源：数据库才是",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 读路径", "一次读，怎么穿过三层缓存？",
                  ["本地缓存 → Redis → 数据库 → 回填",
                   "miss、穿透、并发击穿分别兜底"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2

    y = flow_box(b, main_x, y, main_w, 46, "读请求：key", color=BLUE, size=15)
    decisions = [
        (["本地缓存命中？"], ["直接返回", "（ns–μs）"], TEAL),
        (["Redis 命中？"], ["回填本地缓存", "→ 返回"], BLUE),
        (["布隆判断", "key 不存在？"], ["返回空 / 空值缓存", "（防穿透）"], AMBER),
    ]
    for i, (dl, outcome, color) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 22, color=GREY))
        y += 22
        dc = y + 38
        diamond(b, scx, dc, main_w, 76, dl, size=14)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, "是", 13.5, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 28, side_w, 56, outcome, color=color, size=13.5)
        y = dc + 38
        b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, main_x, y, main_w, 50, "singleflight：同 key 只放一个回源", color=TEAL, size=13.5)
    b.append(arrow(scx, y, scx, y + 20, color=GREY))
    y += 20
    y = flow_box(b, main_x, y, main_w, 56, ["查 DB → 回填 Redis", "与本地缓存（TTL 抖动）"], color=AMBER, size=13.5)
    b.append(arrow(scx, y, scx, y + 20, color=GREY))
    y += 20
    y = flow_box(b, main_x, y, main_w, 44, "返回结果", color=TEAL, size=14.5)
    y = footer_box(b, y + 12, [
        "空值短 TTL 防穿透；互斥重建 / 逻辑过期防击穿",
        "TTL 加抖动防雪崩；回填失败不能阻塞主流程",
        "回源要有上限：DB 连接池 / 并发 / 超时与重试",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · 缓存的三个经典问题", "穿透、击穿、雪崩",
                  ["穿透：查不存在的数据，每次请求都打库",
                   "击穿：热 key 失效瞬间大量回源；雪崩：大面积失效"])
    y = rows_card(b, y, [
        ("穿透（数据不存在）", "布隆过滤器 + 空值缓存（短 TTL）+ 参数校验"),
        ("击穿（热 key 失效）", "互斥重建 / singleflight / 逻辑过期 + 异步刷新"),
        ("雪崩（大面积失效）", "TTL 抖动 + 多级缓存 + 高可用 + 限流降级"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y = card(b, y, [
        "三者的共同点：缓存失效时，DB 要能兜住",
        "预热：大促 / 上线前把热点数据加载进缓存",
        "过期策略：Redis 惰性删除 + 定期抽查（到期≠立即删）",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "热点 key：本地缓存 + 请求合并 + 限流",
        "大 key：拆分 / 压缩 / 异步删除；定期巡检",
        "缓存降级不是可选项，是架构的一部分",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 缓存一致性", "更新 DB 再删缓存；竞态用延迟双删兜底",
                  ["写：更新数据库 → 删除缓存；读：先缓存、miss 回源回填",
                   "缓存是副本，数据库是事实源"])
    xs = [90, 280, 470]
    names = ["应用", "数据库", "缓存"]
    tags = ["业务代码", "事实源", "Redis"]
    colors = [BLUE, TEAL, AMBER]
    top = y
    head_h = 44
    for cx, name, tag, color in zip(xs, names, tags, colors):
        w = 108
        b.append(rect(cx - w / 2, top, w, head_h, CARD, color, r=10, sw=1.4))
        b.append(txt(cx, top + 19, name, 15, color, "700", anchor="middle"))
        b.append(txt(cx, top + 36, tag, 12, SUB, anchor="middle"))
    body_top = top + head_h
    body_bottom = top + 372
    for cx in xs:
        b.append(f'<line x1="{cx}" y1="{body_top}" x2="{cx}" y2="{body_bottom}" '
                 f'stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4,4"/>')

    ry = body_top + 24
    ry = seq_note(b, ry, "① 写路径：先更新数据库，再删除缓存") + 14
    seq_arrow(b, xs[0], xs[1], ry, "UPDATE 数据库", BLUE)
    ry += 38
    seq_arrow(b, xs[1], xs[0], ry, "提交成功", TEAL)
    ry += 38
    seq_arrow(b, xs[0], xs[2], ry, "DEL 缓存", AMBER, label_x=375)
    ry += 30
    ry = seq_note(b, ry, "读路径：先读缓存；miss → 读 DB → 回填") + 14
    ry = seq_note(b, ry, "竞态：读 R 在写前读到旧值，回填晚于 DEL → 旧值覆盖") + 12
    seq_arrow(b, xs[0], xs[2], ry, "迟到 SET 旧值", RED, dashed=True, label_x=375)
    ry += 26
    ry = seq_note(b, ry, "兜底：延迟双删 / binlog 订阅删缓存 / 版本号") + 10

    y = max(ry, body_bottom) + 12
    y = footer_box(b, y, [
        "删缓存失败：重试 + 补偿 + TTL 兜底",
        "强一致读：不走缓存 / 读主库 / 一致性快照",
        "缓存不是存储：别用 Redis 替代数据库事务",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 高并发写", "批量、group commit 与异步削峰",
                  ["单条写 → 批量合并 → 一次落盘；峰值进队列",
                   "队列是缓冲，不是处理能力"])
    y = section(b, y, "① 同步写优化")
    y = step(b, y, "① 请求先写内存缓冲 / 批处理队列", "小块写先攒起来", BLUE)
    y = step(b, y, "② 合并成批，一次 fsync / 一次网络往返", "group commit：吞吐换单条延迟", TEAL)
    y = step(b, y, "③ 异步刷盘 / 异步复制策略", "always / everysec / no：持久性与延迟取舍", AMBER, arrow_next=False)
    y += 6
    y = section(b, y, "② 峰值与异步")
    y = step(b, y, "① 入口 → MQ 队列（削峰）", "生产快、消费慢时先缓冲", BLUE)
    y = step(b, y, "② 消费者按 DB 能力出队（背压）", "并发 / 速率可调，积压要告警", TEAL)
    y = step(b, y, "③ 重试 / 幂等 / 死信 / 对账", "异步 = 最终一致，必须配套", PURPLE, arrow_next=False)
    y = card(b, y, [
        "group commit：批量越大吞吐越高，单条延迟也越高",
        "MQ 积压是延迟：生产 > 消费时最终仍要限流 / 扩容",
        "写多读少：先做批量 / 异步 / 分片，而不是堆缓存",
    ], color=AMBER, size=14, line_h=25)
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 热点治理", "热 key：把请求合起来、散出去",
                  ["读热点：本地缓存 / 合并 / 副本 / 拆分",
                   "写热点：分桶 / 异步聚合 / 排队 / 乐观锁"])
    y = section(b, y, "① 读热点")
    y = step(b, y, "① 发现", "按接口 TopN key、实例监控、客户端采样", BLUE)
    y = step(b, y, "② 合并", "本地缓存 + singleflight：同 key 只回源一次", TEAL)
    y = step(b, y, "③ 分散", "只读副本 / key 拆分多副本 / 多级缓存", AMBER)
    y = step(b, y, "④ 兜底", "限流保护核心流量；热点 key 单独隔离", PURPLE, arrow_next=False)
    y += 6
    y = section(b, y, "② 写热点")
    y = step(b, y, "① 拆分", "库存 / 计数器拆 N 个桶，写分散到不同桶", BLUE)
    y = step(b, y, "② 聚合", "短时间内多次写异步合并成一次", TEAL)
    y = step(b, y, "③ 串行化", "单 key 入队、单 worker 处理，吞吐换稳定", AMBER)
    y = step(b, y, "④ 冲突", "乐观锁 / 版本号 + 重试；慎用悲观锁", PURPLE, arrow_next=False)
    y = card(b, y, [
        "热点检测要看 TopN 与倾斜，平均值看不出来",
        "拆分要定义汇总规则与失败补偿；读写热点分开设计",
    ], color=TEAL, size=14, line_h=25)
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 系统保护", "限流、背压、隔离、熔断与降级",
                  ["入口峰值 > 处理能力：先排队，再限流，最后降级",
                   "缓存故障时，DB 是最后的容量瓶颈"])
    y = section(b, y, "① 保护手段")
    y = rows_card(b, y, [
        ("限流", "令牌桶 / 漏桶 / 滑动窗口；按接口 / 租户 / 热点维度"),
        ("背压", "队列阈值、消费者并发、超限拒绝；积压要告警"),
        ("隔离", "线程池 / 连接池 / 舱壁隔离，慢依赖不拖垮全部"),
        ("熔断与降级", "错误率 / 延迟阈值熔断；兜底返回、旧值或默认值"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y = section(b, y, "② 缓存故障时的降级顺序")
    y = step(b, y, "① 本地缓存 / 空值 / 布隆兜底", "先把能挡的挡掉", TEAL)
    y = step(b, y, "② 对回源限流", "保护 DB，不把回源 QPS 原样放过去", AMBER)
    y = step(b, y, "③ 熔断非核心查询", "保核心链路与写路径", BLUE)
    y = step(b, y, "④ 默认值 / 降级 / 异步补偿", "可恢复后回补；记录降级指标", PURPLE, arrow_next=False)
    y = footer_box(b, y, [
        "监控：命中率、QPS、P99、内存 / 淘汰、回源 QPS、DB 负载",
        "大促前：预热 + 容量评估 + 失效风暴 / 缓存宕机演练",
        "限流阈值按真实处理能力设，而不是入口峰值",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 缓存方案怎么选", "先问一致性，再问并发",
                  ["强一致 → 少用缓存 / 读主 / 快照读",
                   "读多写少 → 多级缓存；热点 → 合并与拆分"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2
    y = flow_box(b, main_x, y, main_w, 46, "先看：一致性 / 读写比 / 热点", color=BLUE, size=13.5)

    decisions = [
        (["能接受短时间", "读到旧值？"], ["不走缓存 / 读主", "一致性快照读"], RED, "否"),
        (["读多写少、", "热点集中？"], ["缓存收益有限", "先优化 DB / 批量"], AMBER, "否"),
        (["需要跨实例", "共享缓存？"], ["Redis / Memcached", "+ 本地二级缓存"], TEAL, "是"),
    ]
    for i, (dl, outcome, color, side_label) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 22, color=GREY))
        y += 22
        dc = y + 38
        diamond(b, scx, dc, main_w, 76, dl, size=14)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, side_label, 13.5, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 30, side_w, 60, outcome, color=color, size=13.5)
        y = dc + 38
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 15, "是" if side_label == "否" else "否", 13.5, TEAL, "700"))
    b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, main_x, y, main_w, 56, ["本地缓存（Caffeine）", "+ 短 TTL / 失效广播"], color=GREY, size=13.5)

    y = footer_box(b, y + 12, [
        "反模式：缓存当数据库 / 大 key / 无过期 / 无降级",
        "压测覆盖：全命中 / 冷启动 / 失效风暴 / 缓存宕机",
        "一致性窗口 ≈ 删缓存重试 + binlog 延迟 + TTL",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-cache-levels", fig1),
        ("fig2-read-path", fig2),
        ("fig3-cache-problems", fig3),
        ("fig4-consistency-seq", fig4),
        ("fig5-write-path", fig5),
        ("fig6-hotkey", fig6),
        ("fig7-protection", fig7),
        ("fig8-cache-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds5-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
