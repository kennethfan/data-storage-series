# 数据存储架构专题

面向 Java 后端开发者（5 年以上）的数据存储架构系列：机制为主、产品对照为辅，把分片、路由、副本、存算分离、存储引擎、缓存、异步削峰、弹性调度与冷热分层串成一张地图。

- 系列索引：[00-索引.html](./00-索引.html)
- 系列总纲：[00-系列总纲.md](./00-系列总纲.md)
- 第 1 篇（开篇）：[海量数据与高并发：数据存储产品的 8 种扩展思路](./01-海量数据与高并发.md) · [公众号 HTML](./01-海量数据与高并发.html)
- 第 2 篇：[分片与路由：从 Range、Hash 到一致性哈希](./02-分片与路由.md) · [公众号 HTML](./02-分片与路由.html)
- 第 3 篇：[副本与共识：主从、多主、无主到 Raft/Paxos](./03-副本与共识.md) · [公众号 HTML](./03-副本与共识.html)
- 第 4 篇：[存储引擎：B+ 树、LSM 树与列存](./04-存储引擎.md) · [公众号 HTML](./04-存储引擎.html)
- 第 5 篇：[缓存与高并发：多级缓存、热点与一致性](./05-缓存与高并发.md) · [公众号 HTML](./05-缓存与高并发.html)
- 第 6 篇：[异步与削峰：队列、批量、背压与限流](./06-异步与削峰.md) · [公众号 HTML](./06-异步与削峰.html)
- 第 7 篇：[弹性与再平衡：分裂、迁移、调度与流控](./07-弹性与再平衡.md) · [公众号 HTML](./07-弹性与再平衡.html)
- 第 8 篇：[冷热分层与成本：TTL、压缩、归档与 EC](./08-冷热分层与成本.md) · [公众号 HTML](./08-冷热分层与成本.html)
- 当前进度：**8/10 篇完成**（01 约 5969 中文字、02 约 5671 中文字、03 约 5620 中文字、04 约 5809 中文字、05 约 5749 中文字、06 约 5681 中文字、07 约 5796 中文字、08 约 5809 中文字；共 64 张内容配图 + 8 张封面）
- 日期：2026-12-30
- 在线：<https://kennethfan.github.io/data-storage-series/>

## 目录结构

```
data-storage-series/
├── README.md                      # 本文件
├── 00-索引.html                    # 系列索引页
├── 00-系列总纲.md                  # 系列规划与统一框架
├── 01-海量数据与高并发.src.md       # 源码稿（与成品 .md 一致，无代码截图）
├── 01-海量数据与高并发.md           # 成品 Markdown
├── 01-海量数据与高并发.html         # 公众号可粘贴 HTML（内联样式、相对路径引用图片）
├── 01-海量数据与高并发-figs/       # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 02-分片与路由.src.md
├── 02-分片与路由.md
├── 02-分片与路由.html
├── 02-分片与路由-figs/             # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 03-副本与共识.src.md
├── 03-副本与共识.md
├── 03-副本与共识.html
├── 03-副本与共识-figs/             # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 04-存储引擎.src.md
├── 04-存储引擎.md
├── 04-存储引擎.html
├── 04-存储引擎-figs/             # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 05-缓存与高并发.src.md
├── 05-缓存与高并发.md
├── 05-缓存与高并发.html
├── 05-缓存与高并发-figs/         # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 06-异步与削峰.src.md
├── 06-异步与削峰.md
├── 06-异步与削峰.html
├── 06-异步与削峰-figs/           # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 07-弹性与再平衡.src.md
├── 07-弹性与再平衡.md
├── 07-弹性与再平衡.html
├── 07-弹性与再平衡-figs/         # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── 08-冷热分层与成本.src.md
├── 08-冷热分层与成本.md
├── 08-冷热分层与成本.html
├── 08-冷热分层与成本-figs/       # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── mobile_fig.py                  # 手机版 560px 竖排单栏配图公共库
├── gen_01_figs.py / gen_02_figs.py / gen_03_figs.py / gen_04_figs.py / gen_05_figs.py / gen_06_figs.py / gen_07_figs.py / gen_08_figs.py        # 生成各篇 8 张内容配图
├── gen_01_cover.py / gen_02_cover.py / gen_03_cover.py / gen_04_cover.py / gen_05_cover.py / gen_06_cover.py / gen_07_cover.py / gen_08_cover.py      # 生成封面（1880x800，另存 1080 宽）
├── build_01_html.py / build_02_html.py / build_03_html.py / build_04_html.py / build_05_html.py / build_06_html.py / build_07_html.py / build_08_html.py    # 由 .md 生成 .html
├── index.html                     # 入口页（跳转到 00-索引.html）
└── .nojekyll                      # GitHub Pages 配置
```

## 构建

```bash
cd /Users/kenneth/agent/article/data-storage-series

# 1. 内容配图（Chrome + Pillow）
python3 gen_01_figs.py && python3 gen_02_figs.py && python3 gen_03_figs.py && python3 gen_04_figs.py && python3 gen_05_figs.py && python3 gen_06_figs.py && python3 gen_07_figs.py && python3 gen_08_figs.py

# 2. 封面
python3 gen_01_cover.py && python3 gen_02_cover.py && python3 gen_03_cover.py && python3 gen_04_cover.py && python3 gen_05_cover.py && python3 gen_06_cover.py && python3 gen_07_cover.py && python3 gen_08_cover.py

# 3. 公众号 HTML
python3 build_01_html.py && python3 build_02_html.py && python3 build_03_html.py && python3 build_04_html.py && python3 build_05_html.py && python3 build_06_html.py && python3 build_07_html.py && python3 build_08_html.py
```

配图规格沿用仓库约定：逻辑画布宽 560px、竖排单栏、正文 18–20px；Chrome 以 2x 渲染为 PNG，再缩到 1080 宽并输出 `web/*.jpg`。

## 第 1 篇的 8 张配图

1. `fig1-overview.png` — 五约束与七类手段全景
2. `fig2-sharding.png` — 分片方式：Range / Hash / 一致性哈希 / 目录式
3. `fig3-quorum-write.png` — 多数派写时序（3 副本，时序图）
4. `fig4-shard-replica.png` — 分片 × 副本与三种架构形态
5. `fig5-storage-engine.png` — B+ 树 vs LSM 树
6. `fig6-cache-async.png` — 缓存 / group commit / 异步削峰
7. `fig7-rebalance.png` — 再平衡流程与冷热分层
8. `fig8-selection.png` — 选型决策树

## 第 2 篇的 8 张配图

1. `fig1-request-path.png` — 分片请求路径：路由 → 分片 → 副本
2. `fig2-range-split.png` — Range 分片：区间、分裂与写热点
3. `fig3-hash-slots.png` — Hash 与固定槽：取模迁移 vs 槽迁移
4. `fig4-consistent-ring.png` — 一致性哈希环与 key 迁移
5. `fig5-directory-meta.png` — 目录式：元数据服务与客户端缓存
6. `fig6-shard-key.png` — 分片键：好键、坏键与跨分片代价
7. `fig7-rebalance-route.png` — 再平衡与路由过期纠正
8. `fig8-route-select.png` — 四种路由方式怎么选

## 第 3 篇的 8 张配图

1. `fig1-replica-overview.png` — 副本的收益、代价与核心问题
2. `fig2-models.png` — 三种复制模型：主从、多主、无主
3. `fig3-sync-modes.png` — 复制方式：同步、半同步、异步与多数派
4. `fig4-raft-sequence.png` — Raft 选举与日志复制时序（3 节点）
5. `fig5-partition.png` — 网络分区与脑裂
6. `fig6-consistency-read.png` — 一致性读：leader / lease / follower / 快照
7. `fig7-placement-ec.png` — 副本放置与纠删码
8. `fig8-kafka-isr.png` — Kafka ISR 与 acks

## 第 4 篇的 8 张配图

1. `fig1-metrics.png` — 三把尺子：写放大、读放大、空间放大
2. `fig2-bplus-tree.png` — B+ 树结构、页分裂与写路径
3. `fig3-lsm-tree.png` — LSM 树：memtable、SST 分层与 compaction
4. `fig4-compaction-tradeoff.png` — compaction 取舍：leveled vs tiered
5. `fig5-row-column.png` — 行存与列存：布局与压缩
6. `fig6-columnar-path.png` — 列存分析路径
7. `fig7-wal-recovery.png` — WAL、checkpoint 与崩溃恢复
8. `fig8-engine-select.png` — 引擎选型决策树

## 第 5 篇的 8 张配图

1. `fig1-cache-levels.png` — 多级缓存层级
2. `fig2-read-path.png` — 读路径与回源
3. `fig3-cache-problems.png` — 穿透、击穿、雪崩
4. `fig4-consistency-seq.png` — Cache Aside 与时序竞态
5. `fig5-write-path.png` — 高并发写：批量、group commit、异步削峰
6. `fig6-hotkey.png` — 热点治理：读热点与写热点
7. `fig7-protection.png` — 限流、背压、隔离、熔断与降级
8. `fig8-cache-select.png` — 缓存方案选型

## 第 6 篇的 8 张配图

1. `fig1-sync-vs-async.png` — 同步与异步
2. `fig2-queue-models.png` — 点对点、发布订阅与消费组
3. `fig3-batch-groupcommit.png` — 批量与 group commit
4. `fig4-backpressure.png` — 背压与有界队列
5. `fig5-rate-limit.png` — 限流算法
6. `fig6-circuit-breaker.png` — 熔断与隔离
7. `fig7-retry-idempotent.png` — 重试、幂等与死信
8. `fig8-async-select.png` — 异步方案选型

## 第 7 篇的 8 张配图

1. `fig1-elasticity.png` — 弹性的三个维度
2. `fig2-split-merge.png` — 分裂与合并
3. `fig3-scale-out-flow.png` — 在线扩容迁移六步
4. `fig4-scheduler.png` — 调度器闭环
5. `fig5-throttle.png` — 流控与限速
6. `fig6-migration-consistency.png` — 迁移一致性
7. `fig7-hotspot-recovery.png` — 热点与故障恢复
8. `fig8-rebalance-select.png` — 扩缩容决策

## 第 8 篇的 8 张配图

1. `fig1-cost-model.png` — 存储成本的六个因子
2. `fig2-tiering.png` — 冷热分层
3. `fig3-ttl-lifecycle.png` — TTL 与数据生命周期
4. `fig4-compression.png` — 压缩：算法、级别与可压缩性
5. `fig5-ec-dedup.png` — 纠删码、去重与副本
6. `fig6-tiering-practice.png` — 四类场景的分层实践
7. `fig7-cost-governance.png` — 成本治理闭环
8. `fig8-storage-select.png` — 存储分层与冗余怎么选

## 口径说明

- 本文系列机制为主、产品对照为辅，不锁定单个源码版本；涉及产品默认值/参数时只作示意，具体以对应版本文档为准。
- 后续计划：三种架构形态对照、选型与面试，详见 [00-系列总纲.md](./00-系列总纲.md)。
