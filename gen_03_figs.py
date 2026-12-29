#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《副本与共识》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 3 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "03-副本与共识-figs"


# ── 图形组件 ──────────────────────────────────────────────────

def text_width(s, size):
    return sum((size if ord(c) > 0x2000 else size * 0.55) for c in s)


def flow_box(parts, x, y, w, h, lines, color=TEAL, size=16, align="middle", fill=CARD, weight="600"):
    parts.append(rect(x, y, w, h, fill, color, r=12, sw=1.5))
    if isinstance(lines, str):
        lines = [lines]
    lh = size + 5
    top = y + h / 2 - (len(lines) * lh) / 2 + size * 0.85
    for i, line in enumerate(lines):
        if align == "middle":
            parts.append(txt(x + w / 2, top + i * lh, line, size, INK, weight, anchor="middle"))
        else:
            parts.append(txt(x + 16, top + i * lh, line, size, INK, weight))
    return y + h


def seq_arrow(parts, x1, x2, y, label, color, dashed=False, size=14, label_x=None):
    parts.append(arrow(x1, y, x2, y, color=color, sw=2, dash=("5,4" if dashed else None), head=9))
    if label:
        tx = label_x if label_x is not None else (x1 + x2) / 2
        w = text_width(label, size) + 12
        parts.append(rect(tx - w / 2, y - 23, w, 19, BG, BG, r=4, sw=0))
        parts.append(txt(tx, y - 9, label, size, color, "600", anchor="middle"))


def seq_note(parts, y, text, size=14.5, h=34):
    parts.append(rect(M, y, W - 2 * M, h, PAPER, "#cfd6d4", r=8, sw=1.2))
    parts.append(txt(M + 14, y + h / 2 + 5, text, size, INK, "600"))
    return y + h


def node_row(parts, y, nodes, w=150, gap=16, h=56):
    """一行等宽节点框：nodes = [(名称, 副标题, 颜色)]。返回底部 y。"""
    n = len(nodes)
    x0 = (W - (n * w + (n - 1) * gap)) / 2
    for i, (name, sub, color) in enumerate(nodes):
        x = x0 + i * (w + gap)
        parts.append(rect(x, y, w, h, CARD, color, r=10, sw=1.5))
        parts.append(txt(x + w / 2, y + 23, name, 15.5, color, "700", anchor="middle"))
        if sub:
            parts.append(txt(x + w / 2, y + 43, sub, 13, SUB, anchor="middle"))
    return y + h


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 副本的收益与代价", "多几份数据，换来什么、付出什么",
                  ["收益：容错 / 读扩展 / 就近访问",
                   "代价：写放大 / 延迟 / 选主 / 一致性"])
    y = section(b, y, "① 收益")
    y = rows_card(b, y, [
        ("容错", "节点 / 机架 / AZ 故障，仍有副本可用"),
        ("读扩展", "读请求分散到多个副本；只读副本 / learner"),
        ("就近访问", "多地域副本让读靠近用户"),
    ], color=TEAL, title_size=16, desc_size=14, row_h=42)
    y += 8
    y = section(b, y, "② 代价与新问题")
    y = rows_card(b, y, [
        ("写放大", "同一份写要发给多份；副本越多写得越多"),
        ("等待与延迟", "等几份确认？多数派受最慢副本影响"),
        ("选主与切换", "主挂了要选新主；窗口期不可用"),
        ("脑裂", "网络分区后两边都自称主"),
        ("一致性", "读副本可能读到旧数据"),
        ("成本", "3 倍存储、跨 AZ 带宽、恢复 IO"),
    ], color=RED, title_size=16, desc_size=14, row_h=42)
    y = footer_box(b, y, [
        "三个独立决策：放几份 / 放哪里 / 什么时候算写完",
        "两个边界：RPO（最多丢多少）+ RTO（多久恢复）",
        "副本不是分片：副本不扩单主写吞吐",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 三种复制模型", "谁能接收写，决定了冲突与选主",
                  ["单主：一个写入口；多主：多个写入口要解决冲突",
                   "无主：任意副本读写，quorum 保证交集"])
    models = [
        ("① 单主（主从）", "主接收写；从只复制。主挂了要选主", [
            ("主", "读 / 写", TEAL), ("从", "复制", GREY), ("从", "复制", GREY)]),
        ("② 多主（多活）", "多节点都能写；冲突靠 LWW / CRDT / 业务解决", [
            ("主 A", "读 / 写", PURPLE), ("主 B", "读 / 写", PURPLE), ("主 C", "读 / 写", PURPLE)]),
        ("③ 无主（Dynamo 风格）", "任意副本读写；W + R > N 保证有交集", [
            ("副本 A", "读 / 写", BLUE), ("副本 B", "读 / 写", BLUE), ("副本 C", "读 / 写", BLUE)]),
    ]
    for title, desc, nodes in models:
        b.append(txt(M, y + 16, title, 15.5, nodes[0][2], "700"))
        y = node_row(b, y + 26, nodes)
        b.append(txt(M, y + 16, desc, 13.5, SUB))
        y += 30
    y += 4
    y = footer_box(b, y, [
        "单主：MySQL 主从 / TiKV Raft / Kafka partition",
        "多主：多活数据库、MySQL MGR multi-primary",
        "无主：Cassandra / Dynamo / Riak（可调一致性）",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · 复制方式", "一次写，要等几份确认？",
                  ["等 1 份（异步）→ 多数派 → 等全部（同步）",
                   "等得越多越安全，延迟与不可用风险越高"])
    y = section(b, y, "① 以 N=3 为例：等几份")
    y = rows_card(b, y, [
        ("异步：主本地确认", "等 1 份；RPO>0，切主可能丢尾部"),
        ("半同步：主 + 至少 1 从", "等 2 份；仍可能丢：确认的从也会挂"),
        ("多数派：超过半数", "等 2 份；容忍 1 份故障"),
        ("全同步：等所有副本", "等 3 份；任一慢 / 挂都会阻塞写"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=44)
    y = card(b, y, [
        "写延迟 ≈ 本地写 + 等待第 k 慢副本的确认（含 RTT）",
        "多数派 / 共识：已提交不丢；异步：延迟低但 RPO>0",
        "跨 AZ：多数派 RTT 直接计入写延迟 → 同城同步 + 异地异步",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "3 副本多数派 = 2；5 副本多数派 = 3",
        "副本数 ≠ 等待数：半同步 / 多数派都只要 2 份（N=3）",
        "Kafka acks=all 等 ISR 全部（不是多数派）",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · Raft 选主与日志复制", "3 个节点：先选主，再复制日志",
                  ["A 超时 → Candidate → 多数票 → Leader",
                   "写日志 → 多数派持久化 → commit → apply"])
    xs = [90, 280, 470]
    names = ["节点 A", "节点 B", "节点 C"]
    tags = ["候选 / Leader", "Follower", "Follower"]
    colors = [TEAL, GREY, GREY]
    top = y
    head_h = 46
    for cx, name, tag, color in zip(xs, names, tags, colors):
        w = 108
        b.append(rect(cx - w / 2, top, w, head_h, CARD, color, r=10, sw=1.4))
        b.append(txt(cx, top + 20, name, 15, color, "700", anchor="middle"))
        b.append(txt(cx, top + 38, tag, 12, SUB, anchor="middle"))
    body_top = top + head_h
    body_bottom = top + 512
    for cx in xs:
        b.append(f'<line x1="{cx}" y1="{body_top}" x2="{cx}" y2="{body_bottom}" '
                 f'stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4,4"/>')

    ry = body_top + 26
    ry = seq_note(b, ry, "A 选举超时 → term+1，向 B、C 发 RequestVote") + 16
    seq_arrow(b, xs[0], xs[1], ry, "RequestVote", BLUE)
    seq_arrow(b, xs[0], xs[2], ry, "RequestVote", BLUE, label_x=375)
    ry += 40
    seq_arrow(b, xs[1], xs[0], ry, "同意", TEAL)
    seq_arrow(b, xs[2], xs[0], ry, "同意", TEAL)
    ry += 28
    ry = seq_note(b, ry, "获得多数票（2/3）→ A 成为 Leader") + 18
    ry = seq_note(b, ry, "客户端写请求 → Leader A 追加本地日志") + 16
    seq_arrow(b, xs[0], xs[1], ry, "AppendEntries", BLUE)
    seq_arrow(b, xs[0], xs[2], ry, "AppendEntries", BLUE, label_x=375)
    ry += 40
    seq_arrow(b, xs[1], xs[0], ry, "ack", TEAL)
    seq_arrow(b, xs[2], xs[0], ry, "ack", TEAL)
    ry += 30
    ry = seq_note(b, ry, "多数派（A+B 或 A+C）已持久化 → commit；apply") + 16
    seq_arrow(b, xs[0], xs[1], ry, "commitIndex", AMBER, dashed=True)
    seq_arrow(b, xs[0], xs[2], ry, "commitIndex", AMBER, dashed=True, label_x=375)
    ry += 30
    ry = seq_note(b, ry, "下次心跳带 commitIndex，follower 也 apply → 返回成功") + 10

    y = max(ry, body_bottom) + 12
    y = footer_box(b, y, [
        "选举限制：候选者日志必须足够新，避免丢已提交条目",
        "提交规则：只对当前 term 条目计数；旧 term 靠间接提交",
        "3 副本容忍 1 节点故障；脑裂由多数派 + term 阻止",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 网络分区与脑裂", "3 副本被切成 2 + 1",
                  ["多数派一侧：可选主、可提交",
                   "少数派一侧：选不出主、写不了；旧 leader 也不能提交"])
    # 多数派分区
    gx, gw = M, W - 2 * M
    gh = 132
    b.append(rect(gx, y, gw, gh, PAPER, TEAL, r=14, sw=1.6))
    b.append(txt(gx + 16, y + 26, "多数派分区：2 / 3 节点", 15.5, TEAL, "700"))
    y2 = y + 40
    node_row(b, y2, [("Leader", "可写", TEAL), ("Follower", "复制 / 可被选为 Leader", TEAL)],
             w=220, gap=16, h=56)
    b.append(txt(gx + 16, y + gh - 14, "可以继续选主与提交（多数派 = 2）", 13.5, SUB))
    y += gh + 16
    b.append(txt(W / 2, y + 16, "—— 网络分区 ——", 14, RED, "700", anchor="middle"))
    y += 30
    # 少数派分区
    b.append(rect(gx, y, gw, gh, PAPER, RED, r=14, sw=1.6))
    b.append(txt(gx + 16, y + 26, "少数派分区：1 / 3 节点", 15.5, RED, "700"))
    b.append(rect((W - 220) / 2, y + 40, 220, 56, CARD, RED, r=10, sw=1.5))
    b.append(txt(W / 2, y + 63, "旧 leader / Follower", 15, RED, "700", anchor="middle"))
    b.append(txt(W / 2, y + 83, "无法凑多数派", 13, SUB, anchor="middle"))
    b.append(txt(gx + 16, y + gh - 14, "不能选举、不能提交；旧 leader 的迟到写要被拒绝", 13.5, SUB))
    y += gh + 14
    y = rows_card(b, y, [
        ("多数派", "少数派不能选主 / 提交；旧 leader 无法推进 commit"),
        ("term / epoch", "新任期拒绝旧 leader 的请求"),
        ("Fencing token", "存储 / 锁服务拒绝旧 token 的迟到写"),
    ], color=AMBER, title_size=15.5, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "脑裂关键不是“两个主”，而是谁还能提交",
        "租约依赖时钟假设；GC 停顿 / 时钟漂移要评估",
        "跨 AZ：任一 AZ 故障后，剩余副本仍要能凑多数派",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 一致性读的几种做法", "强一致读要确认权威 + 等 apply",
                  ["leader 读 / lease read / follower read / 快照读",
                   "越强越慢；读副本可能读到落后版本"])
    y = rows_card(b, y, [
        ("Leader 读（ReadIndex）", "确认 leader 仍是 leader → 等 apply 到读位点"),
        ("Lease Read", "租约期内本地读；依赖时钟漂移，GC 停顿有风险"),
        ("Follower Read", "从副本读：取 read index → 等本地 apply 追平"),
        ("快照读（MVCC）", "按时间戳 / 版本读；报表、长查询；事务语义另算"),
        ("最终一致读", "直接读副本，可能旧；会话粘滞 / 版本号保证关键路径"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y = card(b, y, [
        "强一致读 = 确认 leader 权威 + 本地状态已 apply 到读位点",
        "线性一致 ≠ 可串行化：读法与事务语义要分开讨论",
        "跨地域读：follower read 分担压力，但要等同步或接受延迟",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "读己之写：会话粘滞 / 读主 / 等位点",
        "RPO=0 靠同步或多数派写；RTO 靠检测 + 选主 + 恢复",
        "一致性级别按接口分别定义，不要全局一刀切",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 副本放置与纠删码", "3 副本跨 AZ vs EC k+m",
                  ["副本：空间 3×，读直连，恢复简单",
                   "EC：空间省，恢复要读 k 份 + 计算"])
    y = section(b, y, "① 3 副本跨 3 个可用区")
    y = node_row(b, y, [("AZ1", "副本 1", TEAL), ("AZ2", "副本 2", BLUE), ("AZ3", "副本 3", AMBER)],
                 w=150, gap=16, h=58)
    y += 12
    y = card(b, y, [
        "容忍 1 个 AZ 故障；写等多数派 2 份；空间 3×",
    ], color=TEAL, size=15, line_h=26)
    y += 10
    y = section(b, y, "② 纠删码 EC k+m（如 6+3）")
    n = 6
    gap = 8
    w = (W - 2 * M - gap * (n - 1)) / n
    for i in range(n):
        x = M + i * (w + gap)
        b.append(rect(x, y, w, 44, CARD, TEAL, r=8, sw=1.4))
        b.append(txt(x + w / 2, y + 27, f"D{i+1}", 13.5, TEAL, "700", anchor="middle"))
    y += 44 + 8
    n2 = 3
    x0b = M + (W - 2 * M - (n2 * w + (n2 - 1) * gap)) / 2
    for i in range(n2):
        x = x0b + i * (w + gap)
        b.append(rect(x, y, w, 44, CARD, AMBER, r=8, sw=1.4))
        b.append(txt(x + w / 2, y + 27, f"P{i+1}", 13.5, AMBER, "700", anchor="middle"))
    y += 44 + 10
    y = card(b, y, [
        "6 份数据 + 3 份校验：空间约 1.5×，容忍 3 块丢失",
        "恢复要读 6 份并计算 → 读放大 + 网络 / CPU 开销",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "热数据用副本、冷数据用 EC（混合很常见）",
        "放置：故障域（机器 / 机架 / AZ / Region）+ 放置规则",
        "EC 不适合热写 / 小对象：读放大、重建延迟、CPU 开销",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · Kafka ISR 与 acks", "acks=all 等的是 ISR 全部，不是多数派",
                  ["ISR = 与 leader 保持同步的副本集合",
                   "min.insync.replicas 决定 ISR 太小时是否拒写"])
    y = section(b, y, "① ISR：谁算“同步中”")
    y = node_row(b, y, [
        ("Leader", "在 ISR", TEAL), ("Follower A", "在 ISR", TEAL), ("Follower B", "落后 → 移出 ISR", RED)
    ], w=150, gap=16, h=58)
    y += 12
    y = card(b, y, [
        "ISR 随 follower 落后而变化；leader 换了要防止落后副本当选",
        "unclean.leader.election 允许落后副本当 leader → 丢数据",
    ], color=AMBER, size=14, line_h=25)
    y += 8
    y = section(b, y, "② acks=all 的一次写")
    y = step(b, y, "① producer 发送 → leader 追加日志", "leader 的本地副本先写", BLUE)
    y = step(b, y, "② leader 等 ISR 全部 ack", "等的是 ISR 全部，不是“多数派”", TEAL)
    y = step(b, y, "③ 满足 min.insync.replicas → 成功", "ISR 数量不够 → 拒绝写入（NotEnoughReplicas）", AMBER,
             arrow_next=False)
    y = card(b, y, [
        "acks=all 且 min.insync.replicas=1 → ISR 只剩 leader 也能写",
        "3 副本常见：replication.factor=3、min.insync=2、acks=all",
    ], color=RED, size=14, line_h=25)
    y = footer_box(b, y, [
        "KRaft：控制面用 Raft；数据面仍是 ISR 复制",
        "监控 ISR 收缩、UnderReplicatedPartitions",
        "不要只看 acks 参数，要看它和 min.insync 的组合",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-replica-overview", fig1),
        ("fig2-models", fig2),
        ("fig3-sync-modes", fig3),
        ("fig4-raft-sequence", fig4),
        ("fig5-partition", fig5),
        ("fig6-consistency-read", fig6),
        ("fig7-placement-ec", fig7),
        ("fig8-kafka-isr", fig8),
    ):
        svg_path = Path(f"/tmp/ds3-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
