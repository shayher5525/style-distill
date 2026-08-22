# style-distill

Turn "things I have written" into "how to write the next one".

A [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)
that distils a writer's own drafts into an **executable style rule library** — plus a
zero-dependency measurement script that works on Chinese and English prose.

[中文说明见下](#中文)

---

## The problem

Most style guides describe. They say the tone is *measured*, the structure *complete*, the
imagery *well used*. That reads as true and is useless at the keyboard. It cannot tell you how
long a title should be, and it cannot decide whether the sentence you just wrote is yours.

Ask a model to "write in my style" from a guide like that and you get a plausible average of
everyone's writing.

## What this produces instead

```markdown
**R-01-D5-1 | Triple rejected-alternative anaphora**
- Condition: immediately before stating what was actually done
- Action: list exactly three rejected alternatives as a "We could have ..." triplet,
          then open the next paragraph with the action taken
- Form: exactly 3 limbs, one sentence each, ≤10 words each; appears once per piece
- Evidence: A1, A2, A3, A4 (4 samples) | Grade: firm rule
- Boundary: one occurrence per piece — a second dilutes it
- Counter-example: searched A1–A4, none found
```

Seven parts, all required. The action line starts with a verb and never ends on an adjective.
The form line carries numbers. The grade is set by the sample count and cannot be promoted by
hand. And every rule must survive a three-question **transfer test** before it ships.

## Three ideas doing the work

**1. Verify authorship before measuring anything.** Every sample is `self`, `<named person>`,
or `unverified` — and the default is `unverified`. Only `self` samples feed the statistics.

> In one real deployment, 7 of 30 samples in a style guide turned out to have been written by
> someone else. They were accepted because they sat in a folder named after the author and
> because they "read like" their work. One rule derived from that set was *use the second
> person "you" more often* — the author's own drafts contained the word **zero** times across
> five pieces. The guide was confidently teaching the inverse of the truth, and nothing in the
> process would ever have caught it.

**2. Authorship purity beats publication status.** A published piece often carries other
people's edits. If a draft went out at 61 sentences and came back with 55 changed, the
published version records the *editor's* style. The author's own pre-review version is the
better evidence, even though it is the less finished document.

**3. Every rule must transfer.** Swap the subject; if the rule collapses, it was content, not
style. "Opens by describing the May breeze" fails in December. "Open on a concrete situation
already in progress, not on a thesis" survives — and that is the rule worth writing down.

## Installation

This repository **is** the skill: `SKILL.md` sits at the root, with `scripts/` and `examples/`
alongside it. Install it by placing the whole directory into a skills folder — copying
`SKILL.md` on its own will break the script path it refers to.

The directory name must match the `name` field in the frontmatter: **`style-distill`**.

### Claude Code — personal skill (available in every project)

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.claude/skills/style-distill
```

### Claude Code — project skill (checked in, shared with a team)

From the root of the project that will use it:

```bash
git clone https://github.com/shayher5525/style-distill.git .claude/skills/style-distill
rm -rf .claude/skills/style-distill/.git    # so it commits as files, not a nested repo
```

Commit `.claude/skills/style-distill/` and everyone on the project gets the skill.
To track upstream updates instead, add it as a submodule rather than deleting `.git`.

### Codex CLI

Same layout, different directory. Personal:

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.codex/skills/style-distill
```

Per project:

```bash
git clone https://github.com/shayher5525/style-distill.git .codex/skills/style-distill
rm -rf .codex/skills/style-distill/.git
```

Codex invokes skills with `$name` rather than `/name`:

```text
Use $style-distill on the drafts in ./posts
```

The repository ships `agents/openai.yaml`, which gives Codex a display name, a one-line
description, and a default prompt for the skill's entry in its interface. Nothing else is
required; if the file is absent Codex still loads the skill from `SKILL.md`.

### workbuddy

WorkBuddy reads skills from `~/.workbuddy/skills/<name>/` globally, or
`.workbuddy/skills/<name>/` per project. Same `SKILL.md`, and **bundled scripts and reference
files are supported** — installed WorkBuddy skills ship `scripts/*.py`, `references/*.md`,
and `index.js` alongside their `SKILL.md`.

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.workbuddy/skills/style-distill
rm -rf ~/.workbuddy/skills/style-distill/.git
```

WorkBuddy also imports a zip whose top-level entry is the skill directory:

```bash
cd ~/Projects && zip -r style-distill.zip style-distill -x '*/.git/*'
```

The repository ships an optional `workbuddy.json` giving WorkBuddy a bilingual display name
and description for the skill's entry in its interface. It is not required — installed skills
without it load fine. (`_skillhub_meta.json`, if you see one, is written by WorkBuddy's
marketplace installer; do not author it by hand.)

> **Verify in the app, not the CLI.** Skills are a WorkBuddy desktop-app feature. The bundled
> `codebuddy` CLI reports no skills at all in `--print` mode, even for skills the app has
> installed, so it cannot be used to confirm an install. Open WorkBuddy and check its skills
> list.

### Agent compatibility

| | Skill directory | Invocation | Bundled script | Status |
|---|---|---|---|---|
| **Claude Code** | `~/.claude/skills/` or `.claude/skills/` | `/style-distill` | runs | full |
| **Codex CLI** | `~/.codex/skills/` or `.codex/skills/` | `$style-distill` | runs | full |
| **WorkBuddy** | `~/.workbuddy/skills/` or `.workbuddy/skills/` | by description (desktop app) | runs | full — verify in the app, not the CLI |
| **Other agents** | any dir the agent reads | by description | depends | degraded mode available |

All three read the same `SKILL.md` frontmatter (`name`, `description`), so no per-agent edit
of the skill body is needed. Only the install path and the invocation prefix differ.

### Verify it loaded

In Claude Code type `/`, in Codex type `$`, and look for `style-distill` in the list. Both
pick up a newly added skill without a restart in recent versions; if it does not appear, start
a new session. Every agent will also invoke it on its own when a request matches the
description, for example:

```text
Distil my writing style from the drafts in ./posts
```

### Prefer the Chinese version of the skill

The English `SKILL.md` is canonical; `i18n/SKILL.zh.md` is a full translation. To have the
agent read Chinese instead:

```bash
cd ~/.claude/skills/style-distill && cp SKILL.md i18n/SKILL.en.md && cp i18n/SKILL.zh.md SKILL.md
```

### Script only, no agent

The measurement script is useful on its own and needs nothing installed:

```bash
python3 scripts/style_stats.py path/to/corpus --compare   # find which metrics are stable
python3 scripts/style_stats.py path/to/corpus --top 20    # full per-sample report
python3 scripts/style_stats.py path/to/corpus --json      # machine-readable
```

Python 3.8+, standard library only. `jieba` is used for Chinese word segmentation if it is
already installed, and a CJK n-gram fallback runs when it is not.

Start with [`examples/worked-example.md`](examples/worked-example.md) — a complete pass over
four sample pieces, where every number is real script output, including one rule being
rejected by the transfer test.

## What the script measures

Read-only, standard library only, no network. Chinese and English, detected per document.

Sentence-length distribution (median / mean / p90 / max, short-mid-long bands) · paragraph
and heading inventory with lengths · bold count and density · punctuation frequencies ·
anaphora groups and balanced-clause pairs · content-word frequency and collocations ·
opening and closing sentences.

Chinese uses `jieba` when it is installed and falls back to CJK n-grams with
substring-coverage de-duplication, so `ABC` does not also report `AB` and `BC`. English uses
word tokenisation with stopword-boundary filtering on collocations.

## Repository layout

```
SKILL.md                  the skill (English, canonical)
i18n/SKILL.zh.md          full Chinese translation
scripts/style_stats.py    measurement script, zero dependencies
agents/openai.yaml        optional Codex interface metadata
workbuddy.json            optional WorkBuddy interface metadata
examples/corpus/          four synthetic samples in one invented voice
examples/worked-example.md a complete pass with real output
```

## What this is not

Not a style-transfer tool — it produces rules, not rewritten text. Not an authorship
detector — it explicitly refuses to infer authorship from style, which is the entire point of
the first constraint. Not for imitating other people. Not a single-item operation: grading
needs three or more samples, so it runs as a batch.

## Limitations

The dimension set and thresholds (≥3 samples for a firm rule; the short/long sentence bands)
were validated on one author's corpus of roughly twenty pieces, predominantly Chinese. They
are a starting point, not a calibrated instrument. Expect to adjust for other languages, much
longer forms, or a different genre mix — and say so in the guide when you do.

## Licence

MIT. See [LICENSE](LICENSE).

---

<a name="中文"></a>

# style-distill（中文）

把「我写过的东西」变成「下次怎么写」。

一个 [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)，
把本人执笔的稿件蒸馏成**可执行的文风规则库**；配套一个零依赖的量化脚本，中英文都能跑。

## 要解决的问题

多数文风指南给的是**描述**——「语气庄重」「结构完整」「善用意象」。这类话读着对，写作时用不上：
它既不能告诉你标题该几个字，也无法判断你刚写的一句话算不算自己的风格。

拿这种指南让模型「按我的风格写」，得到的是所有人写法的平均值。

## 它产出什么

每条规则七栏齐全：**条件 / 动作 / 形态 / 依据 / 等级 / 边界 / 反例**。
动作栏必须动词开头、不许形容词收尾；形态栏尽量带数字；等级由样本篇数决定，**不许手动上调**；
每条规则必须先通过**迁移测试三问**才准落库。

## 三条核心机制

**① 先核作者，再谈统计。** 每篇样本只有三种取值：`本人` / `具体姓名` / `未确认`，**默认是「未确认」**。
只有 `本人` 的样本参与词频与句法统计。

> 真实案例：某次核查发现，一份文风指南的 30 条样本里有 7 条其实出自他人之手。
> 它们被接受，只因为躺在以作者命名的目录里，而且「读着像」。
> 据此抽出的一条规则是「多用第二人称『你』」——而作者本人五篇执笔稿里，「你」出现 **0 次**。
> 指南一直在自信地教一个与事实完全相反的写法，而整个流程里没有任何环节会发现这一点。

**② 执笔纯度高于发布状态。** 发布稿常含他人改写。一篇送审 61 句、回来改了 55 句的稿子，
发布版记录的是**编辑**的风格。作者送审前的版本虽然不那么「完成」，却是更好的证据。

**③ 规则必须可迁移。** 换个题材，规则塌了，说明那是内容不是文风。
「开头写五月的微风」换到冬天就废；「开头用一个正在进行的具体情境，而不是一句论点」活得下来——
后者才值得写进指南。

## 安装

**这个仓库本身就是技能**：`SKILL.md` 在根目录，`scripts/` 与 `examples/` 与它并列。
安装时要把**整个目录**放进技能目录——只复制 `SKILL.md` 会让它引用的脚本路径失效。

目录名必须与 frontmatter 里的 `name` 一致：**`style-distill`**。

### Claude Code · 个人技能（所有项目可用）

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.claude/skills/style-distill
```

### Claude Code · 项目技能（随项目提交，团队共用）

在要使用它的项目根目录下：

```bash
git clone https://github.com/shayher5525/style-distill.git .claude/skills/style-distill
rm -rf .claude/skills/style-distill/.git    # 去掉嵌套仓库，让它作为普通文件提交
```

把 `.claude/skills/style-distill/` 提交进去，项目里每个人就都有了。
若想持续跟进上游更新，就别删 `.git`，改用 submodule。

### Codex CLI

结构相同，目录不同。个人级：

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.codex/skills/style-distill
```

项目级：

```bash
git clone https://github.com/shayher5525/style-distill.git .codex/skills/style-distill
rm -rf .codex/skills/style-distill/.git
```

Codex 的调用前缀是 `$` 而不是 `/`：

```text
用 $style-distill 蒸馏 ./posts 里我写的稿子
```

仓库带了 `agents/openai.yaml`，给 Codex 提供技能在界面里的显示名、一句话说明和默认提示词。
这个文件不是必需的——没有它，Codex 仍会从 `SKILL.md` 正常加载技能。

### workbuddy

WorkBuddy 全局技能在 `~/.workbuddy/skills/<名称>/`，项目级在 `.workbuddy/skills/<名称>/`。
`SKILL.md` 格式相同，且**支持内置脚本与参考文件**——已安装的 WorkBuddy 技能里带着
`scripts/*.py`、`references/*.md`、`index.js`。

```bash
git clone https://github.com/shayher5525/style-distill.git ~/.workbuddy/skills/style-distill
rm -rf ~/.workbuddy/skills/style-distill/.git
```

也支持 zip 导入，zip 顶层就是技能目录：

```bash
cd ~/Projects && zip -r style-distill.zip style-distill -x '*/.git/*'
```

仓库带了可选的 `workbuddy.json`，为 WorkBuddy 界面提供双语显示名与说明。它不是必需的——
没有它的技能照样加载。（若看到 `_skillhub_meta.json`，那是 WorkBuddy 市场安装器写的，不要手写。）

> **在应用里验证，别用 CLI。** 技能是 WorkBuddy 桌面应用的功能。随附的 `codebuddy` CLI 在
> `--print` 模式下**一个技能都不报**，连应用自己装的技能也不报，因此不能用它确认安装结果。
> 打开 WorkBuddy 看它的技能列表。

### 各 agent 适用性

| | 技能目录 | 调用方式 | 内置脚本 | 状态 |
|---|---|---|---|---|
| **Claude Code** | `~/.claude/skills/` 或 `.claude/skills/` | `/style-distill` | 可执行 | 完整 |
| **Codex CLI** | `~/.codex/skills/` 或 `.codex/skills/` | `$style-distill` | 可执行 | 完整 |
| **WorkBuddy** | `~/.workbuddy/skills/` 或 `.workbuddy/skills/` | 按 description 触发（桌面应用） | 可执行 | 完整——在应用里验证，CLI 验不了 |
| **其他 agent** | 该 agent 读取的任意目录 | 按 description 触发 | 视情况 | 有降级模式 |

三者读的是同一份 `SKILL.md` frontmatter（`name`、`description`），
**技能正文不需要按 agent 改**，差别只在安装路径和调用前缀。

### 确认已加载

Claude Code 里输入 `/`，Codex 里输入 `$`，列表中应出现 `style-distill`。两者的较新版本
都会即时识别新加入的技能，不必重启；没出现就新开一个会话。各 agent 也都会在请求与
description 匹配时自动触发，例如：

```text
把 ./posts 里我写的稿子蒸馏成文风规则
```

### 想让技能用中文

英文 `SKILL.md` 是正本，`i18n/SKILL.zh.md` 是全文翻译。要让 agent 读中文版：

```bash
cd ~/.claude/skills/style-distill && cp SKILL.md i18n/SKILL.en.md && cp i18n/SKILL.zh.md SKILL.md
```

### 只用脚本，不装技能

量化脚本可以独立使用，什么都不用装：

```bash
python3 scripts/style_stats.py 语料目录 --compare   # 看哪些指标稳定
python3 scripts/style_stats.py 语料目录 --top 20    # 逐篇完整报告
python3 scripts/style_stats.py 语料目录 --json      # 供程序解析
```

Python 3.8+，纯标准库。装了 `jieba` 就用它做中文分词，没装则走 CJK n-gram 回退。

建议从 [`examples/worked-example.md`](examples/worked-example.md) 读起：四篇样本的完整走查，
其中每个数字都是脚本真实输出，也包括**一条规则被迁移测试否掉**的过程。

## 脚本测什么

只读、纯标准库、不联网，按文档自动识别中英文。

句长分布（中位／均值／P90／最长，长短句分档）· 段落与标题清单及字数 · 加粗数与千字密度 ·
标点频次 · 排比（同头句）与对偶候选 · 高频实词与搭配 · 首尾句。

中文有 `jieba` 就用词级切分，没有则走 CJK n-gram 并做覆盖去重——不会把「人工智能」拆成
「人工」「工智」「智能」各报一遍。英文走词级切分，搭配统计做停用词边界过滤。

## 局限

十四维与阈值（≥3 篇出硬规则、长短句分档）是在一位作者、约二十篇、以中文为主的语料上验证的，
是起点不是标定好的仪器。换语言、换长得多的文体、换体裁构成都可能要调——**调了就在指南里写明**。

## 许可

MIT。
