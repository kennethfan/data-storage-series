#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《弹性与再平衡》8 张手机版内容配图（560px 逻辑宽、竖排单栏）。

内容为「数据存储架构专题」第 7 篇，配图均为机制示意，不含源码截图。
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from mobile_fig import (  # noqa: E402
    AMBER, BG, BLUE, CARD, FAINT, GREY, INK, LINE, PAPER, PURPLE, RED, SUB, TEAL,
    W, M, arrow, footer_box, card, header, rect, render, rows_card, section, step, svg, txt,
)

FIG_DIR = BASE / "07-弹性与再平衡-figs"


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
    b, y = header("图 1 · 弹性的三个维度", "能扩、能缩、能回滚",
                  ["容量 / 性能 / 可用性三条线；控制面决策、数据面执行",
                   "指标触发 → 调度 → 迁移 → 观测（闭环）"])
    y = section(b, y, "① 三个维度")
    y = rows_card(b, y, [
        ("容量弹性", "数据涨 → 加节点/分片/分层；看磁盘水位与增长"),
        ("性能弹性", "QPS / CPU / IO 涨 → 加节点/副本/读写分离"),
        ("可用性弹性", "故障 → 选主/补齐副本/降级；也要能缩容"),
    ], color=BLUE, title_size=15.5, desc_size=14, row_h=46)
    y = section(b, y, "② 触发与闭环")
    y = box_row(b, y, [("指标", BLUE), ("控制面", TEAL), ("数据面", AMBER), ("观测", PURPLE)],
                w=112, gap=14, h=48, size=14)
    b.append(txt(M, y + 18, "阈值 + 持续时间 + 冷却时间；防抖动；自动缩容更保守", 13.5, SUB))
    y += 32
    y = card(b, y, [
        "弹性 ≠ 自动扩机器：缩容、预测、回滚同样重要",
        "先定位瓶颈：单 key 热点 / 路由 / 元数据，加机器无效",
        "控制面是大脑、数据面是肌肉；限速是安全带",
    ], color=TEAL, size=14, line_h=25)
    return svg(y + 20, b)


def fig2():
    b, y = header("图 2 · 分裂与合并", "让分片保持合适的粒度",
                  ["split：容量/负载超阈值、热点散不开、恢复慢",
                   "merge：分片过多 → 元数据/心跳/小任务/副本开销"])
    y = section(b, y, "① 分裂流程")
    y = step(b, y, "① 选分裂点", "key 中位 / 采样统计 / 固定大小 / 业务边界", BLUE)
    y = step(b, y, "② 生成子分片元数据", "父子关系 + epoch / 版本", BLUE)
    y = step(b, y, "③ 切换路由", "新请求去子分片；旧请求重定向", TEAL)
    y = step(b, y, "④ 数据共享或后台迁移", "Range 可先共享后搬；哈希槽不能 split", TEAL, arrow_next=False)
    y += 6
    y = section(b, y, "② 合并与取舍")
    y = rows_card(b, y, [
        ("合并条件", "相邻、低负载、非热点、业务低峰；可回滚"),
        ("split 太频繁", "元数据膨胀、调度抖动；阈值要合适"),
        ("预分片", "提前切细避免运行期抖动；太细也浪费"),
    ], color=BLUE, title_size=15, desc_size=14, row_h=44)
    y = footer_box(b, y, [
        "Kafka 分区数 / Ceph PG 数需前期规划，后期调代价高",
        "单 key 热点：split 无效，需业务加盐 / 分桶",
        "TiKV Region / HBase Region / MongoDB chunk",
    ])
    return svg(y + 20, b)


def fig3():
    b, y = header("图 3 · 在线扩容迁移", "加节点之后：六步把数据搬过去",
                  ["检测 → 计划 → 迁移 → 校验 → 切流 → 清理",
                   "速度受限速与在线 SLO 约束；迁移期多一份临时数据"])
    y = step(b, y, "① 检测", "水位 / 负载 / 热点 / 故障域 / 副本 lag", BLUE)
    y = step(b, y, "② 计划", "选源/目标、优先级、批次、限速", BLUE)
    y = step(b, y, "③ 迁移", "快照 + 增量日志追平（或按 key / 块 / 槽复制）", TEAL)
    y = step(b, y, "④ 校验", "checksum / 大小 / 摘要 / 位点一致", TEAL)
    y = step(b, y, "⑤ 切流", "原子更新路由 / 切 leader / 所有权", AMBER)
    y = step(b, y, "⑥ 清理", "旧副本 / 旧数据下线，释放空间", PURPLE, arrow_next=False)
    y = card(b, y, [
        "迁 leader 只切主、成本低；迁副本要搬数据",
        "缩容 / 下线：先 drain → 追平 → 下线 → 清理",
        "扩容前留出迁移临时空间：别等 100% 满盘",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "失败要能取消、暂停、回滚与重新调度",
        "容量规划：迁移 + 快照 + compaction + 日志余量",
        "P99 抖动要有 SLO 预算",
    ])
    return svg(y + 20, b)


def fig4():
    b, y = header("图 4 · 调度器闭环", "目标、约束与 operator",
                  ["输入：拓扑 / 状态 / 目标 / 约束",
                   "输出：operator（分步、幂等、可回滚），执行后观测再决策"])
    y = flow_box(b, M, y, W - 2 * M, 58, [
        "输入：拓扑（store / AZ / 标签）+ 状态（大小 / leader / 副本 / 水位 / lag）",
    ], color=BLUE, size=13.5)
    cx = W / 2
    b.append(arrow(cx, y, cx, y + 20, color=GREY))
    y += 20
    y = flow_box(b, M, y, W - 2 * M, 58, [
        "目标：容量 / 负载 / leader / 副本均衡、热点、故障恢复、配额",
    ], color=TEAL, size=13.5)
    b.append(arrow(cx, y, cx, y + 20, color=GREY))
    y += 20
    y = flow_box(b, M, y, W - 2 * M, 58, [
        "约束：一次一个副本 / max unavailable / store limit / 冷却 / 优先级",
    ], color=AMBER, size=13.5)
    b.append(arrow(cx, y, cx, y + 20, color=GREY))
    y += 20
    y = flow_box(b, M, y, W - 2 * M, 58, [
        "输出：operator（迁移 / 切主 / 分裂 / 合并 / 补齐）→ 执行 → 观测 → 反馈",
    ], color=PURPLE, size=13.5)
    y = card(b, y, [
        "防抖动：阈值 + 滞回 + 冷却时间 + 观察窗口",
        "优先级：故障恢复 > 热点 > 均衡；多租户配额隔离",
        "可观测：pending operators / 迁移速率 / 失败重试 / 调度延迟",
    ], color=TEAL, size=14, line_h=25)
    y = footer_box(b, y, [
        "调度器在忙但水位不降 → 查限速 / 网络 / 热点 / 容量",
        "决策要可审计、可回放：为什么半夜搬了 20% 数据？",
        "PD / HDFS Balancer / Kafka controller / MongoDB / Ceph",
    ])
    return svg(y + 20, b)


def fig5():
    b, y = header("图 5 · 流控与限速", "迁移不能打满在线业务",
                  ["限速维度：并发 / 带宽 / 快照 / 重建 / 每盘 IOPS / CPU",
                   "闭环：观测在线 SLO 与水位 → 调速率或暂停"])
    y = rows_card(b, y, [
        ("限速维度", "每 store 并发、带宽、快照/重建速率、每盘 IOPS"),
        ("优先级与时间窗", "在线 > 迁移；核心 > 非核心；低峰窗口"),
        ("令牌 / 配额", "令牌桶 / 漏桶 / store limit / 复制限速"),
        ("过载保护", "在线 P99 升高或磁盘满 → 自动暂停迁移"),
    ], color=BLUE, title_size=15, desc_size=14, row_h=44)
    y = card(b, y, [
        "限速太紧：积压追不上；太松：IO 打满 → P99 爆",
        "先保守后放宽，压测 / 演练验证",
        "备份、compaction、重建、迁移不要挤同一窗口",
    ], color=AMBER, size=14, line_h=25)
    y = footer_box(b, y, [
        "迁移六步中每一步都要限速",
        "滚动迁移、一次少量；先扩后缩",
        "观测：迁移速率、在线 P99、失败重试、水位",
    ])
    return svg(y + 20, b)


def fig6():
    b, y = header("图 6 · 迁移一致性", "先追平、再校验、后切流",
                  ["副本替换：加 learner → 追快照/日志 → 校验 → 提升投票 → 移除旧副本",
                   "任何时刻多数派可用；变更一次只动一个副本"])
    y = step(b, y, "① 加新副本（learner）", "不参与投票，不影响多数派", BLUE)
    y = step(b, y, "② 从 leader / 健康副本拉快照", "尽量错峰、限速，避免打满源节点", BLUE)
    y = step(b, y, "③ 追增量日志", "位点 / 版本追平", TEAL)
    y = step(b, y, "④ 校验", "checksum / 摘要 / 大小；不通过不切流", TEAL)
    y = step(b, y, "⑤ 提升为投票副本", "learner → voter；确认多数派", AMBER)
    y = step(b, y, "⑥ 移除旧副本", "仍为 3 副本、跨故障域；清理旧数据", PURPLE, arrow_next=False)
    y = card(b, y, [
        "切流原子：元数据版本 / epoch 递增；旧路由被拒绝",
        "失败：保留旧副本 → 回滚 / 幂等重试",
        "迁移 ≠ 备份：在线搬数据 vs 历史副本；别用迁移替代备份",
    ], color=AMBER, size=14, line_h=25)
    return svg(y + 20, b)


def fig7():
    b, y = header("图 7 · 热点与故障恢复", "调度器最常打的两场仗",
                  ["热点：split / 迁 leader / 加读副本 / 限流",
                   "故障：副本不足 → 补齐 → 追平 → 上线；防重建风暴"])
    y = section(b, y, "① 热点调度")
    y = step(b, y, "① 识别", "单分片/节点 CPU、QPS、延迟、leader 热点、慢请求", BLUE)
    y = step(b, y, "② 读热点", "加读副本 / 缓存 / 本地缓存", TEAL)
    y = step(b, y, "③ 写热点", "split 热点分片、迁 leader、限流", AMBER)
    y = step(b, y, "④ 单 key 热点", "业务加盐 / 分桶 / 排队（split 无效）", PURPLE, arrow_next=False)
    y += 6
    y = section(b, y, "② 故障恢复")
    y = step(b, y, "① 节点挂 / 慢节点", "副本不足 / 驱逐 / 隔离", BLUE)
    y = step(b, y, "② 从健康副本拷贝", "错峰、限速、跳过已有数据", TEAL)
    y = step(b, y, "③ 追平 → 上线", "故障域分散；learner 追平后提升", AMBER)
    y = step(b, y, "④ 多节点故障", "优先级 + 分批，防重建风暴", PURPLE, arrow_next=False)
    y = footer_box(b, y, [
        "leader 迁移 ≠ 副本迁移：切主便宜、搬数据贵",
        "容量型 vs 负载型：水位高先分清增长还是倾斜",
        "自动扩缩容：配额 + 冷却 + 人工接管 + 审计",
    ])
    return svg(y + 20, b)


def fig8():
    b, y = header("图 8 · 扩缩容决策", "先定位瓶颈，再选动作",
                  ["容量 / 负载 / 热点 / 副本 / 路由，各有各的解",
                   "自动扩缩容要配额、冷却、审计与回滚"])
    main_x, main_w = M, 300
    side_x, side_w = 344, W - M - 344
    scx = main_x + main_w / 2
    y = flow_box(b, main_x, y, main_w, 46, "先看：瓶颈在哪？", color=BLUE, size=14)

    decisions = [
        (["磁盘水位 / 容量", "持续偏高？"], ["容量型：扩容", "+ 分层 / 压缩"], AMBER),
        (["CPU / 延迟 /", "吞吐不足？"], ["热点 → 拆 / 迁主", "资源 → 加节点 / 副本"], TEAL),
        (["副本不足 /", "故障域不满足？"], ["补齐副本", "先加后减 + 限速"], BLUE),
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
    y = flow_box(b, main_x, y, main_w, 58, ["别急着扩：查路由 / 元数据", "单 key 热点 / 下游瓶颈"], color=GREY, size=13.5)

    y = footer_box(b, y + 12, [
        "扩容前检查：瓶颈、配额、临时空间、限速、校验、回滚",
        "自动缩容要谨慎：长窗口趋势 + 冷却 + 人工确认",
        "记录审计：谁在什么时候搬了什么、为什么",
    ])
    return svg(y + 20, b)


if __name__ == "__main__":
    for name, fn in (
        ("fig1-elasticity", fig1),
        ("fig2-split-merge", fig2),
        ("fig3-scale-out-flow", fig3),
        ("fig4-scheduler", fig4),
        ("fig5-throttle", fig5),
        ("fig6-migration-consistency", fig6),
        ("fig7-hotspot-recovery", fig7),
        ("fig8-rebalance-select", fig8),
    ):
        svg_path = Path(f"/tmp/ds7-{name}.svg")
        svg_path.write_text(fn(), encoding="utf-8")
        render(svg_path, FIG_DIR / f"{name}.png", FIG_DIR / "web" / f"{name}.jpg")
