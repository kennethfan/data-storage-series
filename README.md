# 数据存储架构专题

面向 Java 后端开发者（5 年以上）的数据存储架构系列：机制为主、产品对照为辅，把分片、副本、存算分离、存储引擎、缓存、异步削峰、弹性调度与冷热分层串成一张地图。

- 系列总纲：[00-系列总纲.md](./00-系列总纲.md)
- 第 1 篇（开篇）：[海量数据与高并发：数据存储产品的 8 种扩展思路](./01-海量数据与高并发.md) · [公众号 HTML](./01-海量数据与高并发.html)
- 当前进度：**1/10 篇完成**（开篇约 5969 中文字、8 张手机版内容配图 + 封面）
- 日期：2026-12-29

## 目录结构

```
data-storage-series/
├── README.md                      # 本文件
├── 00-系列总纲.md                  # 系列规划与统一框架
├── 01-海量数据与高并发.src.md       # 源码稿（与成品 .md 一致，无代码截图）
├── 01-海量数据与高并发.md           # 成品 Markdown
├── 01-海量数据与高并发.html         # 公众号可粘贴 HTML（内联样式、相对路径引用图片）
├── 01-海量数据与高并发-figs/       # 8 张内容配图 PNG（1080 宽）+ web/*.jpg + 封面
├── mobile_fig.py                  # 手机版 560px 竖排单栏配图公共库
├── gen_figs.py                    # 生成 8 张内容配图
├── gen_cover.py                   # 生成封面（1880x800，另存 1080 宽）
└── build_html.py                  # 由 .md 生成 .html
```

## 构建

```bash
cd /Users/kenneth/agent/article/data-storage-series

# 1. 内容配图（Chrome + Pillow）
python3 gen_figs.py

# 2. 封面
python3 gen_cover.py

# 3. 公众号 HTML
python3 build_html.py
```

配图规格沿用仓库约定：逻辑画布宽 560px、竖排单栏、正文 18–20px；Chrome 以 2x 渲染为 PNG，再缩到 1080 宽并输出 `web/*.jpg`。

## 第一篇的 8 张配图

1. `fig1-overview.png` — 五约束与七类手段全景
2. `fig2-sharding.png` — 分片方式：Range / Hash / 一致性哈希 / 目录式
3. `fig3-quorum-write.png` — 多数派写时序（3 副本，时序图）
4. `fig4-shard-replica.png` — 分片 × 副本与三种架构形态
5. `fig5-storage-engine.png` — B+ 树 vs LSM 树
6. `fig6-cache-async.png` — 缓存 / group commit / 异步削峰
7. `fig7-rebalance.png` — 再平衡流程与冷热分层
8. `fig8-selection.png` — 选型决策树

## 口径说明

- 本文系列机制为主、产品对照为辅，不锁定单个源码版本；涉及产品默认值/参数时只作示意，具体以对应版本文档为准。
- 后续计划：分片与路由、副本与共识、存储引擎、缓存、异步削峰、弹性调度、冷热分层、三种架构形态对照、选型与面试，详见 [00-系列总纲.md](./00-系列总纲.md)。
