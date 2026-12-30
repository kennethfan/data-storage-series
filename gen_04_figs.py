#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《存储引擎》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 4 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "04-存储引擎-figs"


# ── 图形组件 ──────────────────────────────────────────────────

def flow_box(parts, x, y, w, h, lines, color=TEAL, size=15.5, align="middle", fill=CARD, weight="600"):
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


def grid(parts, y, by_row=True):
    """3×3 数据网格：行布局（按行同色连续）或列布局（按列同色连续）。"""
    vals = [["1", "A", "90"], ["2", "B", "80"], ["3", "C", "70"]]
    headers = ["id", "name", "score"]
    cw, ch, big = 100, 34, 14
    total_w = 3 * cw + 2 * big
    x0 = (W - total_w) / 2
    colors = [TEAL, BLUE, AMBER]
    for j, htext in enumerate(headers):
        cx = x0 + j * cw + cw / 2
        parts.append(txt(cx, y + 14, htext, 13.5, SUB, "700", anchor="middle"))
    y += 24
    if by_row:
        for i in range(3):
            yy = y + i * (ch + big)
            for j in range(3):
                x = x0 + j * cw
                parts.append(rect(x, yy, cw, ch, CARD, colors[i], r=4, sw=1.4))
                parts.append(txt(x + cw / 2, yy + 22, vals[i][j], 14, INK, "600", anchor="middle"))
    else:
        for j in range(3):
            xx = x0 + j * (cw + big)
            for i in range(3):
                yy = y + i * ch
                parts.append(rect(xx, yy, cw, ch, CARD, colors[j], r=4, sw=1.4))
                parts.append(txt(xx + cw / 2, yy + 22, vals[i][j], 14, INK, "600", anchor="middle"))
    return y + 3 * ch + 2 * big


# ── 8 张内容配图 ──────────────────────────────────────────────

def fig1():
    b, y = header("图 1 · 三把尺子", "写放大、读放大、空间放大",
                  ["引擎的代价落在三处：写、读、空间",
                   "三者互相拉扯，调优就是取舍"])
    y = section(b, y, "① 定义")
    y = rows_card(b, y, [
        ("写放大 WA", "实际写盘字节 ÷ 用户写入字节；WAL、刷页、compaction"),
        ("读放大 RA", "一次查询读的字节 ÷ 返回字节；回表、多层 SST、解压"),
        ("空间放大 SA", "磁盘占用 ÷ 逻辑数据；旧版本、墓碑、碎片、预留"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y += 8
    y = section(b, y, "② 各自从哪里来")
    y = card(b, y, [
        "B+ 树：WAL + 脏页刷盘 + doublewrite + 索引维护 + 页分裂",
        "LSM：WAL + memtable flush + compaction 重写 + 旧版本/墓碑",
        "列存：压缩后扫描少，但解压耗 CPU；更新/删除要合并",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "容量规划要看 SA：数据涨 10% 不代表盘只涨 10%",
        "SSD 寿命看 WA：TBW 与写放大直接相关",
        "不要只盯读写 QPS，要把三笔账一起算",
    ])
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · B+ 树", "原地改页：读稳定，写随机",
                  ["非叶存 key + 指针；叶子存记录并用链表相连",
                   "修改先落 Buffer Pool 与 WAL，脏页后台刷盘"])
    # 树结构
    root_w, root_h = 230, 42
    rx = (W - root_w) / 2
    b.append(rect(rx, y, root_w, root_h, CARD, TEAL, r=10, sw=1.5))
    b.append(txt(W / 2, y + 27, "根页（key + 子指针）", 14.5, TEAL, "700", anchor="middle"))
    y += root_h
    # 内部节点
    iw, ih, igap = 200, 40, 24
    ix0 = (W - (2 * iw + igap)) / 2
    iy = y + 28
    b.append(arrow(W / 2, y, W / 2 - (iw + igap) / 2, iy, color=GREY))
    b.append(arrow(W / 2, y, W / 2 + (iw + igap) / 2, iy, color=GREY))
    for i in range(2):
        x = ix0 + i * (iw + igap)
        b.append(rect(x, iy, iw, ih, CARD, BLUE, r=10, sw=1.4))
        b.append(txt(x + iw / 2, iy + 26, f"内部页 {i + 1}", 14, BLUE, "700", anchor="middle"))
    y = iy + ih
    # 叶子节点
    lw, lh, lgap = 118, 42, 10
    lx0 = (W - (4 * lw + 3 * lgap)) / 2
    ly = y + 30
    for i in range(2):
        cx = ix0 + i * (iw + igap) + iw / 2
        b.append(arrow(cx, y, lx0 + (2 * i) * (lw + lgap) + lw / 2, ly, color=GREY))
        b.append(arrow(cx, y, lx0 + (2 * i + 1) * (lw + lgap) + lw / 2, ly, color=GREY))
    for i in range(4):
        x = lx0 + i * (lw + lgap)
        b.append(rect(x, ly, lw, lh, CARD, AMBER, r=8, sw=1.4))
        b.append(txt(x + lw / 2, ly + 26, f"叶页 {i + 1}", 13.5, AMBER, "700", anchor="middle"))
    y = ly + lh + 14
    b.append(arrow(lx0, y, lx0 + 4 * lw + 3 * lgap, y, color=TEAL, sw=2, head=8))
    b.append(txt(W / 2, y + 20, "叶子链表：范围扫描顺序读", 13.5, TEAL, "600", anchor="middle"))
    y += 34
    y = section(b, y, "② 写路径与读路径")
    y = step(b, y, "① 改 Buffer Pool 中的页 + 写 undo / WAL",
             "页在内存中修改；日志先保证可恢复", BLUE)
    y = step(b, y, "② 脏页后台刷盘（随机写）+ doublewrite",
             "页分裂 / 合并、二级索引维护带来额外写", BLUE)
    y = step(b, y, "读：根 → 叶，树高稳定",
             "覆盖索引减少回表；范围扫描走叶子链表", TEAL, arrow_next=False)
    y = footer_box(b, y, [
        "InnoDB 页默认 16KB；树高一般 2–4 层",
        "自增主键让插入尽量落在最后一页，减少随机分裂",
        "索引越多，写放大越大；读放大低是 B+ 树的强项",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · LSM 树", "先写内存，再顺序落盘，后台合并",
                  ["WAL → memtable → immutable → flush SST",
                   "compaction 合并多层 SST：写放大换读 / 空间"])
    y = section(b, y, "① 写路径")
    y = step(b, y, "① 写 WAL（顺序追加）", "先保证崩溃可恢复", BLUE)
    y = step(b, y, "② 写 memtable（内存有序结构）", "常见实现：跳表等有序结构", TEAL)
    y = step(b, y, "③ memtable 满 → immutable → flush", "顺序写成不可变 L0 SST", TEAL)
    y = step(b, y, "④ 后台 compaction：L0 → L1 → L2", "重写 SST 带来写放大；可限速", AMBER, arrow_next=False)
    y = section(b, y, "② 分层结构")
    # L0 三个 SST
    lw, lh, lgap = 148, 42, 10
    lx0 = (W - (3 * lw + 2 * lgap)) / 2
    b.append(txt(M, y + 14, "L0：key 范围可重叠（需逐个查）", 13.5, SUB, "700"))
    y += 24
    for i in range(3):
        x = lx0 + i * (lw + lgap)
        b.append(rect(x, y, lw, lh, CARD, AMBER, r=8, sw=1.4))
        b.append(txt(x + lw / 2, y + 26, f"SST {chr(65 + i)}", 13.5, AMBER, "700", anchor="middle"))
    y += lh
    b.append(arrow(W / 2, y, W / 2, y + 26, color=GREY))
    b.append(txt(W / 2 + 8, y + 18, "compaction", 13, SUB, "600"))
    y += 28
    # L1 两个 SST
    lw2, lh2, lgap2 = 230, 42, 16
    x0 = (W - (2 * lw2 + lgap2)) / 2
    b.append(txt(M, y + 14, "L1：层内 key 不重叠（二分 + Bloom）", 13.5, SUB, "700"))
    y += 24
    for i in range(2):
        x = x0 + i * (lw2 + lgap2)
        b.append(rect(x, y, lw2, lh2, CARD, TEAL, r=8, sw=1.4))
        b.append(txt(x + lw2 / 2, y + 26, f"SST {i + 1}", 13.5, TEAL, "700", anchor="middle"))
    y += lh2
    b.append(arrow(W / 2, y, W / 2, y + 26, color=GREY))
    y += 28
    b.append(rect(M, y, W - 2 * M, 42, CARD, BLUE, r=8, sw=1.4))
    b.append(txt(W / 2, y + 26, "L2：更大、更深的数据", 13.5, BLUE, "700", anchor="middle"))
    y += 42 + 12
    y = card(b, y, [
        "读：memtable → L0 逐个 → L1..Ln 定位",
        "Bloom filter / 索引块 / block cache 缓解读放大",
        "L0 堆积会触发 write stall；监控 pending compaction",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "代表：RocksDB / LevelDB / Cassandra / HBase",
        "写是顺序追加；随机性转移到 compaction 的重写里",
        "Bloom filter 有误判、不能删除（需墓碑 / 重建）",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · compaction 取舍", "leveled 还是 tiered？写、读、空间三选二",
                  ["leveled：读放大低、空间可控、写放大高",
                   "tiered：写放大低、读 / 空间放大高；时序可用 time-window"])
    y = section(b, y, "① 三种常见策略")
    y = rows_card(b, y, [
        ("leveled", "每层 key 不重叠；读快、空间稳；compaction 写放大高"),
        ("tiered / size-tiered", "同层多个 run；写放大低；读要多路归并"),
        ("time-window / FIFO", "按时段淘汰旧数据；适合 TTL / 时序"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=44)
    y = card(b, y, [
        "写放大：tiered < leveled",
        "读放大 / 空间放大：leveled < tiered",
        "混合策略常见：L0 leveled + 高层 tiered；配合限速与并发",
        "写放大 ↑ → SSD 寿命 ↓；空间放大 ↑ → 盘先满",
    ], color=AMBER, size=14, line_h=25)
    y = section(b, y, "② 两张对照表")
    y = card(b, y, [
        "B+ 树：写放大 = 页分裂 / 脏页 / 二级索引；读放大低",
        "LSM：写放大约 1 + 2 + 3 级重写；读写要先查多层",
        "调参目标：三笔账 + P99 延迟 + 后台 CPU / IO 余量",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "别只看 QPS：读写比、value 大小、热点、压缩 / 持久化级别",
        "压测要覆盖 compaction、故障恢复与重建索引",
        "写放大监控 + 剩余寿命 + compaction pending bytes",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 行存与列存", "同一份数据，两种排布",
                  ["行存：一行连续，适合 OLTP / 点查",
                   "列存：同列连续，适合压缩、扫描、聚合"])
    y = section(b, y, "① 行存：按行连续")
    y = grid(b, y, by_row=True)
    b.append(txt(M, y + 18, "一行 = 一个连续块；读整行，按主键更新友好", 13.5, SUB))
    y += 34
    y = section(b, y, "② 列存：按列连续")
    y = grid(b, y, by_row=False)
    b.append(txt(M, y + 18, "一列 = 一个连续块；只读需要的列，压缩率高", 13.5, SUB))
    y += 34
    y = card(b, y, [
        "查询 SELECT avg(score) 只读 score 列；行存要读整行",
        "按主键点查一行：行存一次页读；列存要拼多个列块",
        "列存更新 / 删除不友好：批量 + delete bitmap / merge",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "行存：InnoDB / PostgreSQL；列存：ClickHouse / Parquet",
        "压缩省 IO，但解压要 CPU；编码要贴合数据形状",
        "HTAP 可做行列双副本（如 TiFlash）",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 列存分析路径", "只读需要的列，越读越少",
                  ["列裁剪 → 分区 / 统计裁剪 → 谓词下推",
                   "解压 → 向量化过滤 / 聚合 → 延迟物化"])
    y = step(b, y, "① 列裁剪", "只读 SELECT / WHERE / JOIN 用到的列", BLUE)
    y = step(b, y, "② 分区裁剪 / ZoneMap", "min/max 等统计跳过无关块", BLUE)
    y = step(b, y, "③ 谓词下推", "过滤尽量靠近扫描，尽早减少数据", TEAL)
    y = step(b, y, "④ 解压", "字典 / RLE / Delta / Zstd 等编码", TEAL)
    y = step(b, y, "⑤ 向量化执行", "批处理 + SIMD，替代逐行函数调用", AMBER)
    y = step(b, y, "⑥ 延迟物化 / MPP", "最后才取整行；并行聚合分摊扫描", PURPLE, arrow_next=False)
    y = card(b, y, [
        "对象存储数据湖：Parquet/ORC 的 row group + footer 统计 + 分区",
        "小文件、元数据、更新是数据湖常见坑：合并小文件 / 定期重写",
        "HTAP：行存主副本 + 列存副本（TiFlash Learner，TSO 快照读）",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "TiFlash 复制不参与多数派投票，不拖慢事务提交",
        "列存分析多为准实时（复制 / 刷写延迟）",
        "向量化 / MPP 也要管内存、spill 与并行度",
    ])
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · WAL 与崩溃恢复", "先写日志，再改数据；checkpoint 推位点",
                  ["写：WAL 顺序落盘 → 内存页 / 内存表 → 脏页 / SST 后刷",
                   "恢复：重放 redo → 回滚未提交 undo → 对齐提交点"])
    y = flow_box(b, M, y, W - 2 * M, 52, "① 事务修改：Buffer Pool 页 / memtable + 写 undo", color=BLUE, size=14.5)
    cx = W / 2
    b.append(arrow(cx, y, cx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, M, y, W - 2 * M, 58, ["② 写 WAL：顺序写 + fsync / group commit", "已持久化"], color=TEAL, size=14.5)
    b.append(arrow(cx, y, cx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, M, y, W - 2 * M, 48, "③ 返回客户端成功（已提交）", color=AMBER, size=14.5)
    b.append(arrow(cx, y, cx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, M, y, W - 2 * M, 58, ["④ 后台刷脏页 / flush SST", "→ checkpoint 推进，日志可截断"], color=TEAL, size=14.5)
    b.append(arrow(cx, y, cx, y + 24, color=GREY))
    y += 24
    y = flow_box(b, M, y, W - 2 * M, 62, ["⑤ 崩溃恢复：WAL 重放 → undo 回滚未提交", "→ 回到一致点"], color=RED, size=14.5)
    y = card(b, y, [
        "fsync 策略：每次提交 / 每秒 / 不落盘 → 持久性与延迟取舍",
        "group commit：一次 fsync 合并多个事务",
        "doublewrite 防页撕裂；checksum 发现坏页",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "共识副本 ≠ 本地持久化：先落盘再 ack 才不丢",
        "副本管节点故障；备份管误删 / 逻辑错误",
        "checkpoint 间隔决定恢复时间与后台 IO 峰值",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 引擎怎么选", "先看访问模式，再看写 / 读 / 空间",
                  ["OLTP 点查事务 / 写多日志 / 扫描聚合 / HTAP / 数据湖",
                   "同一业务可有行存 + 列存 + LSM 多层组合"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2

    y = flow_box(b, main_x, y, main_w, 48, "先看：读写比 / value 大小 / 查询模式", color=BLUE, size=13.5)

    decisions = [
        (["事务型，点查 /", "范围查询为主？"], ["B+ 树行存", "InnoDB / MySQL"], TEAL),
        (["写多读少，", "日志 / KV / 时序？"], ["LSM 树", "RocksDB / Cassandra"], AMBER),
        (["扫描 / 聚合 /", "大宽表分析？"], ["列存", "ClickHouse / Parquet"], BLUE),
    ]
    for i, (dl, outcome, color) in enumerate(decisions):
        b.append(arrow(scx, y, scx, y + 22, color=GREY))
        y += 22
        dc = y + 39
        diamond(b, scx, dc, main_w, 78, dl, size=14)
        b.append(arrow(main_x + main_w, dc, side_x, dc, color=color))
        b.append(txt((main_x + main_w + side_x) / 2, dc - 8, "是", 13.5, color, "700", anchor="middle"))
        flow_box(b, side_x, dc - 30, side_w, 60, outcome, color=color, size=13.5)
        y = dc + 39
        if i < len(decisions) - 1:
            b.append(txt(scx + 8, y + 16, "否", 13.5, TEAL, "700"))
    b.append(txt(scx + 8, y + 16, "否", 13.5, TEAL, "700"))
    b.append(arrow(scx, y, scx, y + 22, color=GREY))
    y += 22
    y = flow_box(b, main_x, y, main_w, 58, ["HTAP / 数据湖：行列双副本", "TiFlash / Parquet + 引擎"], color=PURPLE, size=13.5)

    y = footer_box(b, y + 14, [
        "选型三问：读写比与更新频率 / value 大小 / 查询模式",
        "压测带真实分布，并观察 compaction、恢复、重建索引",
        "不要用默认参数的瞬时 QPS 下结论",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-metrics", fig1),
        ("fig2-bplus-tree", fig2),
        ("fig3-lsm-tree", fig3),
        ("fig4-compaction-tradeoff", fig4),
        ("fig5-row-column", fig5),
        ("fig6-columnar-path", fig6),
        ("fig7-wal-recovery", fig7),
        ("fig8-engine-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds4-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
