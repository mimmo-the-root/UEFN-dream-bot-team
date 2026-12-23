<!-- i18n: lang=zh-Hans source=docs/manual/how-the-kit-thinks.md reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>机器翻译，欢迎修正。英文原文（源版本 1.124.139）。</em></p>

# How the kit thinks

**Do not make the question better. Make the place around it better.**

![Tell it your dream](images/01-tell-it-your-dream.png)

*Hacking*, in its first and best meaning, is making a system better, again and again, until it is quietly perfect. You find the small clever change that makes a whole family of problems disappear. Dream Bot Team is that, aimed at one question:

**How can an AI build a real Fortnite map, and be trusted with it?**

This page is the whole answer. You can read it in five minutes.

---

## 1. Four steps, from a wish to a workshop that learns

Most "self-driving" AI setups hide a secret: **you are the loop.** It writes, you read. It says "done", you check. It breaks something, you explain. Then you type again.

The kit moves that work, step by step, from you to the system. There are four steps, and each one exists because the one before it breaks in a predictable way.

| Step | What it gives | What breaks, so you need the next step |
|---|---|---|
| 1. Prompt | One try: you ask, it answers. You are the whole program | You are the bottleneck: you read, you check, you explain |
| 2. Loop | Try, check, retry. A test that can fail, written before the work; and feedback that says "I expected this, I saw that, this was already tried" | Every check is right, but the helper has nowhere safe to work and nothing to remember |
| 3. Harness | The system around the helper. **Hands** (every editor tool), **memory** (plan, notes and decisions are files, plus a **second brain**: one wiki shared by every project, with what worked, the lessons and the kit's own knowledge), **walls** (limits that hold even when the helper is wrong), **shape** (the work as a path with pieces side by side) and **gates** (passed work is frozen; you step in only where undo is impossible) | The same mistake comes back next week |
| 4. It learns | A mistake becomes a rule, on the right step. What worked is written once in the second brain. The same mistake never comes back | Nothing: this is the step that keeps the other three honest |

Underneath, a person quietly does three jobs that the system should do: *give it a place to work* (the harness), *tell it if it was right* (the loop) and *decide what happens next* (the graph). In the picture the third step holds the place to work and what comes next.

A wish is "please do not touch that file". A **wall** is a permission the helper does not have. We build walls.

The check is the strongest idea in the Loop step. Rank every proof by how hard it is to fake: a build that passes and a value read back from the editor are strong; "I am confident" is the weakest. And a check that already passes before the work proves nothing: you must see it fail once. If you cannot say what "green" means, writing that down *is* the spec.

![Four steps to magic](images/06-four-steps-to-magic.png)

### Where Dream Bot Team stands, honestly

- **1. Prompt:** where every map starts, never where it stops. `/spec` turns a plain wish into a spec, and nothing after that depends on you typing again.
- **2. Loop:** strong on checks (build, read-back from the editor, scans, two reviewers). Growing on feedback: a failure should say what was expected, what was seen and what was already tried, and the same failure twice means stop and ask you. Both reviewers read `REVIEW.md` when the project has one, and `tools/learn_from_runs.py` (in the kit's own repository) drafts proposals from failures that repeat, without changing any rule.
- **3. Harness:** strong. Every editor tool is mapped; the plan, notes and decisions are files; nothing is ever deleted; a mailbox separates the planner from the worker; the path from idea to delivery is already a graph with one human gate. Next: more work side by side, and gates sized by the price of undo (see below).
- **4. It learns:** lessons are proposed, approved by you and kept. Next: each lesson says which step it fixes.

**A new question changes one try. A better workshop changes every try.**

---

## 2. Where it comes from: the Lean UX startup loop

Startups have a problem we know well: nobody knows yet what people really want. Over the years four ideas were stacked on top of each other to deal with that. Each one answers one question, and together they form a loop.

- **Understand (Design Thinking).** Start from a real person and a real pain, before any solution. Ask, watch, write down what hurts. *Who is it for? What bothers them?*
- **Try small (Lean UX and Lean Startup).** Treat every idea as a guess. Build the smallest thing that can prove it right or wrong (the *minimum viable product*, the MVP), put it in front of real people and look at what they do, not at what they say. Eric Ries called it *build, measure, learn*; Jeff Gothelf and Josh Seiden call it *think, make, check*. If the answer is "no", change direction (a *pivot*) instead of defending the idea.
- **Short steps (Agile).** Work in short rounds, so something usable always exists and each round is a little better than the last.
- **Grow (Growth hacking).** When it works, watch how people find it, try it, come back, support it and tell their friends (the "pirate metrics", AARRR), and improve those numbers one at a time.

![The loop we borrowed](images/11-the-loop-we-borrowed.png)

That is the loop. It is not a straight line: it goes around again, every time with something learned.

### What we did with it

We did not copy a method. For four months we read, studied and compared other projects and methods, tried the ideas on real maps, measured what happened, threw away what did not work and adapted what did. Many pieces come from other people's good work; where we adapted something directly, the third-party notices say so. What is ours is the adaptation: the loop above, rebuilt for one very specific job, **building a Fortnite map with AI and being able to trust it**. Every step of the loop has a tool, a check and a place where you say yes. As far as we know, nothing else puts the whole loop in one place for UEFN maps.

---

## 3. What the kit gives you, from the idea to the MVP and beyond

![What the kit gives you](images/12-from-idea-to-mvp-and-beyond.png)

| Stage | What the kit does | What you do |
|---|---|---|
| **1. Idea** (understand) | `/spec` proposes three ideas (or starts from yours), scores them, asks the minimum, writes the loop of the game in five lines and the measurable criteria. Genre lessons from earlier maps, and your second brain if you keep one, shape the questions. | Choose the idea, confirm the genre, one approval |
| **2. Plan** (try small, on paper) | `/game-plan` writes the principles and the plan, `/task-list` cuts it into small tasks that each carry a check, `/consistency` finds contradictions before any code exists. | One approval |
| **3. Build** (try small, for real) | One helper writes the code, two try to break it. Every editor tool is mapped and the recipes were proven on a live editor of an earlier UEFN; none is yet proven on the current build, so they are replayed here. `/environment` builds the scenery and lists what only a person can do. | Link the few things the tools cannot reach |
| **4. Play: the MVP** (check) | `/demo` runs the whole path on a pilot game. The playtest checklist comes from your own spec, with a "Break the game" part (nobody in the round, a player who leaves, a tie, the last second). `/delivery` is the last gate. | Play one round, say what you saw, tick the gate yourself |
| **5. Improve** (short steps, again and again) | `/audit` fixes small bugs alone and brings you the serious ones. The Score page compares the game with its own plan and ends in one honest number, Readiness. `/kit-doctor` checks the five needs of the project. Every mistake becomes a lesson you approve, and what worked goes into the second brain. | Decide on the serious findings, approve the lessons |
| **6. Grow** | Skills for what comes after launch: analytics, retention and game design, competitors, titles and descriptions, thumbnails, update notes, trailers, a launch plan. The Stats page reads public data once the map is published. A Fab mode checks and documents products you sell. | Publish, and decide what to change next |

Steps 1 to 4 are the way to the MVP. Steps 5 and 6 are the loop going around again, as many times as the game deserves.

> **This is the first milestone, not the end.** Today the kit takes an idea to a playable MVP and gives you what you need to keep improving it. We do not stop here: every map teaches the kit something, every release says what was really run on a live editor and what was only checked offline, and we keep improving it.

---
## 4. 整个想法用一幅图展示

1. **你**带来你的梦想、你的选择，以及只有一个人才能做的事。
2. **计划**先写下来，说明“完成”是什么意思。
3. **35 名助手组成的团队**各自完成一项工作。
4. **编辑器**是每个工具都在这里被认识、每个技巧都在这里真正试过的地方。
5. **证明**来自编辑器：构建、读回、检查、游玩。
6. **你的同意**：只有你勾选这个框。
7. **教训**会留给下一张地图，下一张计划从它们开始。

用一句话说：**你说出“完成”是什么意思，团队去构建，编辑器证明，你说同意，工具包会记住。**

![认识你的梦想团队](images/02-meet-your-dream-team.png)

---

## 5. 各种选择，以及为什么每个选择都很简单

下面每个选择都会消除一个问题，而不只是管理它。

### 必须展示“完成”，不能只说

助手可以说“完成了”但仍然错。所以在编辑器本身显示之前，什么都不算完成：代码能构建，数值会被读回，检查发现没有问题。团队提议。编辑器决定。

![完成不等于证明](images/08-done-is-not-proof.png)

### 构建的人不检查

写工作的助手不会审查它。另外两个人会努力找出它的问题。检查是诚实地尝试破坏工作，而不是一次友好的再看。

### 你只在重要之处保持主导

这道门取决于**能否撤销的代价**，而不取决于助手感觉有多确定。读取是免费的。更改会展示给你。发布需要你的同意。删除永远不会发生：东西会被放进一个安全文件夹，你来决定。这张表是规则：

| 撤销代价 | 发布条件 | 证明 |
|---|---|---|
| 只需点击 | 绿色检查足够 | 接受通过，并读取已更改的文件 |
| 需要清理 | 绿色检查加上追踪和第二意见 | 预期 / 实际看到 / 死胡同，固定制品哈希，独立审查者通过 |
| 无法撤销（发布、删除、发送、金钱） | 仅所有者决定 | 在 DECISIONS.md 或 relay outbox 中记录明确的同意 |

你是系统中最慢且最有价值的部分，所以我们只把你放在错误无法被撤回的地方。

![你保持主导](images/09-you-stay-in-charge.png)

### 一切都是文件

计划、笔记、清单、决定都是纯文本文件。你可以打开每一个。不存在隐藏的记忆，没有什么重要东西只存在于聊天中。团队知道的，你都可以读。你勾选的，团队都会读。

![一切都是文件](images/07-everything-is-a-file.png)

### 两个地点之间有一个邮箱

计划者可以放在很远的地方。工作者坐在编辑器旁边。他们之间的是一个文件夹，就像一个邮箱：一侧放一封信，另一侧回复。它是在网络、笔记本电脑和手机之间最简单的可行方式。

![两个世界之间的邮箱](images/10-a-mailbox-between-two-worlds.png)

### 同一个错误不会出现两次

当出错时，工具包会提出一条教训。你批准它。默认情况下它是私有的。更正后的答案对一次运行有帮助。更正后的系统对每一次运行都有帮助。

![它会与你一起成长](images/05-it-grows-with-you.png)

### 第二个大脑：工具包保存所知之处的地方

每一次新的对话都从空白开始。工具包的答案是一个**第二个大脑**：一个纯文本文件夹，位于任何项目之外，助手读取它也会写进去。下一次会话、下一张地图，都从上一次停止的地方开始。

![第二个大脑](images/13-the-second-brain.png)

它保存什么有效（Verse 中的一个拾取物、一个回合计时器、一个分数面板），什么无效（作为反证保留），每张地图的教训，以及**工具包自身的知识**，因此第二个大脑 Cod 读取时已经知道工具包如何工作。一个钩子会在会话开始时把短缓存 `wiki/hot.md` 放在助手面前，它们按固定顺序（hot、index、topic、page）阅读，并且不会为了普通的编码问题而读取，那些不消耗 token 的普通脚本会检查每一页：破坏的链接、摄取后被编辑过的来源，以及每一个引用主张都必须逐字存在于其来源中。这些检查证明一页复制了其来源，而不是来源本身是正确的，因此分歧会被写下来，而不是被抹平。直到你给它一个文件夹，它都是关闭的，工具包没有它也能工作。完整故事包括打开它的五个步骤和免费检查，见 [第二个大脑](ch:the-second-brain)。

### 屏幕是活的

一张静止的屏幕无法告诉你系统是否工作或卡住。所以屏幕会*脉动*。每个助手在工作时亮起来，箭头呼吸，完成的步骤会自己变绿。你相信你能看见的活着的东西。脉动便宜且温和：对于任何要求更少运动的人，所有移动的东西都会停止，只剩光，表头中的开关会恢复运动。

![会呼吸的系统](images/03-a-system-that-breathes.png)

---

## 6. 我们的工作方式

我们不会写一份巨大的计划并构建数月。我们在真实地图上进行短循环，让地图教导工具包。

1. **在真实地图上运行。** 农场地图是我们的实验。
2. **观察哪里会疼。** 如果所有者无法告诉自己如何玩，游戏就有缺陷。如果所有者读到一个他不理解的词，工具包就有缺陷。
3. **修复工坊，而不是症状。** 修复会成为一条规则、一项检查或一条教训，因此不会再次出现。
4. **保持小。** 不再证明自己的东西就会被移除。最好的工坊是那个用最少的东西弥合你所想与已证明之间的差距的工坊。

这是*精益*，层次更高。Lean Startup 在**产品**上构建、测量和学习。在这里，同样的循环在**构建产品的工厂**上运行：每张地图都是对工坊的一次实验。我们从丰田那条线上保留了在第一个缺陷处停止并内建质量的习惯，而不是在最后检查。我们从黑客世界保留了那种品味：一个好的修复应该小、清晰，并能杀掉一整类问题。

演示是最小的诚实证明：一次干净的运行，穿过每个阶段，没有任何东西留给你修复。

---

### 无法查看的检查不算通过

工具包的每道门、每项分数和每次审查在“通过”和“失败”旁边都有第三个答案：**未评估**。这意味着检查无法运行（没有扫描、没有输入、没有东西衡量它），并且它比通过计入更多，因为没有被任何人看过的部分还没有被证明是好的。跳过的步骤会在输出中说明，缺失的值永远不会变成那个舒适的值，工具包无法引用的主张会被写成缺口，而不是从记忆中补充。同样的想法也在“完成不等于证明”和“构建，而非游玩”之下。

## 7. 我们是什么，以及我们不是什么

别人把这个想法的一切拿来并深入发展：一个会从真实会话中编写自己的技能的层，一种在简化代理团队之前先测量的方法，一种设计品味的库已转化为技能。很好的工作。我们从中学习了所有这些。

Dream Bot Team 是**整个循环，放在一个地方，人在循环中**：同意完成是什么意思，构建，证明，向你询问，学习。适用于 Fortnite 地图。

我们也诚实地说出限制。它尚不能在一组固定测试上自我评分。学习需要你的批准。一些编辑器设置无法通过工具到达，所以一个人会手动设置它们。每次发布都会说明在真实编辑器上实际运行了什么，以及什么只是在线下检查的。

---

## 8. 接下来去哪里

- **阅读故事：** [宣言](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md)。
- **十分钟尝试：** [快速开始](ch:quick-start)。
- **从想法到可玩游戏：** [逐步演练](ch:from-idea-to-game)。
- **观察它如何工作：** [控制台](ch:the-console)。
- **它如何学习：** [技能与教训](ch:skills-and-lessons)。
- **为什么存在一条规则：** [决策记录](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr)。

**这是第一个里程碑，不是终点。** 工具包会随着每张地图而成长，我们也如此。我们会继续改进它。

这个目标从来都不是一个不需要你的系统。它是一个只在正确的地方需要你一次的系统。

*模型带来智能。工坊带来结构。它们一起构建你可以信任的地图。*
