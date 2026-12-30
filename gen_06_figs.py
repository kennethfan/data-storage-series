#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《异步与削峰》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 6 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "06-异步与削峰-figs"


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


def box_row(parts, y, items, w, gap, h=50, size=14.5, arrows=True):
    """一行等宽框，items = [(文本, 颜色)]；框间画箭头。返回底部 y。"""
    n = len(items)
    x0 = (W - (n * w + (n - 1) * gap)) / 2
    for i, (label, color) in enumerate(items):
        x = x0 + i * (w + gap)
        parts.append(rect(x, y, w, h, CARD, color, r=10, sw=1.5))
        parts.append(txt(x + w / 2, y + h / 2 + size * 0.36, label, size, color, "700", anchor="middle"))
        if arrows and i < n - 1:
            parts.append(arrow(x + w, y + h / 2, x + w + gap, y + h / 2, color=GREY, sw=1.6, head=7))
    return y + h


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 同步与异步", "把延迟从用户路径挪到链路",
                  ["同步：A→B→C 串联，任一慢 / 挂都放大等待与重试",
                   "异步：入口写队列即返回；消费端按能力处理 → 最终一致"])
    y = section(b, y, "① 同步：延迟叠加")
    y = box_row(b, y, [("请求", BLUE), ("服务 A", BLUE), ("服务 B", BLUE), ("服务 C", BLUE)],
                w=112, gap=14, h=50)
    b.append(txt(M, y + 18, "延迟 = A + B + C；任一下游慢 / 挂都会拖住请求；重试会放大流量", 13.5, SUB))
    y += 34
    y = section(b, y, "② 异步：写队列即返回")
    y = box_row(b, y, [("请求", BLUE), ("服务 A", BLUE), ("MQ 队列", AMBER)], w=150, gap=18, h=50)
    b.append(txt(M, y + 18, "入口立即返回；MQ 负责缓冲、重试与削峰", 13.5, SUB))
    y += 32
    y = box_row(b, y, [("消费者组", TEAL), ("服务 B / C", TEAL)], w=230, gap=24, h=50)
    b.append(txt(M, y + 18, "消费端按能力处理；失败重试 / 死信 / 对账", 13.5, SUB))
    y += 30
    y = footer_box(b, y, [
        "收益：解耦 / 削峰 / 可重试 / 吞吐",
        "代价：最终一致 / 重复乱序 / 积压与对账",
        "先问：必须现在做吗？能幂等重试吗？",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 消息模型", "点对点、发布订阅与消费组",
                  ["点对点：一条消息被一个消费者处理",
                   "发布订阅：每个订阅组都收到；分区决定并行度"])
    y = section(b, y, "① 点对点（工作队列）")
    y = box_row(b, y, [("生产者", BLUE), ("队列 Q", AMBER), ("消费者（竞争）", TEAL)], w=150, gap=18, h=50)
    b.append(txt(M, y + 18, "同组竞争：一条消息只给一个消费者", 13.5, SUB))
    y += 32
    y = section(b, y, "② 发布订阅")
    y = box_row(b, y, [("生产者", BLUE), ("Topic", AMBER), ("订阅组 A / B", TEAL)], w=150, gap=18, h=50)
    b.append(txt(M, y + 18, "组间广播、组内竞争：每个订阅组各收到一份", 13.5, SUB))
    y += 34
    y = section(b, y, "③ 分区与消费组")
    y = rows_card(b, y, [
        ("partition 内有序", "同一 key 固定到同一分区；分区同一时刻只给组内一个消费者"),
        ("消费组", "组内负载均衡、组间广播；增减消费者触发 rebalance"),
        ("并行度上限", "Kafka 并行度 = 分区数；消费者多于分区会闲置"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "至少一次投递更常见 → 消费端必须幂等",
        "全局有序 = 单分区，吞吐代价高",
        "选型看顺序 / 延迟 / 事务 / 保留期 / 运维",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · 批量与 group commit", "多条写，一次落盘",
                  ["batch 越大吞吐越高，单条延迟也越高",
                   "一次 fsync 覆盖多条：摊薄固定成本"])
    y = section(b, y, "① 逐条落盘：每条一次 fsync")
    y = box_row(b, y, [("T1", TEAL), ("T2", TEAL), ("T3", TEAL), ("T4", TEAL)], w=112, gap=14, h=44)
    b.append(txt(M, y + 18, "4 次落盘 + 4 次等待；固定成本 × 4", 13.5, SUB))
    y += 34
    y = section(b, y, "② group commit：合并成一次")
    b.append(rect(M, y, W - 2 * M, 46, CARD, BLUE, r=10, sw=1.5))
    b.append(txt(W / 2, y + 29, "T1 + T2 + T3 + T4 → 一次 fsync", 15, BLUE, "700", anchor="middle"))
    y += 46
    b.append(txt(M, y + 18, "固定成本被摊薄；单条延迟由等待窗口（linger / 合并窗口）决定", 13.5, SUB))
    y += 34
    y = section(b, y, "③ 代价与参数")
    y = rows_card(b, y, [
        ("batch size ↑", "吞吐 ↑；单条等待 ↑；失败重试粒度变粗"),
        ("linger / 等待窗口 ↑", "攒批更充分；延迟更高"),
        ("pipeline", "合并 RTT；不等于合并 fsync"),
        ("fsync 策略", "always / everysec / no：延迟 ↓，丢数据窗口 ↑"),
    ], color=AMBER, title_size=15, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "WAL / binlog group commit、Raft 批量、Kafka batch 同一思路",
        "group commit 不降低持久性，只合并落盘次数",
        "延迟预算内把批量做大；整批重试要防重复放大",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 背压", "队列有界，压力才能传回去",
                  ["无界队列 → 内存涨、延迟失控；有界队列满 → 阻塞或拒绝",
                   "积压恢复时间 ≈ 积压 ÷（消费速率 − 生产速率）"])
    y = box_row(b, y, [("生产者", BLUE), ("有界队列", AMBER), ("消费者", TEAL)], w=150, gap=18, h=52)
    b.append(txt(M, y + 20, "队列满 → 拒绝 / 阻塞 → 上游降速（背压）", 13.5, RED, "700"))
    y += 34
    y = rows_card(b, y, [
        ("水位指标", "队列长度、等待时间、消费 lag、下游 RT、错误率"),
        ("恢复能力", "消费速率 > 生产速率才追得平；否则只能限流 / 降级 / 丢弃"),
        ("并行度上限", "Kafka 分区数 = 消费并行度；消费者多于分区会闲置"),
        ("缓冲不是能力", "队列只把峰值推迟；要算峰值时长 × 生产速率"),
    ], color=BLUE, title_size=15, desc_size=14, row_h=44)
    y = card(b, y, [
        "背压传递：入口限流 → 生产端降速 → 消费 pause → 线程池拒绝",
        "实现：有界队列、拒绝策略、prefetch / 拉取上限、request(n)",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "限流在入口拒绝；背压在链路内减速",
        "有界队列 + 拒绝策略 + 监控水位",
        "自动扩缩容看持续趋势，不看瞬时 QPS",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 限流算法", "固定窗口、滑动窗口、漏桶、令牌桶",
                  ["阈值按下游真实容量设，并预留余量",
                   "按接口 / 租户 / 用户 / 热点 key 分别限"])
    y = rows_card(b, y, [
        ("固定窗口", "简单；窗口临界可能放过约 2× 流量"),
        ("滑动窗口", "按时间片 / 日志统计，更平滑；内存成本略高"),
        ("漏桶", "恒定速率出队，平滑；突发要排队"),
        ("令牌桶", "速率 + 桶容量（允许突发），生产常用"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y = card(b, y, [
        "并发限流：信号量 / 线程池上限控制同时处理数",
        "全局限流 vs 单机限流；阈值 = 下游容量 − 余量",
        "被限流之后：快速失败 / 排队 / 降级，并记录指标",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "限流要可观测：拦截量、阈值、当前 QPS / 并发",
        "阈值随容量与依赖变化定期校准",
        "拒绝有礼貌：返回限流码与重试提示",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 熔断与隔离", "慢依赖要能被关掉",
                  ["熔断器：Closed → Open → Half-Open",
                   "隔离：线程池 / 连接池 / 舱壁；降级：兜底、旧值、异步"])
    states = [("Closed", "正常放行", TEAL), ("Open", "熔断拒绝", RED), ("Half-Open", "少量试探", AMBER)]
    w, gap = 150, 31
    x0 = (W - (3 * w + 2 * gap)) / 2
    for i, (name, sub, color) in enumerate(states):
        x = x0 + i * (w + gap)
        b.append(rect(x, y, w, 58, CARD, color, r=10, sw=1.5))
        b.append(txt(x + w / 2, y + 24, name, 15, color, "700", anchor="middle"))
        b.append(txt(x + w / 2, y + 44, sub, 12.5, SUB, anchor="middle"))
        if i < 2:
            b.append(arrow(x + w, y + 29, x + w + gap, y + 29, color=GREY, sw=1.8, head=8))
    y += 58
    b.append(txt(M, y + 18, "Closed → Open：失败率 / 慢调用比例 / 最小请求数达到阈值", 13.5, SUB))
    b.append(txt(M, y + 40, "Open → Half-Open：等待窗口到期；试探成功回 Closed，失败回 Open", 13.5, SUB))
    y += 54
    y = rows_card(b, y, [
        ("隔离", "每个下游独立线程池 / 连接池 / 信号量（舱壁模式），慢依赖不拖垮全部"),
        ("降级", "默认值 / 旧值 / 只读 / 关闭非核心 / 异步延迟做；开关可观测、可恢复"),
        ("超时与重试", "超时逐层递减，给重试留总预算；指数退避 + 抖动 + 上限"),
    ], color=AMBER, title_size=15, desc_size=14, row_h=46)
    y = footer_box(b, y, [
        "熔断阈值：错误率 / 慢调用 / 最小请求数",
        "降级开关与预案提前演练，大促前验证",
        "重试是放大的源头：有预算、有上限、有隔离",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 重试、幂等与死信", "至少一次投递，消费端必须幂等",
                  ["失败：退避重试 → 上限后进死信 → 告警 / 补偿",
                   "业务与消息一致：本地消息表 / Outbox / 事务消息"])
    y = step(b, y, "① 业务落库 + 写消息", "本地消息表 / Outbox / 事务消息，保证不漏发", BLUE)
    y = step(b, y, "② MQ 投递（至少一次）", "可能重复、可能乱序；broker 持久化 + 副本", TEAL)
    y = step(b, y, "③ 消费：幂等键去重", "唯一键 / 去重表 / 状态机 / 版本号", TEAL)
    y = step(b, y, "④ 处理成功 → 确认位点", "先处理再确认，避免丢消息", BLUE)
    y = step(b, y, "⑤ 失败 → 退避重试 → 死信", "指数退避 + 抖动 + 上限；隔离重试流量", AMBER)
    y = step(b, y, "⑥ 死信：告警 / 补偿 / 重放", "先修下游再重放，记录批次与结果", PURPLE, arrow_next=False)
    y = card(b, y, [
        "幂等键 = 业务唯一 ID（订单号 / 流水号 / 消息 ID + 类型）",
        "丢消息风险：生产确认、broker 持久化 / 副本、先确认后处理",
        "最终一致靠对账闭环：T+0 / T+1 比对 + 差异修复",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "重试预算 + 隔离，防止重试风暴",
        "补偿接口也要幂等与限流",
        "顺序：单分区 / 单 key 有序，并发用版本号兜底",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 异步方案怎么选", "先问能不能后做，再问顺序与吞吐",
                  ["强一致 / 立刻可见 → 同步；可最终一致 → 异步",
                   "高吞吐 / 回放 → 分区日志；复杂路由 → 消息中间件"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2
    y = flow_box(b, main_x, y, main_w, 46, "先看：同步 / 顺序 / 吞吐", color=BLUE, size=13.5)

    decisions = [
        (["必须同步返回、", "强一致？"], ["同步调用", "+ 本地事务"], RED),
        (["需要严格顺序？"], ["单分区 / 单 key 有序", "或按 key 排队"], AMBER),
        (["高吞吐 / 回放 /", "多订阅？"], ["Kafka / Pulsar", "+ 批量 + 分区"], TEAL),
    ]
    for i, (dl, outcome, color) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 22, color=GREY))
        y += 22
        dc = y + 38
        diamond(b, scx, dc, main_w, 76, dl, size=14)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, "是", 13.5, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 30, side_w, 60, outcome, color=color, size=13.5)
        y = dc + 38
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, main_x, y, main_w, 56, ["RabbitMQ / SQS / 线程池", "+ 重试 / 死信 / 幂等"], color=GREY, size=13.5)

    y = footer_box(b, y + 12, [
        "异步必配：幂等、重试上限、死信、对账、积压监控",
        "队列不创造处理能力：先算消费速率与分区数",
        "别用异步掩盖容量不足：核心路径仍要限流与降级",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-sync-vs-async", fig1),
        ("fig2-queue-models", fig2),
        ("fig3-batch-groupcommit", fig3),
        ("fig4-backpressure", fig4),
        ("fig5-rate-limit", fig5),
        ("fig6-circuit-breaker", fig6),
        ("fig7-retry-idempotent", fig7),
        ("fig8-async-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds6-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
