#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《冷热分层与成本》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 8 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "08-冷热分层与成本-figs"


# ── 图形组件 ──────────────────────────────────────────────────

def flow_box(parts, x, y, w, h, lines, color=TEAL, size=14.5, align="middle", fill=CARD, weight="600"):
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


def diamond(parts, cx, cy, w, h, lines, color=BLUE, size=14, fill=CARD):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{color}" stroke-width="1.6"/>')
    if isinstance(lines, str):
        lines = [lines]
    lh = size + 4
    top = cy - (len(lines) * lh) / 2 + size * 0.85
    for i, line in enumerate(lines):
        parts.append(txt(cx, top + i * lh, line, size, INK, "600", anchor="middle"))


def box_row(parts, y, items, w, gap, h=50, size=14.0):
    n = len(items)
    x0 = (W - (n * w + (n - 1) * gap)) / 2
    for i, (label, color) in enumerate(items):
        x = x0 + i * (w + gap)
        parts.append(rect(x, y, w, h, CARD, color, r=9, sw=1.5))
        parts.append(txt(x + w / 2, y + h / 2 + size * 0.36, label, size, color, "700", anchor="middle"))
        if i < n - 1:
            parts.append(arrow(x + w, y + h / 2, x + w + gap, y + h / 2, color=GREY, sw=1.6, head=7))
    return y + h


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 存储成本的六个因子", "账单不只按容量算",
                  ["容量 × 单价、冗余、缩减、请求 / 流量 / 取回",
                   "再加计算与备份 / 容灾；看 TCO 与单位成本"])
    y = card(b, y, [
        "每逻辑 TB 月成本 ≈ 物理容量 × 单价 × 冗余系数",
        "÷ 数据缩减比 + 请求 / 流量 / 取回 + 计算 + 容灾",
    ], color=BLUE, size=14, line_h=26)
    y += 8
    y = rows_card(b, y, [
        ("容量与介质", "SSD / HDD / 对象标准 / 低频 / 归档：每 GB 月单价不同"),
        ("冗余系数", "3 副本 = 3×；EC 6+3 ≈ 1.5×"),
        ("数据缩减", "压缩 / 列存 / 去重；文本类收益高"),
        ("请求与流量", "API 请求、跨区 / 公网流量、归档取回"),
        ("计算成本", "压缩、校验、compaction、重建的 CPU / IO"),
        ("备份与容灾", "副本之外还有备份 / 多活 / 跨区复制"),
    ], color=TEAL, title_size=15, desc_size=14, row_h=42)
    y = footer_box(b, y, [
        "先算单位成本：每 TB·月 / 每百万请求 / 每 GB 流量",
        "压缩与 EC 省了容量，可能增加 CPU 与恢复时间",
        "总拥有成本（TCO）比单一单价更有意义",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 冷热分层", "温度决定介质与冗余",
                  ["热：本地 NVMe / SSD + 多副本；温：HDD / 低频对象",
                   "冷：归档对象 + EC；迁移靠生命周期 / 访问统计"])
    layers = [
        ("热数据：内存 / NVMe / SSD", "高 QPS、低延迟；多副本；持续访问", TEAL),
        ("温数据：HDD / 对象标准或低频", "偶发访问；列存 + 压缩；EC 可选", BLUE),
        ("冷数据：对象归档 / 磁带类", "极少访问；取回需时间与费用；EC", GREY),
    ]
    for i, (title, desc, color) in enumerate(layers):
        y = flow_box(b, M, y, W - 2 * M, 58, [title, desc], color=color, size=14.5)
        if i < len(layers) - 1:
            b.append(arrow(W / 2, y, W / 2, y + 22, color=GREY))
            b.append(txt(W / 2 + 8, y + 16, "访问变少 / 年龄增长 ↓", 12.5, SUB, "600"))
            y += 22
    y += 12
    y = card(b, y, [
        "回温：取回 / 解冻 → 缓存预热；冷读要定义 SLA 与费用预算",
        "触发：last access、访问次数、年龄、标签 / 前缀、显式 TTL",
        "防抖动：阈值 + 滞回 + 最小驻留时间；避免冷热来回迁",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "不同层的延迟 / 成本差几个数量级：不要用冷层当热层",
        "迁移规则要可审计：谁的数据、多久、迁到哪",
        "访问模式会变：定期复核分层规则",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · TTL 与数据生命周期", "过期 ≠ 删除 ≠ 空间释放",
                  ["TTL 过滤 → 删除 / tombstone → compaction 回收空间",
                   "备份、快照、索引、缓存各有保留期"])
    y = step(b, y, "① 写入", "带 TTL / 时间字段 / 按时间分区", BLUE)
    y = step(b, y, "② 到期", "读路径过滤；后台扫描 / merge 判定过期", BLUE)
    y = step(b, y, "③ 删除", "tombstone / delete / drop partition；同步副本与索引", TEAL)
    y = step(b, y, "④ 回收", "compaction / vacuum / 段合并；空间真正释放", TEAL)
    y = step(b, y, "⑤ 降采样", "明细 → 小时 / 天汇总 → 长期归档", AMBER, arrow_next=False)
    y = card(b, y, [
        "TTL 只作用主表时，备份 / 快照 / 数仓副本仍保留旧数据",
        "大表逐行删除会写日志 / 放大 IO：按分区 drop 更便宜",
        "合规 / 审计 / 对账可能要求更长保留：WORM / legal hold",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "规则变更要灰度与回滚：先归档 / 软删，再硬删",
        "删除风暴要限速：binlog / undo / compaction 跟得上吗？",
        "先确认：谁还要这些数据、留多久、怎么查",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 压缩：用 CPU 换空间与带宽", "算法、级别与可压缩性",
                  ["LZ4 快 · Zstd 均衡 · Gzip 高压缩低速度",
                   "块越大压缩越好，随机读定位越粗"])
    y = rows_card(b, y, [
        ("LZ4 / Snappy", "速度极快 / 快，压缩率中等；热路径、低延迟"),
        ("Zstd", "级别 1–22 可调；低级别快、高级别压缩高；支持字典"),
        ("Gzip / Deflate", "压缩率高但 CPU 高；离线 / 冷数据 / 备份"),
        ("不压缩", "图片 / 视频 / 加密 / 随机数据：收益≈0，可能反向"),
    ], color=BLUE, title_size=15, desc_size=14, row_h=46)
    y = card(b, y, [
        "先压缩再加密；不同密钥会破坏跨对象去重",
        "列存按列压缩（字典 / RLE / Delta）通常优于行存",
        "重压缩要全量重写：新数据用新策略，老数据逐步迁移",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "衡量：压缩率 + CPU cycles/byte + P99 + 吞吐",
        "压缩率用真实数据测，别拿理论最高做容量规划",
        "热路径低级别 / 硬件加速；冷数据高压缩",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 纠删码、去重与副本", "空间、恢复与延迟的取舍",
                  ["3 副本 = 3× 空间；EC 6+3 ≈ 1.5×，容忍 3 块丢失",
                   "EC 恢复读 k 块 + 计算；小对象 / 热写不友好"])
    y = section(b, y, "① 3 副本：每份数据存 3 份")
    y = box_row(b, y, [("副本 1", TEAL), ("副本 2", TEAL), ("副本 3", TEAL)], w=150, gap=16, h=44, size=14)
    b.append(txt(M, y + 18, "空间 3×；读直接；恢复简单", 13.5, SUB))
    y += 32
    y = section(b, y, "② EC 6+3：6 数据 + 3 校验")
    n = 6
    gap = 8
    w = (W - 2 * M - gap * (n - 1)) / n
    for i in range(n):
        x = M + i * (w + gap)
        b.append(rect(x, y, w, 42, CARD, TEAL, r=8, sw=1.4))
        b.append(txt(x + w / 2, y + 26, f"D{i + 1}", 13, TEAL, "700", anchor="middle"))
    y += 42 + 8
    x0 = M + (W - 2 * M - (3 * w + 2 * gap)) / 2
    for i in range(3):
        x = x0 + i * (w + gap)
        b.append(rect(x, y, w, 42, CARD, AMBER, r=8, sw=1.4))
        b.append(txt(x + w / 2, y + 26, f"P{i + 1}", 13, AMBER, "700", anchor="middle"))
    y += 42 + 8
    b.append(txt(M, y + 16, "空间约 1.5×；容忍 3 块丢失；恢复读 6 块 + 计算", 13.5, SUB))
    y += 30
    y = rows_card(b, y, [
        ("EC 的代价", "恢复读放大 / 网络 / CPU；小写读-改-写；延迟高"),
        ("适合", "冷数据、大对象、归档 / 备份；不适合热写 / 小对象"),
        ("去重", "块级 / 文件级；省备份与相似数据；加密会破坏"),
    ], color=AMBER, title_size=15, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "RAID 是单机磁盘冗余；EC 跨节点 / 对象；副本是完整副本",
        "组合：热 3 副本 + 压缩；温 EC；冷归档 + EC",
        "冗余参数也是取舍：空间 vs 恢复时间 / RTO",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 四类场景的分层实践", "数据湖、时序、日志、搜索",
                  ["列存 + 压缩 + 分区；TTL + rollup；短期保留 + 归档；ILM 热温冷冻结"])
    y = rows_card(b, y, [
        ("数据湖 / 数仓", "Parquet/ORC + Zstd/Snappy + 分区；旧分区迁低频 / 归档"),
        ("时序数据", "时间分区 + TTL drop + 降采样 rollup + 长期归档"),
        ("日志 / 事件流", "Kafka 短期保留；长期压缩成文件放对象存储"),
        ("搜索索引", "ILM：hot → warm → cold → frozen；只读合并 / 减副本"),
    ], color=BLUE, title_size=15, desc_size=14, row_h=46)
    y = card(b, y, [
        "小文件问题：先合并再归档，否则元数据 / 请求成本吃掉收益",
        "冷查询引擎按扫描量计费：分区 / 列裁剪 + 压缩 = 按量成本",
        "快照 / 孤儿文件 / 过期分区同样在账单里",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "先定查询模式与保留期，再选分层与压缩",
        "回温 / 取回做成常规能力，不是临时救火",
        "分层规则可审计、可灰度、可回滚",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 成本治理闭环", "先看见，再动手",
                  ["可见性：按租户 / 表 / 桶 / 索引 / 作业拆账单",
                   "浪费清单 → 优化动作 → 验证 → 固化规则"])
    y = step(b, y, "① 可见性", "容量、请求、流量、取回成本，按标签 / 租户分摊", BLUE)
    y = step(b, y, "② 找浪费", "孤儿快照、过期索引、跨区复制、闲置 SSD、超期归档", BLUE)
    y = step(b, y, "③ 优化顺序", "删（TTL / 清理）> 压缩 / 列存 > 分层 / 归档 > 降副本 / EC > 采购", TEAL)
    y = step(b, y, "④ 验证", "单位成本（每 TB·月 / 每万请求）+ SLO 双看", AMBER)
    y = step(b, y, "⑤ 机制", "预算 / 配额 / 告警 / owner / 评审；异常突增排查", PURPLE, arrow_next=False)
    y = card(b, y, [
        "成本突增排查：新表 / 新分区、未清理快照、跨区复制、重试任务、缓存回源",
        "别省错：存储省了，取回 / 请求 / CPU / 延迟 / 恢复风险涨了",
        "预算与配额落到 owner；生命周期规则要评审",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "成本是产品指标，不是月底才看的财务数字",
        "审计 / 合规数据单独定义保留期",
        "大促 / 上线前估算增量成本",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 存储分层与冗余怎么选", "先看温度与访问模式",
                  ["热 OLTP → SSD + 多副本；冷归档 → 对象 + EC",
                   "热路径低压缩；冷数据高压缩 + 生命周期"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2
    y = flow_box(b, main_x, y, main_w, 46, "先看：数据温度与访问模式", color=BLUE, size=14)

    decisions = [
        (["需要毫秒级随机", "读写 / 事务？"], ["热层：SSD / NVMe", "+ 3 副本（多数派）"], TEAL),
        (["需要频繁扫描 /", "聚合分析？"], ["分析层：列存 + 压缩", "+ 分区；HDD / 对象"], AMBER),
        (["极少访问 /", "合规归档？"], ["冷层：对象归档", "+ EC + 生命周期"], GREY),
    ]
    for i, (dl, outcome, color) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 22, color=GREY))
        y += 22
        dc = y + 38
        diamond(b, scx, dc, main_w, 76, dl, size=14)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, "是", 13.5, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 30, side_w, 60, outcome, color=color, size=13)
        y = dc + 38
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(txt(scx + 8, y + 15, "否", 13.5, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, main_x, y, main_w, 58, ["先看访问统计与保留期", "别盲迁；按 TCO 再评估"], color=GREY, size=13.5)

    y = footer_box(b, y + 12, [
        "选型先量化：容量、访问频率、延迟、恢复 SLO、取回费",
        "EC 不用于热写小对象；压缩不用于已压缩 / 加密数据",
        "TTL / 保留策略先过合规与对账，再谈节省",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-cost-model", fig1),
        ("fig2-tiering", fig2),
        ("fig3-ttl-lifecycle", fig3),
        ("fig4-compression", fig4),
        ("fig5-ec-dedup", fig5),
        ("fig6-tiering-practice", fig6),
        ("fig7-cost-governance", fig7),
        ("fig8-storage-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds8-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
