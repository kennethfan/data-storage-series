#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《海量数据与高并发》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」开篇的机制总览，配图均为示意，不含源码截图。
"""
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "01-海量数据与高并发-figs"


# ── 通用组件：流程框 / 菱形 / 时序箭头 ─────────────────────────

def text_width(s, size):
    """粗略估算文本宽度（中文按 1em，ASCII 按 0.55em）。"""
    return sum((size if ord(c) > 0x2000 else size * 0.55) for c in s)


def flow_box(parts, x, y, w, h, lines, color=TEAL, size=16, align="middle", fill=CARD, weight="600"):
    """圆角流程框：居中或左对齐的多行文本。"""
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


def diamond(parts, cx, cy, w, h, lines, color=BLUE, size=15, fill=CARD):
    """决策菱形，lines 支持 1～2 行。"""
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{color}" stroke-width="1.6"/>')
    if isinstance(lines, str):
        lines = [lines]
    lh = size + 4
    top = cy - (len(lines) * lh) / 2 + size * 0.85
    for i, line in enumerate(lines):
        parts.append(txt(cx, top + i * lh, line, size, INK, "600", anchor="middle"))


def seq_arrow(parts, x1, x2, y, label, color, dashed=False, size=14.5, label_x=None):
    """时序图消息箭头，标签带背景遮罩避免压住生命线。"""
    parts.append(arrow(x1, y, x2, y, color=color, sw=2, dash=("5,4" if dashed else None), head=9))
    if label:
        tx = label_x if label_x is not None else (x1 + x2) / 2
        w = text_width(label, size) + 14
        parts.append(rect(tx - w / 2, y - 24, w, 20, BG, BG, r=4, sw=0))
        parts.append(txt(tx, y - 9, label, size, color, "600", anchor="middle"))


def seq_note(parts, y, text, size=15, h=34):
    """时序图说明条（横跨生命线的浅色卡片）。"""
    parts.append(rect(M, y, W - 2 * M, h, PAPER, "#cfd6d4", r=8, sw=1.2))
    parts.append(txt(M + 14, y + h / 2 + 5, text, size, INK, "600"))
    return y + h


def ring(parts, y):
    """一致性哈希环示意：4 个节点 + 2 个 key。"""
    cx, cy, r = 280, y + 122, 100
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{LINE}" stroke-width="2"/>')
    # 节点：A 上、B 右、C 下、D 左（顺时针 A→B→C→D）
    nodes = [(90, "A", TEAL), (0, "B", BLUE), (270, "C", AMBER), (180, "D", PURPLE)]
    for ang, label, color in nodes:
        x = cx + r * math.cos(math.radians(ang))
        yy = cy - r * math.sin(math.radians(ang))
        parts.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="19" fill="{color}" stroke="{color}" stroke-width="1.5"/>')
        parts.append(txt(x, yy + 6, label, 17, "#FFFFFF", "700", anchor="middle"))
    # key：k1 在 A 与 B 之间（顺时针落到 B），k2 在 C 与 D 之间（顺时针落到 D）
    for ang, label in ((45, "k1"), (225, "k2")):
        x = cx + r * math.cos(math.radians(ang))
        yy = cy - r * math.sin(math.radians(ang))
        parts.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="5" fill="{INK}"/>')
        dx = 12 if ang == 45 else -12
        parts.append(txt(x + dx, yy + 5, label, 13.5, INK, "700",
                         anchor="start" if ang == 45 else "end"))
    # 中心说明
    parts.append(txt(cx, cy - 8, "key 顺时针", 14, SUB, "600", anchor="middle"))
    parts.append(txt(cx, cy + 14, "找到第一个节点", 14, SUB, "600", anchor="middle"))
    parts.append(txt(cx, cy + 64, "k1 → B；k2 → D", 13.5, INK, "600", anchor="middle"))
    return y + 244 + 12


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 全景", "海量数据与高并发的五大约束",
                  ["容量 / 吞吐 / 延迟 / 可用性 / 一致性",
                   "所有手段都是在约束之间做交换"])
    y = section(b, y, "① 五个约束")
    y = rows_card(b, y, [
        ("容量", "单机放不下 → 分片、冷热分层、压缩"),
        ("吞吐", "处理不过来 → 分片、并行、批量"),
        ("延迟", "请求等太久 → 缓存、就近读、索引"),
        ("可用性", "节点会坏 → 副本、选主、多数派"),
        ("一致性", "多份数据 → 共识、事务、冲突解决"),
    ], color=BLUE, title_size=16, desc_size=14.5, row_h=44)
    y += 8
    y = section(b, y, "② 七类手段")
    y = rows_card(b, y, [
        ("切：分片", "Range / Hash / 一致性哈希 / 目录式"),
        ("多：副本", "主从 / 多主 / 无主 + 多数派"),
        ("分：读写分离 / 存算分离", "计算与存储拆开，各自扩展"),
        ("快：引擎与缓存", "B+ 树 / LSM、列存、多级缓存"),
        ("并：批量 / 异步 / group commit", "一次做更多，少等几次"),
        ("弹：分裂 / 迁移 / 再平衡", "扩缩容时搬数据与副本"),
        ("层：冷热分层", "SSD / HDD / 对象存储 + 压缩"),
    ], color=TEAL, title_size=16, desc_size=14.5, row_h=44)
    y = footer_box(b, y, [
        "先测量瓶颈：慢 SQL / 锁 / IO / 网络",
        "先单机优化，再缓存与读写分离，最后分片",
        "没有免费午餐：每种扩展都在换一种约束",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 分片方式", "数据怎么切？四种常见路由",
                  ["Range / Hash / 一致性哈希 / 目录式",
                   "没有最好，只看和查询模式、迁移成本是否匹配"])
    y = section(b, y, "① 一致性哈希：key 顺时针找节点")
    y = ring(b, y)
    y = card(b, y, [
        "扩容/缩容只影响环上相邻区间；虚拟节点用来打散倾斜",
        "k1 落在 A、B 之间 → 顺时针落到 B；k2 → D",
    ], color=TEAL, size=15, line_h=26)
    y += 8
    y = section(b, y, "② 四种方式对比")
    y = rows_card(b, y, [
        ("Range 范围分片", "按 key 区间切；范围查询友好，自增键易热点"),
        ("Hash 哈希分片", "hash(key) mod N 均匀；扩缩容迁移大，常用固定槽"),
        ("一致性哈希", "哈希环 + 虚拟节点；扩缩容只影响相邻区间"),
        ("目录式", "元数据记录分片位置；灵活，但目录要可扩展高可用"),
    ], color=BLUE, title_size=16, desc_size=14.5, row_h=44)
    y = card(b, y, [
        "分片键：高基数、均匀、高频查询能带上；选错后迁移最贵",
        "分片后要处理：跨片查询 / 事务 / 全局 ID / 再分片",
    ], color=AMBER, size=15, line_h=26)
    y = footer_box(b, y, [
        "Range → TiKV Region / HBase Region",
        "Hash 槽 → Redis Cluster 16384 slots",
        "目录式 → HDFS NameNode / MongoDB config server",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · 副本写时序", "一条写要等几份副本确认？",
                  ["Leader 收写 → 复制日志 → 多数派确认 → 提交并 apply",
                   "3 副本：任意 2 份确认即可提交；挂 2 份则无法写"])
    xs = [90, 280, 470]
    names = ["Leader", "Follower A", "Follower B"]
    tags = ["接收写", "复制日志", "复制日志"]
    colors = [BLUE, GREY, GREY]
    top = y
    head_h = 46
    for cx, name, tag, color in zip(xs, names, tags, colors):
        w = 108
        b.append(rect(cx - w / 2, top, w, head_h, CARD, color, r=10, sw=1.4))
        b.append(txt(cx, top + 20, name, 15, color, "700", anchor="middle"))
        b.append(txt(cx, top + 38, tag, 12.5, SUB, anchor="middle"))
    body_top, body_bottom = top + head_h, top + 330
    for cx in xs:
        b.append(f'<line x1="{cx}" y1="{body_top}" x2="{cx}" y2="{body_bottom}" '
                 f'stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4,4"/>')

    ry = body_top + 30
    seq_arrow(b, xs[0], xs[1], ry, "Append（复制日志）", BLUE)
    seq_arrow(b, xs[0], xs[2], ry, "Append（复制日志）", BLUE, label_x=375)
    ry += 44
    seq_arrow(b, xs[1], xs[0], ry, "ack（已持久化）", TEAL)
    ry += 34
    seq_arrow(b, xs[2], xs[0], ry, "ack（已持久化）", TEAL)
    ry += 30
    ry = seq_note(b, ry, "Leader：自己 + A / B 任意 2 份确认 → 多数派，提交") + 16
    seq_arrow(b, xs[0], xs[1], ry, "commit 位点", AMBER, dashed=True)
    seq_arrow(b, xs[0], xs[2], ry, "commit 位点", AMBER, dashed=True, label_x=375)
    ry += 26
    ry = seq_note(b, ry, "apply 到状态机 → 返回客户端成功") + 14
    y = max(ry, body_bottom) + 14
    y = footer_box(b, y, [
        "3 副本：多数派 2，容忍 1 份故障；5 副本：多数派 3，容忍 2 份",
        "同步复制等多数派；异步复制不等，切主可能丢尚未复制的写",
        "副本不等于分片：副本保可用与读扩展，不扩单主写吞吐",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 分片 × 副本", "每个分片是一组副本",
                  ["路由层按分片键选分片；分片内用副本达成一致",
                   "Shared-nothing / Shared-storage / 存算分离"])
    # 路由层
    y = flow_box(b, M, y, W - 2 * M, 48, "路由层：解析分片键 → 找到分片 → 转发请求", color=BLUE, size=15.5)
    scx = W // 2
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    b.append(txt(scx + 8, y + 14, "分片 N（一组副本）", 14, SUB, "600"))
    # 一个分片内的三副本
    w, gap = 150, 16
    x0 = (W - (3 * w + 2 * gap)) / 2
    y0 = y + 22
    reps = [("Leader", "读 / 写", TEAL), ("Follower", "复制", GREY), ("Follower", "复制", GREY)]
    for i, (name, role, color) in enumerate(reps):
        x = x0 + i * (w + gap)
        b.append(rect(x, y0, w, 58, CARD, color, r=10, sw=1.5))
        b.append(txt(x + w / 2, y0 + 24, name, 15.5, color, "700", anchor="middle"))
        b.append(txt(x + w / 2, y0 + 44, role, 13.5, SUB, anchor="middle"))
    y = y0 + 58 + 14
    y = card(b, y, [
        "同一份数据 × 3 副本；写由 Leader 复制，多数派确认后提交",
        "分片扩展写吞吐，副本保证可用与读扩展",
    ], color=TEAL, size=15, line_h=26)
    y += 8
    y = section(b, y, "② 三种架构形态")
    y = rows_card(b, y, [
        ("Shared-nothing", "每节点自己的存储 + 计算；加节点扩容量与写"),
        ("Shared-storage", "计算共享一份存储；加只读节点不拷数据"),
        ("存算分离", "存储池独立；计算弹性；靠缓存 / 列存减网络"),
    ], color=BLUE, title_size=16, desc_size=14.5, row_h=44)
    y = footer_box(b, y, [
        "代表：TiKV（Multi-Raft）/ PolarDB（共享存储）/ Snowflake（存算分离）",
        "共享存储：写仍集中，只读节点靠 redo 回放追数据",
        "路由表 / 元数据服务本身也要高可用",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 存储引擎", "B+ 树与 LSM：两种写路径",
                  ["B+ 树：原地改页；读路径稳定，写是随机 IO",
                   "LSM：追加写 + 后台 compaction；写快，读有多层放大"])
    y = section(b, y, "① B+ 树（InnoDB 类）")
    y = step(b, y, "① 改 Buffer Pool 中的页 + 写 WAL",
             "页在内存中修改，WAL 先持久化", BLUE)
    y = step(b, y, "② 脏页刷回磁盘（随机写）",
             "页分裂/合并、二级索引维护带来额外写", BLUE)
    y = step(b, y, "读：根 → 叶，树高稳定",
             "范围扫描走叶子链表", TEAL, arrow_next=False)
    y += 12
    y = section(b, y, "② LSM 树（RocksDB / Cassandra / HBase）")
    y = step(b, y, "① 写 WAL + memtable（内存）",
             "写入是追加，不做随机页更新", AMBER)
    y = step(b, y, "② 写满 → flush 成不可变 SSTable",
             "顺序写文件，SST 分层/分级", AMBER)
    y = step(b, y, "③ 后台 compaction 合并多层 SST",
             "合并会重写文件 → 写放大；旧版本占空间", AMBER,
             arrow_next=False)
    y = card(b, y, [
        "读路径：memtable → 多层 SST（Bloom filter / 索引缓解）",
        "读放大、写放大、空间放大三者互相拉扯，调参就是取舍",
    ], color=TEAL, size=15, line_h=26)
    y += 8
    y = section(b, y, "③ 对照")
    y = rows_card(b, y, [
        ("写放大", "B+ 树：页分裂/脏页；LSM：compaction 重写"),
        ("读放大", "B+ 树：树高短；LSM：可能查多层 SST"),
        ("空间放大", "B+ 树：页碎片；LSM：旧版本占空间"),
        ("分析型", "再加一层：列存 + 压缩 + 向量化"),
    ], color=GREY, title_size=16, desc_size=14.5, row_h=44)
    y = footer_box(b, y, [
        "写多读少 / 日志型：偏向 LSM；点查事务 / 范围查询：偏向 B+ 树",
        "引擎决定单节点上限，分片再决定集群上限",
        "NVMe / RDMA / io_uring 让底层 IO 更快，瓶颈会上移到协议与锁",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 高并发读写", "读走缓存，写走批量，峰值走队列",
                  ["读：本地缓存 → Redis → Buffer Pool → 存储",
                   "写：WAL group commit → 落盘/复制；异步削峰"])
    y = section(b, y, "① 读路径：多级缓存")
    y = step(b, y, "① 应用本地缓存（Caffeine 等）",
             "最快、容量最小；注意失效与一致性", TEAL)
    y = step(b, y, "② 分布式缓存 Redis / Memcached",
             "共享命中、容量可扩；防穿透/击穿/雪崩", TEAL)
    y = step(b, y, "③ Buffer Pool / OS Page Cache",
             "数据库页缓存与系统页缓存；miss 回源存储", BLUE)
    y = step(b, y, "④ 存储设备；回源后回填上级缓存",
             "写路径按缓存更新策略失效 / 更新", GREY, arrow_next=False)
    y += 12
    y = section(b, y, "② 写路径：批量与 group commit")
    y = step(b, y, "① 请求写内存缓冲 + WAL",
             "先落日志，保证崩溃可恢复", AMBER)
    y = step(b, y, "② 多条写合并成一批，一次 fsync",
             "group commit：把一次落盘成本摊给多条写", AMBER)
    y = step(b, y, "③ 提交后：后台刷脏页 / 复制到副本",
             "异步复制、异步刷盘影响持久性与 RPO", PURPLE, arrow_next=False)
    y += 10
    y = card(b, y, [
        "缓存穿透：布隆过滤器 / 空值缓存；击穿：互斥重建",
        "雪崩：TTL 抖动 + 多级缓存 + 限流降级",
        "缓存一致性：Cache Aside / 延迟双删 / binlog 订阅",
        "队列削峰：积压是延迟；配合限流、隔舱、超时与幂等",
    ], color=RED, size=15, line_h=26)
    y = footer_box(b, y, [
        "热 key / 热点行：请求合并、分段锁、批量写",
        "监控：命中率、队列深度、P99、连接池、慢 SQL",
        "缓存不能当 source of truth；异步要接受最终一致",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 再平衡流程", "扩缩容不是把机器插上就行",
                  ["检测 → 计划 → 迁移 → 校验 → 切流 → 清理",
                   "全程限速：迁移不能把在线业务打满"])
    y = section(b, y, "① 一条再平衡链路")
    y = step(b, y, "① 检测", "容量 / CPU / IO / 热点 / 节点故障", BLUE)
    y = step(b, y, "② 计划", "选分片、副本或 leader；确定迁移顺序", BLUE)
    y = step(b, y, "③ 迁移", "快照 + 增量日志追平；新副本追上旧副本", TEAL)
    y = step(b, y, "④ 校验", "checksum、追齐位点，确认数据一致", TEAL)
    y = step(b, y, "⑤ 切流", "更新路由 / 切换 leader / 新旧副本切换", AMBER)
    y = step(b, y, "⑥ 清理", "下线旧副本，释放空间；观察容量水位", PURPLE, arrow_next=False)
    y = card(b, y, [
        "限速：每节点迁移并发、带宽、快照速率都要设上限",
        "迁移期间多一份临时副本；容量水位要预留",
        "故障恢复同理：新副本先追快照/日志，追上后才在线",
    ], color=AMBER, size=15, line_h=26)
    y += 10
    y = section(b, y, "② 冷热分层（容量的另一条线）")
    y = rows_card(b, y, [
        ("热数据", "内存 / SSD；高频访问，低延迟"),
        ("温数据", "HDD / 大容量盘；按需回温"),
        ("冷数据", "对象存储 / 归档；TTL、压缩、生命周期"),
    ], color=TEAL, title_size=16, desc_size=14.5, row_h=44)
    y = footer_box(b, y, [
        "对应：TiKV PD 调度 / Redis 槽迁移 / Kafka 分区重分配",
        "无自动分裂时靠人工预分片；迁移中 P99 上升要留缓冲",
        "监控副本 lag、迁移队列、热点与磁盘水位",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 选型速查", "先问约束，再选组合",
                  ["数据量、读写比、一致性、查询模式、可用性目标",
                   "同一系统通常叠加 3–5 种手段；先测量再扩展"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2

    y = flow_box(b, main_x, y, main_w, 56, "先量化：数据量 / 读写比 / P99", color=BLUE, size=14.5)

    decisions = [
        (["需要跨行 / 跨分片", "强事务？"], ["分片 + 每片共识", "（TiDB 类）"], RED, "是"),
        (["读多写少？"], ["缓存 + 读写分离", "只读节点"], TEAL, "是"),
        (["写入吞吐先到顶？"], ["分片 + 批量异步", "LSM 顺序写"], AMBER, "是"),
        (["分析型 /", "数据量超大？"], ["列存 + 存算分离", "冷热分层"], PURPLE, "是"),
    ]
    for i, (dl, outcome, color, yes) in enumerate(decisions):
        # 决策菱形
        b.append(arrow(scx, y, scx, y + 24, color=GREY))
        y += 24
        dc = y + 41
        diamond(b, scx, dc, main_w, 82, dl, size=14.5)
        # 分支：是 → 右侧结果框
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, yes, 14, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 32, side_w, 64, outcome, color=color, size=14)
        y = dc + 41
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 17, "否", 14, TEAL, "700"))
    b.append(txt(scx + 8, y + 17, "否", 14, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, main_x, y, main_w, 62, ["先单机优化：索引 / SQL / 缓存", "→ 不够再分片"], color=TEAL, size=14.5)

    y = footer_box(b, y + 14, [
        "反模式：过早分片 / 分片键选错 / 缓存当数据库",
        "副本 ≠ 分片；存算分离 ≠ 分库分表；异步复制 ≠ 强一致",
        "没有银弹：把瓶颈测出来，再在约束之间做交换",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-overview", fig1),
        ("fig2-sharding", fig2),
        ("fig3-quorum-write", fig3),
        ("fig4-shard-replica", fig4),
        ("fig5-storage-engine", fig5),
        ("fig6-cache-async", fig6),
        ("fig7-rebalance", fig7),
        ("fig8-selection", fig8),
    ):
        svg_path = Path(f"/tmp/ds-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
