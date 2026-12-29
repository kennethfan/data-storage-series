#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《分片与路由》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 2 篇，配图均为机制示意，不含源码截图。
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

FIG_DIR = BASE / "02-分片与路由-figs"


# ── 图形组件 ──────────────────────────────────────────────────

def text_width(s, size):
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


def ring(parts, y):
    """一致性哈希环：4 个节点 + 2 个 key。"""
    cx, cy, r = 280, y + 122, 100
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{LINE}" stroke-width="2"/>')
    nodes = [(90, "A", TEAL), (0, "B", BLUE), (270, "C", AMBER), (180, "D", PURPLE)]
    for ang, label, color in nodes:
        x = cx + r * math.cos(math.radians(ang))
        yy = cy - r * math.sin(math.radians(ang))
        parts.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="19" fill="{color}" stroke="{color}" stroke-width="1.5"/>')
        parts.append(txt(x, yy + 6, label, 17, "#FFFFFF", "700", anchor="middle"))
    for ang, label in ((45, "k1"), (225, "k2")):
        x = cx + r * math.cos(math.radians(ang))
        yy = cy - r * math.sin(math.radians(ang))
        parts.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="5" fill="{INK}"/>')
        dx = 12 if ang == 45 else -12
        parts.append(txt(x + dx, yy + 5, label, 13.5, INK, "700",
                         anchor="start" if ang == 45 else "end"))
    parts.append(txt(cx, cy - 8, "key 顺时针", 14, SUB, "600", anchor="middle"))
    parts.append(txt(cx, cy + 14, "找到第一个节点", 14, SUB, "600", anchor="middle"))
    parts.append(txt(cx, cy + 64, "k1 → B；k2 → D", 13.5, INK, "600", anchor="middle"))
    return y + 244 + 12


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 分片请求路径", "一次读写，怎么找到那个分片？",
                  ["客户端 → 路由层（缓存 / 元数据）→ 分片 N",
                   "分片内 → leader 副本 → 多数派确认 → 返回"])
    y = flow_box(b, M, y, W - 2 * M, 46, "客户端：解析请求，取出分片键", color=BLUE, size=15.5)
    cx = W // 2
    b.append(arrow(cx, y, cx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, M, y, W - 2 * M, 62, [
        "路由层：本地路由缓存 → 元数据服务",
        "缓存未命中 / 路由过期 → 刷新后重试",
    ], color=TEAL, size=14.5)
    b.append(arrow(cx, y, cx, y + 22, color=GREY))
    y += 22
    b.append(txt(cx + 8, y + 14, "按分片键查表（区间 / 槽 / token）", 13.5, SUB, "600"))
    y = flow_box(b, M, y, W - 2 * M, 44, "定位到分片 N（一组副本）", color=AMBER, size=15.5)
    b.append(arrow(cx, y, cx, y + 20, color=GREY))
    y += 20
    w, gap = 150, 16
    x0 = (W - (3 * w + 2 * gap)) / 2
    for i, (name, role, color) in enumerate(
            [("Leader", "读 / 写", TEAL), ("Follower", "复制", GREY), ("Follower", "复制", GREY)]):
        x = x0 + i * (w + gap)
        b.append(rect(x, y, w, 56, CARD, color, r=10, sw=1.5))
        b.append(txt(x + w / 2, y + 23, name, 15.5, color, "700", anchor="middle"))
        b.append(txt(x + w / 2, y + 43, role, 13.5, SUB, anchor="middle"))
    y += 56 + 14
    y = card(b, y, [
        "分片内：leader 记日志 → 副本复制 → 多数派确认 → 提交",
        "路由过期：重定向 / epoch 错误 → 刷新缓存 → 幂等重试",
    ], color=TEAL, size=14.5, line_h=26)
    y += 8
    y = rows_card(b, y, [
        ("客户端路由（SDK）", "少一跳、性能好；每种语言要各实现一遍"),
        ("代理路由", "对应用透明；多一跳，代理本身要 HA"),
        ("中心元数据 + 缓存", "最灵活；元数据是权威，客户端缓存加速"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "路由层决定：正确性（不打错分片）/ 可用性 / 迁移无感",
        "客户端缓存减少元数据压力，但必须有失效与刷新机制",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · Range 分片", "有序区间：范围查询友好，自增键易热点",
                  ["每个分片负责连续 key 区间",
                   "达到大小/负载阈值就 split；小分片可以 merge"])
    y = section(b, y, "① 按 key 区间切")
    w, gap = 156, 12
    x0 = (W - (3 * w + 2 * gap)) / 2
    shards = [("[a, h)", "Shard 1", TEAL), ("[h, p)", "Shard 2", BLUE), ("[p, z)", "Shard 3", RED)]
    for i, (rng, name, color) in enumerate(shards):
        x = x0 + i * (w + gap)
        b.append(rect(x, y, w, 56, CARD, color, r=10, sw=1.5))
        b.append(txt(x + w / 2, y + 23, name, 15.5, color, "700", anchor="middle"))
        b.append(txt(x + w / 2, y + 43, rng, 13.5, SUB, anchor="middle"))
    y += 56 + 10
    b.append(txt(W / 2, y + 14, "新写入（自增 ID）→ 全部落到最后一片", 14, RED, "700", anchor="middle"))
    y += 26
    y = card(b, y, [
        "范围查询只打相邻分片；跨区间查询要广播",
        "自增 ID / 时间戳做范围键：写入全压在一个分片",
    ], color=RED, size=14.5, line_h=26)
    y += 8
    y = section(b, y, "② 分裂：阈值到了就拆")
    y = step(b, y, "① 选分裂点", "分片过大 / 负载过高 → 选 split key", BLUE)
    y = step(b, y, "② 生成两个子分片", "边界写入元数据，父分片退休", TEAL)
    y = step(b, y, "③ 路由缓存更新", "旧请求收到 epoch / 重定向，刷新后重试", TEAL, arrow_next=False)
    y = card(b, y, [
        "打散键：雪花 ID / AUTO_RANDOM / 前缀哈希",
        "预分裂：导入前把区间切细，避免全挤一片",
        "动态调度：split 之后把 leader 迁到空闲节点",
    ], color=AMBER, size=14.5, line_h=26)
    y = footer_box(b, y, [
        "代表：TiKV Region（key range）、HBase Region",
        "范围分片 + 自增主键 = 单点写热点",
        "组合：Range 分散写入后，再用 hash / 时间桶防热点",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · Hash 与固定槽", "取模扩容会全量搬家，固定槽只搬一部分",
                  ["hash(key) mod N：N 变化 → 大量 key 迁移",
                   "固定槽：先 hash 到槽，槽再映射到节点"])
    y = section(b, y, "① 直接取模：N=3 → N=4")
    y = card(b, y, [
        "N=3：k1→B，k2→C，k3→C，k4→A",
        "N=4：k1→A，k2→B，k3→A，k4→B",
        "四条全部换家：扩容代价 ≈ 全量重映射",
    ], color=RED, size=14.5, line_h=26)
    y += 8
    y = section(b, y, "② 固定槽：槽数不动，节点可变")
    y = step(b, y, "① key 先算槽位", "Redis Cluster：CRC16(key) % 16384", BLUE)
    y = step(b, y, "② 槽 → 节点映射表", "元数据记录哪个节点负责哪些槽", TEAL)
    y = step(b, y, "③ 扩容只迁移槽", "把一部分槽从旧节点搬到新节点", AMBER, arrow_next=False)
    y = card(b, y, [
        "迁移中：旧节点对迁出槽回 ASK（临时重定向）",
        "迁移完成：槽归新节点，客户端按 MOVED 更新映射",
        "多 key 操作要求同槽；hash tag 可把 key 绑到同槽",
    ], color=TEAL, size=14.5, line_h=26)
    y = footer_box(b, y, [
        "Redis Cluster：16384 槽 + CRC16 + MOVED/ASK",
        "固定槽是预分片：槽数定好，节点数可变",
        "哈希分片的代价：范围查询 / 排序 / 聚合要 scatter-gather",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 一致性哈希", "增删节点只影响环上相邻一段",
                  ["节点与 key 都映射到同一个哈希环",
                   "key 顺时针找到第一个节点；虚拟节点用来打散倾斜"])
    y = ring(b, y)
    y = card(b, y, [
        "增删节点：只迁移相邻区间的 key（平均约 1/N）",
        "虚拟节点：每个物理节点占环上多个位置，分布更均匀",
        "热点 key 仍然只落一处：虚拟节点不解决热 key",
    ], color=TEAL, size=14.5, line_h=26)
    y += 8
    y = section(b, y, "② 和固定槽对比")
    y = rows_card(b, y, [
        ("固定槽", "槽数固定、集中映射；迁移单位是槽"),
        ("一致性哈希", "算法推导归属、去中心；节点变化自动收敛"),
        ("共同点", "都适合点查；范围查询都要扫全部分片 / 全环"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "代表：Cassandra（token + vnode）、Dynamo（vnode）",
        "副本：环上顺时针取 N 个节点（可带机架/可用区约束）",
        "节点变化期间客户端可能读到旧路由，需要重试",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 目录式路由", "元数据服务记着：数据块到底在哪",
                  ["HDFS NameNode / MongoDB config server / HBase meta",
                   "客户端先查目录，再直连数据节点"])
    y = flow_box(b, M, y, W - 2 * M, 46, "客户端", color=BLUE, size=15.5)
    cx = W // 2
    b.append(arrow(cx, y, cx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, M, y, W - 2 * M, 62, [
        "元数据服务：NameNode / config server / hbase:meta",
        "回答：这个 key / 块现在在哪个节点？",
    ], color=TEAL, size=14)
    b.append(arrow(cx, y, cx, y + 22, color=GREY))
    y += 22
    b.append(txt(cx, y + 16, "拿到位置后，客户端直连数据节点", 13.5, SUB, "600", anchor="middle"))
    y += 28
    w, gap = 150, 16
    x0 = (W - (3 * w + 2 * gap)) / 2
    for i, (name, role, color) in enumerate(
            [("DataNode", "HDFS", TEAL), ("RegionServer", "HBase", BLUE), ("分片 / chunk", "MongoDB", PURPLE)]):
        x = x0 + i * (w + gap)
        b.append(rect(x, y, w, 56, CARD, color, r=10, sw=1.5))
        b.append(txt(x + w / 2, y + 23, name, 14.5, color, "700", anchor="middle"))
        b.append(txt(x + w / 2, y + 43, role, 13.5, SUB, anchor="middle"))
    y += 56 + 14
    y = card(b, y, [
        "HDFS：NameNode 管 文件 → 块 → DataNode；块默认 128MB、3 副本",
        "MongoDB：config server 管 chunk；mongos 路由，balancer 迁移",
        "HBase：hbase:meta 管 Region → RegionServer；客户端缓存位置",
        "Ceph：CRUSH 用 cluster map 算 OSD，不是中心化目录",
    ], color=TEAL, size=14, line_h=26)
    y += 8
    y = section(b, y, "② 元数据服务要解决什么")
    y = rows_card(b, y, [
        ("高可用", "NameNode HA / config server 副本集 / PD 内置 etcd"),
        ("规模", "元数据会膨胀；QPS、内存、变更风暴都要监控"),
        ("缓存与纠错", "客户端缓存 + 版本校验 + 重定向 / 退避重试"),
    ], color=AMBER, title_size=15.5, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "目录式灵活，但元数据是单点风险：必须 HA + 缓存 + 降级",
        "大对象 / 块级存储常用：HDFS、对象存储",
        "目录式与算法式并非互斥：Ceph CRUSH 是折中",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 分片键与跨分片代价", "选错分片键，后面全在还债",
                  ["高基数、均匀、查询能带上、取值稳定",
                   "分片之后，跨片问题要逐个设计"])
    y = section(b, y, "① 好键 vs 坏键")
    y = rows_card(b, y, [
        ("好：用户 ID（查询都带）", "均匀、点查直达；事务尽量落单片"),
        ("好：租户 ID + 时间（组合）", "隔离 + 范围查询；注意大租户倾斜"),
        ("坏：自增 ID 做范围键", "写入全压最后一个分片"),
        ("坏：状态 / 性别等低基数", "数据严重倾斜"),
        ("坏：时间戳做哈希键", "查询要扫全部分片"),
    ], color=TEAL, title_size=15.5, desc_size=14, row_h=44)
    y += 8
    y = section(b, y, "② 跨分片代价")
    y = card(b, y, [
        "跨片查询 / 分页：scatter-gather 归并；深分页昂贵",
        "跨片 JOIN：广播表 / 绑定表 / 应用拼装 / 搜索索引",
        "跨片事务：2PC / TCC / Saga / 最终一致；尽量单分片",
        "全局 ID：雪花 / 号段 / UUID；分片自增会冲突",
        "全局索引：本地索引要带分片键；全局索引写入维护多份",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "分片键尽量不可变；变更成本 ≈ 数据搬迁 + 校验 + 切流",
        "预分片：按 2–4 倍规划，留扩容余量",
        "没有完美键：组合键 / 哈希 / 加盐折中",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 再平衡与路由变更", "搬数据，还要让在线请求无感",
                  ["检测 → 计划 → 迁移 → 校验 → 切流 → 清理",
                   "重定向与路由缓存：MOVED / ASK / epoch / 退避重试"])
    y = section(b, y, "① 再平衡一条链路")
    y = step(b, y, "① 检测", "容量 / 负载 / 热点 / 节点故障", BLUE)
    y = step(b, y, "② 计划", "选分片、槽或副本；确定迁移顺序", BLUE)
    y = step(b, y, "③ 迁移", "快照 + 增量追平（槽 / Region / chunk）", TEAL)
    y = step(b, y, "④ 校验", "checksum / 位点追齐", TEAL)
    y = step(b, y, "⑤ 切流", "更新路由 / 切 leader / 切换新旧副本", AMBER)
    y = step(b, y, "⑥ 清理", "下线旧副本，释放空间", PURPLE, arrow_next=False)
    y = card(b, y, [
        "限速：每节点并发、带宽、快照速率；预留临时副本空间",
        "迁移期间 P99 上升要留缓冲；写重试要幂等",
        "热点：split / 迁 leader / 加盐 / 副本读 / 缓存",
    ], color=AMBER, size=14, line_h=25)
    y += 8
    y = section(b, y, "② 路由过期怎么纠正")
    y = rows_card(b, y, [
        ("Redis", "MOVED（永久迁移）/ ASK（迁移中临时转发）"),
        ("TiKV", "Region epoch / 重定向；客户端刷新 Region 缓存"),
        ("MongoDB", "stale config → mongos 刷新元数据"),
        ("HBase", "NotServingRegion 重试 / 刷新位置缓存"),
    ], color=TEAL, title_size=15.5, desc_size=14, row_h=44)
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 路由方式怎么选", "先看查询模式，再看迁移与元数据",
                  ["Range / Hash 槽 / 一致性哈希 / 目录式",
                   "产品多为组合：Range + 缓存、槽 + 重定向"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2

    y = flow_box(b, main_x, y, main_w, 56, "先看：查询 / 写入 / 节点变化", color=BLUE, size=14.5)

    decisions = [
        (["需要范围扫描", "或有序遍历？"], ["Range 分片", "TiKV / HBase"], TEAL),
        (["点查为主、", "写入要均匀？"], ["Hash / 固定槽", "Redis Cluster"], AMBER),
        (["节点频繁增减、", "想去中心？"], ["一致性哈希", "Cassandra / Dynamo"], PURPLE),
    ]
    for i, (dl, outcome, color) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 24, color=GREY))
        y += 24
        dc = y + 41
        diamond(b, scx, dc, main_w, 82, dl, size=14.5)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, "是", 14, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 32, side_w, 64, outcome, color=color, size=14)
        y = dc + 41
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 17, "否", 14, TEAL, "700"))
    b.append(txt(scx + 8, y + 17, "否", 14, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, main_x, y, main_w, 62, ["目录式：元数据表 + 缓存", "HDFS / MongoDB / HBase"], color=GREY, size=14)

    y = footer_box(b, y + 14, [
        "没有最好，只有和访问模式最匹配",
        "别用 hash(key) mod N 直接扩容；改用固定槽 / 一致性哈希",
        "分片键尽量不可变；预分片留 2–4 倍余量",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-request-path", fig1),
        ("fig2-range-split", fig2),
        ("fig3-hash-slots", fig3),
        ("fig4-consistent-ring", fig4),
        ("fig5-directory-meta", fig5),
        ("fig6-shard-key", fig6),
        ("fig7-rebalance-route", fig7),
        ("fig8-route-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds2-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
