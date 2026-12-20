# KB Flywheel

（本skill主要为在你有多个AI工具的情况下，统一你的提示词和知识库，减少上下文，且根据你的任务自动迭代知识库和提示词以适配你的使用习惯。让你能在换AI工具的时候，不用再每次都说一遍提示词）

**多AI使用统一提示词可迭代版本** — 给 AI agent 一套它会真正去读、并且会自我迭代的知识库：任务前强制预检（读没读得到证明），任务后把经验凝练成规则，攒够两次独立任务才允许写回，全程有备份可回滚。

[![GitHub Release](https://img.shields.io/badge/download-v0.1.0%20zip-green)](https://github.com/xuan198000/kb-flywheel/releases/latest)

## 目录

1. [为什么要先装一个本地知识库](#1-为什么要先装一个本地知识库) ← 新手从这里开始
2. [下载安装](#2-下载安装不用-npx直接下压缩包)
3. [不想下载？直接复制提示词](#3-不想下载直接复制提示词)
4. [提示词主要有哪些](#4-提示词主要有哪些)
5. [快速开始](#5-快速开始)
6. [配置 / 目录 / 文件说明 / 安全](#6-配置--目录--文件说明--安全)

---

## 1. 为什么要先装一个本地知识库

这个 skill 的本质是「让 AI 读写你电脑上的 Markdown 文件」。所以**先要有一个能管理本地 Markdown 的笔记软件**，把提示词和规则文件放进去，AI 才有东西可读写。四款免费、本地优先的选择（联网核实于 2026-12-20）：

| 软件 | 官网下载 | 免费情况 | 笔记是否本地 Markdown | 优势 | 劣势 |
|---|---|---|---|---|---|
| **Obsidian**（推荐） | https://obsidian.md/zh/download | 本体免费、免注册、不限功能；同步/发布付费 | ✅ 是，库=Vault，纯 `.md` 文件 | 中文界面和论坛齐全、插件生态最大、纯文本文件最稳妥 | 跨设备同步要自己配坚果云/Git，官方 Sync 收费 |
| **思源笔记 SiYuan** | https://b3log.org/siyuan/download.html | 本地永久免费、免注册、离线可用；同步付费 | ⚠️ 写作是 Markdown，但文件本体是 `.sy`（JSON），靠导入/导出 | 中文原生、开箱即用、块引用/PDF 标注/闪卡、官网提示可用百度网盘下载 | 不是纯 `.md` 文件；同步/云备份付费 |
| **Logseq OG** | https://github.com/logseq/og/releases | 开源免费（AGPL-3.0） | ✅ 是，纯 Markdown/Org 文件 | 大纲/日记流、块引用强 | 2026 年 4 月起 OG 版只做维护、无新功能；主推的 2.0 DB 版已改存数据库，不再是纯 md，别装错 |
| **Joplin** | https://joplinapp.org/download/ | 免费开源（MIT）、无广告；云同步付费 | ⚠️ 笔记本体存本地 SQLite，Markdown 靠导入/导出 | 端到端加密、同步方案成熟、可自建服务器 | 不是一笔记一文件；国内别从 `joplin.com.cn` 等假域名下，只认 `joplinapp.org` |

**新手建议**：只想安静写 Markdown、要 AI 直接读写文件 → **Obsidian**。想要中文开箱即用、不在意文件格式 → **思源**。装完软件，新建笔记库（Vault），把下面复制的提示词或下载的 skill 文件夹放进去即可。

> 数据安全：密码、身份证、病历、案件材料**不要**放进会同步到云端的知识库；用本地加密笔记本或单独本地目录。

---

## 2. 下载安装（不用 npx，直接下压缩包）

到 [Releases 页面](https://github.com/xuan198000/kb-flywheel/releases/latest)，下载 **Assets** 里的 `Source code (zip)`，或直接用固定链接：

- zip：`https://github.com/xuan198000/kb-flywheel/archive/refs/tags/v0.1.0.zip`
- tar.gz：`https://github.com/xuan198000/kb-flywheel/archive/refs/tags/v0.1.0.tar.gz`

下载后解压，把里面的 `kb-flywheel` 文件夹整个复制到你的 skills 目录：

```bash
# Claude Code
cp -r kb-flywheel ~/.claude/skills/
# WorkBuddy
cp -r kb-flywheel ~/.workbuddy/skills/
# 其他 Agent：放到该工具约定的 skills 目录即可
```

重启 AI 工具，说一句「用 kb-flywheel 搭一个会自动迭代的知识库」即可触发。

备选（`skills.sh` 收录后可用，刚发布可能 404）：`npx skills add xuan198000/kb-flywheel`

---

## 3. 不想下载？直接复制提示词

如果只想让 AI 按这套规矩干活、不装脚本，把下面这段整段复制到你的 AI 对话开头（或存成 `AGENTS.md` / `CLAUDE.md` 放进知识库根目录）。**这是纯提示词版，不依赖任何脚本，任何能读 Markdown 的 AI 都能用**：

```
你是我的知识库管家，严格按下面规则工作。规则写在文件里，不要凭记忆执行。

【加载顺序】
1. 每次任务前，先读知识库根目录的 AGENTS.md，再读 GLOBAL.md。
2. 按问题里的关键词，只加载 GLOBAL.md「触发词索引」表里命中的分类文件，没命中不读。
3. 把读过哪些文件列出来给我看。verify 不过（必读文件没读全）就不许开工。

【五步闭环】
1. 预检：读 AGENTS.md + GLOBAL.md + 命中的分类文件，并列出读过的文件。
2. 执行：按读到的规则正常完成任务。
3. 复盘：任务做完立刻提炼——只沉淀"以后怎么做的方法/规则"，不沉淀流水账、新闻、案件材料。同一方法要在 2 次以上独立任务里复现才算数。
4. 写回：把新规则追加到规则文件末尾（不许插在中间、不许整段重写），先备份再写，写完记一条 CHANGELOG；必须等我点头才能写。
5. 验闭环：用新规则的触发词造一个问题，看预检能不能命中它；命中不了说明规则存了却用不上，回去修触发词表。

【核心原则】
1. 规则只在文件里，不在记忆里，不凭记忆执行。
2. 读过要留痕，verify 不过就停。
3. 触发词命中才加载，省上下文。
4. 提炼规则不提炼流水账。
5. 证据门≥2 次才准写回。
6. 只追加不重写，先备份后改动。
7. 写回要人确认，不自动发布、不自动推送。

【红线】
- 密码、身份证、病历、案件材料不进会同步到云端的知识库。
- 不改规则文件正文中间的行（行号索引会失效），只在末尾追加。
- 不确定、没核实、只有单一来源的数字，标注"未核实"，不编造。
```

这段是「灵魂」，脚本版是在它之上加了**自动留痕 + 证据计数 + 自动备份**，更省心但要多装几个文件。两者规则完全一致，选一个用即可。

---

## 4. 提示词主要有哪些

整套 skill 的提示词分三层，按「用不用得上」按需加载，目的都是省上下文、又不漏红线：

| 层 | 文件 | 作用 | 什么时候加载 |
|---|---|---|---|
| 第 1 层 | `SKILL.md` | 主提示词：什么时候用、7 条核心原则、五步工作流、红线 | AI 判断这个 skill 被触发时 |
| 第 2 层 | `assets/kb-template/GLOBAL.md` | 全局规则 + **触发词索引表**（关键词→规则文件） | 每次任务必读 |
| 第 2 层 | `assets/kb-template/AGENTS.md` | AI 入口：先读什么、加载顺序 | 每次任务必读 |
| 第 2 层 | `assets/kb-template/分类提示词/C0-General.md` | 分类规则模板 | 触发词命中才读 |
| 第 3 层 | `references/design-principles.md` | 闭环 6 问、渐进披露、失败模式 | 想理解设计理念时按需读 |
| 第 3 层 | `references/distillation-rules.md` | 什么该沉淀成规则 | 做复盘写回时按需读 |

**核心的 7 条原则**（来自 SKILL.md，也是上面可复制提示词里的「核心原则」）：

1. 规则只在文件里，不在 AI 记忆里——不凭记忆执行。
2. 读过要留痕——读过不算，要 verify 证明，不过就停。
3. 触发词命中才加载——关键词映射到规则文件，只加载命中的，保护上下文。
4. 提炼规则不提炼流水账——只有"怎么做"的知识才晋升，日志/案件/新闻不是规则。
5. 证据门 ≥ 2——同一方法要在 2 次独立任务里复现，才准写回。
6. 只追加不重写——写回只在文件末尾追加，不插中间（保护行号索引），先备份 + CHANGELOG。
7. 人要确认——AI 只准备提案，人点头才写回，不自动提交/推送。

**触发词索引表**（GLOBAL.md 里，运行时解析，改表就换路由，不用动脚本）：

```
| 命中词 | 加载 |
|---|---|
| 安全 / 登录 / 鉴权 | 分类提示词/C0-General.md |
| 风格 / 语气 / 格式 | 分类提示词/C0-General.md |
```

**什么该沉淀成规则**（distillation-rules.md 的判断标准）：

- ✅ 该沉淀：可复用的方法（"遇到 X 就做 Y，因为 Z"）、红线边界、该加进触发表的词、对错误规则的修正、抓到真错的验证步骤。
- ❌ 不该沉淀：单次任务的流水账、新闻/案件/客户数据、一次性事实、没有可测行为的空话、没来源没日期的数字。
- 写回前四问：① 会改变未来另一个任务的做法吗？② 写成"遇到 Y 做 X"了吗？③ 是不是在 2 次独立任务里出现过？④ 现有文件是不是已经覆盖（那就合并，别重复堆）。

---

## 5. 快速开始

```bash
# 1. 生成一个知识库骨架（只需一次）
python scripts/init_kb.py ./knowledge-base --title "My KB"

# 2. 告诉 skill 知识库在哪
export KB_ROOT=./knowledge-base

# 3. 每个任务开始前
python scripts/kb_preflight.py check --question "用户的完整问题"
python scripts/kb_preflight.py mark "/绝对路径/A.md" "/绝对路径/B.md"
python scripts/kb_preflight.py verify        # 必须输出 PASS

# 4. 任务结束后立刻
python scripts/kb_reflect.py --task "..." --outcome "..." --method "这次学到什么"

# 5. 同一方法复现两次、你确认后
python scripts/kb_apply.py "proposals/目录里的提案文件.md" --confirm
```

---

## 6. 配置 / 目录 / 文件说明 / 安全

| 配置 | 方式 | 默认 |
|---|---|---|
| 知识库位置 | `KB_ROOT` 环境变量或 `--kb-root` | `./knowledge-base` |
| 路由规则 | GLOBAL.md 里的 `触发词索引` 表 | 运行时解析 |
| 敏感档案 | 任意 `.md` 加 `gate: 文件A|文件B` frontmatter | 命中才读 |
| 证据门阈值 | `kb_reflect.py` / `kb_apply.py` 里的 `EVIDENCE_THRESHOLD` | `2` |

知识库目录结构：

```
knowledge-base/          ← 即 KB_ROOT 指向的目录
├── AGENTS.md
└── 00-AI提示词中枢/
    ├── GLOBAL.md
    ├── CHANGELOG.md
    └── 分类提示词/C*.md
```

文件说明：

- `SKILL.md` — agent 读的触发条件、工作流、红线。
- `scripts/kb_preflight.py` — check / mark / verify。
- `scripts/kb_reflect.py` — 复盘提案 + 证据计数。
- `scripts/kb_apply.py` — 门禁写回 + 备份。
- `scripts/init_kb.py` — 一键搭知识库骨架。
- `references/design-principles.md` — 闭环 6 问、渐进披露、失败模式。
- `references/distillation-rules.md` — 什么该沉淀成规则。
- `assets/kb-template/` — 开箱即用的知识库模板。

安全：

- 不要把密码、个人数据、案件材料、病历放进会同步到远端的知识库；用本地 `gate:` 档案。
- agent 永不自动 push，发布由人来做。
- verify 失败就停，不要找理由继续。

## License

MIT
