# KB Flywheel

（本skill主要为在你有多个AI工具的情况下，统一你的提示词和知识库，减少上下文，且根据你的任务自动迭代知识库和提示词以适配你的使用习惯。让你能在换AI工具的时候，不用再每次都说一遍提示词）

**多AI使用统一提示词可迭代版本** — 给 AI agent 一套它会真正去读、并且会自我迭代的知识库：任务前强制预检（读没读得到证明），任务后把经验凝练成规则，攒够两次独立任务才允许写回，全程有备份可回滚。

[![GitHub Release](https://img.shields.io/badge/download-v0.1.0%20zip-green)](https://github.com/xuan198000/kb-flywheel/releases/latest)

## 为什么做这个

大多数人做"自我进化 agent"，是让 AI 随便往记忆里写东西。结果两种翻车：**上下文坍缩**（规则被压来压去，红线压没了）和**规则污染**（一次偶然成功被当永久规则）。这个 skill 加三道闸：

- **读得到证明**：动手前 check → mark → verify，verify 不过不许开工。
- **证据门**：同一个方法要在 ≥2 次独立任务里复现，才准写回。
- **只追加 + 备份 + CHANGELOG**：绝不原地重写，随时可回滚。

触发词表从 GLOBAL.md 运行时解析，改表就能换路由，不用动脚本。换 AI 工具只要带着这个知识库走，提示词不用重讲一遍。

## 下载安装（不用 npx，直接下压缩包）

### 方式一：下载压缩包（推荐，最稳）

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

### 方式二：一行命令（ skills.sh 收录后可用）

```bash
npx skills add xuan198000/kb-flywheel
```

> 注：skills.sh 靠有人装过才收录，刚发布时可能 404，用方式一即可，效果完全一样。

## 快速开始

```bash
# 1. 生成一个知识库骨架（只需一次）
python scripts/init_kb.py ./knowledge-base --title "My KB"

# 2. 告诉 skill 知识库在哪
export KB_ROOT=./knowledge-base

# 3. 每个任务开始前
python scripts/kb_preflight.py check --question "用户的完整问题"
python scripts/kb_preflight.py mark "<绝对路径>" "<绝对路径>"
python scripts/kb_preflight.py verify        # 必须输出 PASS

# 4. 任务结束后立刻
python scripts/kb_reflect.py --task "..." --outcome "..." --method "这次学到什么"

# 5. 同一方法复现两次、你确认后
python scripts/kb_apply.py "<proposal.md>" --confirm
```

## 配置

| 配置 | 方式 | 默认 |
|---|---|---|
| 知识库位置 | `KB_ROOT` 环境变量或 `--kb-root` | `./knowledge-base` |
| 路由规则 | GLOBAL.md 里的 `触发词索引` 表 | 运行时解析 |
| 敏感档案 | 任意 `.md` 加 `gate: 文件A|文件B` frontmatter | 命中才读 |
| 证据门阈值 | `kb_reflect.py` / `kb_apply.py` 里的 `EVIDENCE_THRESHOLD` | `2` |

## 目录结构

```
<KB_ROOT>/
├── AGENTS.md
└── 00-AI提示词中枢/
    ├── GLOBAL.md
    ├── CHANGELOG.md
    └── 分类提示词/C*.md
```

## 文件说明

- `SKILL.md` — agent 读的触发条件、工作流、红线。
- `scripts/kb_preflight.py` — check / mark / verify。
- `scripts/kb_reflect.py` — 复盘提案 + 证据计数。
- `scripts/kb_apply.py` — 门禁写回 + 备份。
- `scripts/init_kb.py` — 一键搭知识库骨架。
- `references/design-principles.md` — 闭环 6 问、渐进披露、失败模式。
- `references/distillation-rules.md` — 什么该沉淀成规则。
- `assets/kb-template/` — 开箱即用的知识库模板。

## 安全

- 不要把密码、个人数据、案件材料、病历放进会同步到远端的知识库；用本地 `gate:` 档案。
- agent 永不自动 push，发布由人来做。
- verify 失败就停，不要找理由继续。

## License

MIT
