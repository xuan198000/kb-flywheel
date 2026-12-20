# KB Flywheel

（本skill主要为在你有多个AI工具的情况下，统一你的提示词和知识库，减少上下文，且根据你的任务自动迭代知识库和提示词以适配你的使用习惯。让你能在换AI工具的时候，不用再每次都说一遍提示词）

**多AI使用统一提示词可迭代版本** — 给 AI agent 一套它会真正去读、并且会自我迭代的知识库：任务前强制预检（读没读得到证明），任务后把经验凝练成规则，攒够两次独立任务才允许写回，全程有备份可回滚。

[![skills.sh](https://skills.sh/b/xuan198000/kb-flywheel)](https://skills.sh/xuan198000/kb-flywheel)

## 为什么做这个

大多数人做"自我进化 agent"，是让 AI 随便往记忆里写东西。结果两种翻车：**上下文坍缩**（规则被压来压去，红线压没了）和**规则污染**（一次偶然成功被当永久规则）。这个 skill 加三道闸：

- **读得到证明**：动手前 check → mark → verify，verify 不过不许开工。
- **证据门**：同一个方法要在 ≥2 次独立任务里复现，才准写回。
- **只追加 + 备份 + CHANGELOG**：绝不原地重写，随时可回滚。

触发词表从 GLOBAL.md 运行时解析，改表就能换路由，不用动脚本。换 AI 工具只要带着这个知识库走，提示词不用重讲一遍。

## 快捷安装

```bash
npx skills add xuan198000/kb-flywheel
```

Claude Code 插件形式：`claude plugin install kb-flywheel`

手动安装：把整个文件夹复制到 `~/.claude/skills/`

## 快速开始

```bash
python scripts/init_kb.py ./knowledge-base --title "My KB"
export KB_ROOT=./knowledge-base
python scripts/kb_preflight.py check --question "用户的完整问题"
python scripts/kb_preflight.py mark "<绝对路径>" "<绝对路径>"
python scripts/kb_preflight.py verify        # 必须输出 PASS
python scripts/kb_reflect.py --task "..." --outcome "..." --method "这次学到什么"
python scripts/kb_apply.py "<proposal.md>" --confirm
```

## 文件说明

- `SKILL.md` — agent 读的触发条件、工作流、红线
- `scripts/` — preflight / reflect / apply / init_kb 四个脚本
- `references/` — 闭环 6 问、渐进披露、凝练规则
- `assets/kb-template/` — 开箱即用的知识库模板

## 安全

- 不要把密码、个人数据、病历放进会同步到远端的知识库
- agent 永不自动 push，发布由人来做
- verify 失败就停

## License

MIT
