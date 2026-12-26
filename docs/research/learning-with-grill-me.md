# grill-me 与学习效果：mattpocock-skills 打包技能调研

> 研究笔记，2026-12-26。范围：`mattpocock/skills` commit `a496f55`
> 打包的 27 个 skills（见 [plugin.json](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/.claude-plugin/plugin.json)）。
> 状态：只做调研；没有安装新 skill，也没有修改学习流程。

## 摘要

- **有价值，但不应当原样用作课程的主教学法。** 它的强项是做**提取练习、自解释、辩护和迁移**；这些正好是完成一节课之后需要的东西。
- **`grill-me` 原本是为 plan / design 对齐写的，不是为知识学习写的。** 它有三个学习场景下的错位：会给 recommended answer、把事实查找交给 agent、按设计决策树而不是知识前提来组织问题。
- 建议把它改成一种**学习模式**：在明确讲解之后使用；先让学习者回答；不提前给答案；3–5 个问题、5–10 分钟；每个挑战都能回到课程或来源；最后给纠正和反馈，并把结果写回 learning record。
- **用在正确的地方收益最大**：决策密集的课（loops、pstack、archify）和真实方案答辩；不是每节课都做。OTel 前几课的概念地图更适合现有 quiz + 复述。
- **先做小规模试验，不要一次把 27 个 skill 全装进来。** 最小候选是 `grill-me` + `grilling`（后者是前者的底层实现）；`wait-what` 是低成本的补丁。其余 skill 按条件使用。
- 没有发现直接研究 `grill-me` 对学习效果的实验。下面的判断是从它的机制和已有学习科学证据推导出来的，不是对它的效果背书。

## 1. 范围与事实核对

这次调研只覆盖 `mattpocock/skills` 的 **27 个打包 skills**，没有评估其他 skill 仓库。

位置核对：`grill-me` 与 `grilling` 都在 `mattpocock/skills` 的 `productivity/`
目录，和当前课程使用的 `teach` 是同一个包；pstack 的 skill 在另一个仓库
（`cursor/plugins`），不在这次范围内。

我读了：

- `plugin.json` 的 27 个打包条目，以及每个条目的 invocation 类型；
- `grill-me`、`grilling`、`teach`、`wait-what`、`to-questionnaire`、`handoff`、
  `writing-for-agents` 等与学习直接相关的 SKILL.md；
- 该仓库为 `grill-me` 和 `grilling` 写的文档页；
- 其他工程类 skill 的 description 与用途。

“打包”在这里指 `.claude-plugin/plugin.json` 的 `skills` 数组，而不是仓库中
所有带 `SKILL.md` 的目录；`in-progress/` 和其他未打包目录没有纳入。

## 2. `grill-me` 实际上是什么

### 2.1 技能结构

- [`grill-me`](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/grill-me/SKILL.md)
  是 user-invoked 的一行包装：调用 `grilling`。
- [`grilling`](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/grilling/SKILL.md)
  是 model-invoked 的 interview primitive：把主题当作 design tree，按 **frontier**
  一轮一轮提问；每轮先给 questions，再给 recommended answer。
- 它把问题分成 **facts** 和 **decisions**：事实由 agent 查，决定必须由用户做。
- 它不写文件，是 stateless 的；结束时要求用户确认 shared understanding。
- 它的主要用途是“把 plan、decision 或 idea 压到没有未说明的假设”，不是测验知识。

### 2.2 为什么它和学习会错位

`grilling` 为设计对齐做的两个选择，在知识学习里正好反了：

1. **它先给 recommended answer。** 学习者看到推荐答案后，再“同意”只需要识别；
   提取练习需要的是在没有答案的情况下先回想。答案是学习反馈，不能先于作答。
2. **事实是 agent 的活。** 对 plan 对齐来说正确；对学习来说，事实恰恰应该是
   学习者自己提取的目标。agent 可以去核对或补充，但不能替学习者回答。

此外，design tree 的“前提”是决策前提，不等于知识上的 prerequisite；一轮问完
整个 frontier 会造成一次出现太多问题，可能超过 10–15 分钟的课程负荷。
`grill-me` 也不处理间隔复习或保持率：它在“达成共同理解”时结束，而学习关心的是
几天后还能不能提取和迁移。

## 3. 学习科学怎么说

下面的证据支持“主动提取、解释、反馈”这些机制，但**没有直接研究这个 skill**。

| 机制 | 证据 | 对 grill 的启示 |
|---|---|---|
| Retrieval practice / testing effect | Roediger & Karpicke 2006；Rowland 2014 的 meta-analysis | 不先看答案的回忆比重复阅读更能带来长期保持；recall 比 recognition 更有价值。 |
| Self-explanation | Bisra et al. 2018：64 项研究、约 6000 名参与者的 meta-analysis | 让学习者说明“为什么、怎么得出”很重要；grill 的问题要能引发解释，而不只是 yes/no。 |
| Elaborative interrogation | Dunlosky et al. 2013：实践测试、分散练习是高 utility；自解释、elaborative interrogation 等为 moderate utility | “为什么？”和“如果…会怎样？”是有效练习，但效果依赖具体执行。 |
| Feedback | Hattie & Timperley 2007；Rowland 2014 | 作答之后给针对性的纠正和解释；只说对错不够。 |
| Learning vs performance | Soderstrom & Bjork 2015 | 当场答得顺不等于长期学会；练习时可以更难，目标是延迟迁移。 |
| Explicit instruction / worked examples | Kirschner, Sweller & Clark 2006；Sweller & Cooper 1985 | 初学者不能靠纯提问获得新知识；先讲解、示例，再 grill。 |
| Productive failure | Kapur 2008 | 先尝试再讲解可能有效，但有设计条件，不是“把问题丢给学习者”就自动成立。 |
| LLM Socratic conversation | 一项 2025 年前后的 LLM Socratic conversational agent 研究（94 名大学生）报告了成绩和反思上的正向结果 | 方向有希望，但单研究、特定设计，不能直接等同于 `grill-me` 的效果。 |

来源见文末。要点是：**grill 有潜力，不在于“多问”，而在于它能否逼出生成性回答、
得到准确反馈、并让学习者知道下一次怎样改。** 问得多、问得快、乱问，反而可能
增加 extraneous load。

## 4. 什么场景适合

### 4.1 适合

- **学完之后的提取与辩护**：合上 lesson，要求学习者先复述“这节课的逻辑”，
  再回答 3–5 个 why / what-if / compare 问题。
- **决策密集的课**：能给一个方案并说明取舍时，design tree 才有意义。例如：
  - Archify：为什么选这个 diagram type？什么情况下应该拒绝画图？
  - loops：一个 org graph / work graph 的 edge 应该声明还是交给模型？
  - pstack：这个承诺该用 model checker、verifier、proof，还是 generated-input testing？
- **真实工作任务的预演**：拿自己的工作提案，先用 grill 压一遍，再交给同事或评审。
- **检验“我是不是以为自己懂了”**：学习者给出信心评级，再被要求解释/预测/
  找反例；grill 可以帮助暴露“会认不会用”的 fluency。
- **间隔复习**：在下一节课开始时，用 5 分钟 grill 上一节课；这同时实现 spacing
  和 retrieval，而不是占用新知识的讲解时间。

### 4.2 不适合或需要避免

- **第一次接触**：还没有可提取的 schema 时，纯提问会让学习者卡住；先讲、先给
  worked example。`grill-me` 不是 `teach` 的替代品。
- **纯事实性内容**：例如“六层是哪六层？”这类问题用 quiz 或 recall 更直接；
  把每个事实都包装成 design question 会显得做作。
- **不可 grill 的问题**：需要新数据、实验、原型或别人脑中的信息时，先停，
  用 `prototype`、`research`、`to-questionnaire` 等；不要靠问话来猜事实。
  `grill-me` 自己的文档也明确区分了 grillable 和 ungrillable。
- **每节课都做**：10–15 分钟的课程加一轮高强度访谈很容易过量；一天同一门课
  最多一个短 grill，或把 grill 放到下一节开头。
- **学习者被动点头**：`grill-me` 的文档已经指出，连续回答 “agreed” 会产出
  一个“学习者没有真正参与”的方案。要要求学习者给出理由、例子或反例。
- **没有 ground truth 的自由发挥**：LLM 可能生成错误的挑战或“标准答案”。
  问题要能回到 lesson 原文、官方来源或当前课程已给的证据；不能回到来源的，
  明确标注为推测。
- **没有记录的孤立对话**：`grill-me` 不写文件；结果要由 study 流程写下来，否则
  换设备/换代理就丢。

## 5. 四条 track 的适配度

| Track | 适配度 | 更适合的 grill 主题 |
|---|---|---|
| loops | 高 | 给一个真实的 SDLC 流程，辩护 org graph / work graph 的边、幂等与失败分支。 |
| pstack | 高 | 给定一个性质和代码边界，辩护工具选择、model / bound、何时拒绝 formal。 |
| archify | 中高 | 给定一个架构问题，辩护 diagram type、source / evidence 边界和拒绝场景。 |
| otel | 中 | 前几课的地图层用 quiz / recall；后面的 ownership、Collector 拓扑、采样和 rollout proposal 适合 grill。 |

判断标准不是 track 的主题，而是这一课是否让学习者**做出取舍并说明理由**。

## 6. 建议的学习用法（尚未实现）

### 6.1 一个短的学习 grill

1. 前提：这节课已经用 `teach` 讲过，现有 quiz 也做过；或者这是下一节开头的
   间隔复习。
2. 先做 1 分钟无笔记复述：不看 lesson，说出本课的 one takeaway 和一个例子。
3. 只问 3–5 个问题：从“是什么、为什么”到“换一个场景/找反例”，最后一个
   必须迁移到没在 lesson 里出现过的场景。
4. 学习者答完之前**不要显示 recommended answer**。答错时先给一个 hint，
   再给纠正和依据。
5. 60–90 秒 debrief：两个站得住的地方、一个薄弱点、下一次复习的动作。
6. 把结果写入 overlay 的 learning record 或 session 的 note。

### 6.2 给 agent 的提示骨架

如果后续采纳，建议用 `grilling` 作为 interview primitive，但显式覆盖它的默认
行为，而不是直接叫 `grill-me`：

```text
Use the grilling skill as the interview primitive, but treat this as a
learning check, not a plan review.

- Subject: the learner's understanding of <one lesson outcome>.
- Do not show a recommended answer before the learner answers. Ask the
  learner to answer first, then correct and explain.
- Facts in the lesson are retrieval targets for the learner. Look them up
  only to verify an answer after it is given.
- Ask at most 3-5 questions in one round. Start with recall, then why,
  then a new scenario. Time limit: 5-10 minutes.
- Ground every challenge in this lesson or a cited source. Mark any
  inference as an inference; do not invent a standard answer.
- If the learner is stuck, give one hint, then explain. Do not keep
  asking into frustration.
- End with: two things that hold, one gap, and one next review action.
```

这比直接使用 `grill-me` 的原始提示更贴近学习科学：它保留了 frontier / rounds
的结构，同时移除了答案泄漏，并把事实回答交还给学习者。

### 6.3 与当前 study 状态模型的关系

- `grill-me` 是 stateless 的；grill 之后仍由 agent 运行 `./study finish`。
- 如果 grill 发现漏洞，`outcome: partial` 或 `direction` + `next.lesson` 指回
  同一课；不要把 already-completed 的 lesson 自动改成未完成。
- 当前 CLI 的 `completed` 是历史完成的并集，还没有“掌握度 / 到期复习”的状态。
  如果试验证明需要，再增加 `review_due` 或 mastery 字段；现在不必为它改状态
  schema。
- `--note` 可以记下 grill 的结果；较重要的误解写进 learning record。

### 6.4 安装建议

暂不安装，先记录为候选。若试验：

- 最小集合：`grill-me` + `grilling`。`grill-me` 只有一行，单独安装会因为
  `grilling` 未加载而失效；两份都必须从 `mattpocock/skills@a496f55` 安装，
  并进入 Forge 的 `skills-lock.json`。
- 可加：`wait-what`（当讲解没听懂时，让 agent 重讲；成本很低）。
- 暂不加：`to-questionnaire`、`research`、`prototype`、`domain-modeling`、
  `retro`；它们有潜在价值，但不是这次试验的必要条件。
- 不要把 27 个全部装进 Forge。每个 skill 的 description 都进入 agent 的
  context load；其中大部分是软件工程流水线 skill，与当前 10–15 分钟的课程
  学习没有直接关系。

## 7. 27 个打包 skills 的全表

“Invocation” 是该包的原始设定：user 表示要用户显式调用，model 表示 agent
可以主动加载。打包来源是 `plugin.json`，不是仓库中所有 `SKILL.md`。

### 7.1 与学习闭环直接相关

| Skill | Invocation | 评估 |
|---|---|---|
| [teach](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/teach/SKILL.md) | user | 当前课程已经在用；stateful 的教学工作区。保留，不要用 grill 取代它。 |
| [grill-me](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/grill-me/SKILL.md) | user | 入口和用户触发；原始提示面向 plan / design，需要学习模式覆盖。 |
| [grilling](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/grilling/SKILL.md) | model | 访谈 primitive；`grill-me` 的依赖。可以复用 frontier / rounds，但要改掉“先给答案”和“事实由 agent 查”。 |
| [wait-what](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/wait-what/SKILL.md) | user | 低成本重讲：让 agent 用更简单的语言和上下文重新解释。适合听不懂时，不是测验。 |
| [to-questionnaire](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/to-questionnaire/SKILL.md) | user | 把“我无法独自回答”的问题变成给别人的问卷；适合工作中向同事/专家求证，低频率。 |

### 7.2 有条件可用

| Skill | Invocation | 评估 |
|---|---|---|
| [grill-with-docs](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/grill-with-docs/SKILL.md) | user | 有 repo 的 grilling，并写 `GLOSSARY.md` / ADR。适合把学习用到真实项目；会写文件，应用在私有的项目/overlay，不要写进公开课程。 |
| [research](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/research/SKILL.md) | model | 从 primary sources 研究并写 cited markdown。适合补 RESOURCES 的 Gaps 或做深度专题；如果总是让 agent 替学习者查，会绕开学习者的 effort。 |
| [prototype](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/prototype/SKILL.md) | model | 对 “talking cannot settle” 的问题做一个 throwaway prototype。适合 active learning 和实验性问题，不适合当常规 quiz。 |
| [domain-modeling](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/domain-modeling/SKILL.md) | model | 维护 glossary、挑战模糊术语、用 edge-case 场景压测概念。可用于建立/修订术语表，但它是 codebase ADR 风格，不是自动学习法。 |
| [retro](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/retro/SKILL.md) | user | 对一次 coding session 做环境改进建议。偶尔用于“我的学习流程哪里该改”，不是每课都做。 |
| [handoff](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/handoff/SKILL.md) | user | 为下一个 agent 压出 handoff。当前 `study resume` + overlay 已经承担交接；除非要做跨会话的叙述性总结，否则不必额外安装。 |
| [writing-for-agents](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/writing-for-agents/SKILL.md) | model | 写 AGENTS.md / skill / pointer 的规范。课程作者维护 Forge 时有用，不是学习活动本身。 |

### 7.3 当前学习场景不用

这些 skill 面向软件交付流水线，不是知识学习；除非将来做成项目式课程，否则
加入 Forge 只会增加 context load。它们全部是打包集合的一部分，所以列在这里
以避免“27 个里只看了 5 个”。

| Skill | Invocation | 说明 |
|---|---|---|
| [ask-matt](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/ask-matt/SKILL.md) | user | 路由到 skill；不是学习法。 |
| [setup-matt-pocock-skills](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/setup-matt-pocock-skills/SKILL.md) | user | 配置 issue tracker / triage 标签 / doc layout；与学习无关。 |
| [triage](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/triage/SKILL.md) | user | issue / PR triage。 |
| [to-spec](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/to-spec/SKILL.md) | user | 把对话压成 spec。 |
| [to-tickets](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/to-tickets/SKILL.md) | user | 把计划拆成 ticket。 |
| [wayfinder](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/wayfinder/SKILL.md) | user | 跨多个 agent session 的大计划 / decision tickets。 |
| [implement](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/implement/SKILL.md) | user | 按 spec / ticket 实现代码。 |
| [implement-spec](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/implement-spec/SKILL.md) | user | 用并行实现者实现 spec。 |
| [tdd](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/tdd/SKILL.md) | model | red-green-refactor 测试循环。 |
| [diagnosing-bugs](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/diagnosing-bugs/SKILL.md) | model | 难 bug / 性能回归的诊断循环。 |
| [improve-codebase-architecture](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/improve-codebase-architecture/SKILL.md) | user | 扫描 codebase 的 deepening 机会并生成 HTML 报告。 |
| [codebase-design](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/codebase-design/SKILL.md) | model | 模块接口 / deep module 设计词汇。 |
| [code-review](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/code-review/SKILL.md) | model | 两轴 code review。 |
| [pr](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/pr/SKILL.md) | model | PR body 的形状。 |
| [wizard](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/engineering/wizard/SKILL.md) | model | 生成交互式 bash 安装 / 迁移向导。 |

## 8. 建议的试验，而不是全面接入

如果决定尝试，先做一个小试验：

1. 只装 `grill-me` + `grilling`；在 Forge 的 `skills-lock.json` 中固定到
   当前课程使用的 `a496f55`。如果只装 `grill-me` 而不装它调用的 `grilling`，
   它就不会工作。该仓库的文档还提醒：user-invoked skill 可能不会出现在模型
   可见的 skill 列表里，需要按名字显式调用。
2. 在 loops 或 pstack 的 1–2 节课后试用：下一节开始时先做 5 分钟学习 grill。
3. 记录：用了多久、答对/卡住的地方、是否被答案泄漏、是否感到过载、是否愿意
   再试；再在 2–7 天后做一次不看资料的回忆或新场景题。
4. 停止条件：超过 10 分钟、学习者只是点头、问题不能回到 lesson/source、
   或没有观察到迁移/保持方面的收益。

试验的重点不是统计显著性，而是验证“短暂、无答案泄漏、延迟使用”的版本是否
比现有 quiz 多带来一点迁移和自知。若没有，就保留 `teach` + quiz，不必因为
技能很热门而继续加流程。

## 参考资料

### 包内来源（均固定到 `a496f55`）

- [plugin.json（27 个打包 skills 的权威清单）](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/.claude-plugin/plugin.json)
- [grill-me 文档](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/docs/productivity/grill-me.md)
- [grilling 文档](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/docs/productivity/grilling.md)
- [teach SKILL.md](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/teach/SKILL.md)
- [wait-what SKILL.md](https://github.com/mattpocock/skills/blob/a496f5513d4a4cf889bc48e189e579f4b0bdf6aa/skills/productivity/wait-what/SKILL.md)

### 外部学习科学

- [Roediger & Karpicke (2006), Test-enhanced learning](https://pubmed.ncbi.nlm.nih.gov/16507066/)
- [Rowland (2014), The effect of testing versus restudy on retention: a meta-analytic review](https://pubmed.ncbi.nlm.nih.gov/25150680/)
- [Bisra et al. (2018), Inducing self-explanation: A meta-analysis](https://doi.org/10.1007/s10648-018-9434-x)（及 [BPS summary](https://www.bps.org.uk/research-digest/self-explanation-powerful-learning-technique-according-meta-analysis-64-studies)）
- [Dunlosky et al. (2013), Improving Students' Learning With Effective Learning Techniques](https://doi.org/10.1177/1529100612453266)
- [Kirschner, Sweller & Clark (2006), Why Minimal Guidance During Instruction Does Not Work](https://doi.org/10.1207/s15326985ep4102_1)
- [Sweller & Cooper (1985), The Use of Worked Examples as a Substitute for Problem Solving in Learning Algebra](https://doi.org/10.1207/s1532690xci0201_3)
- [Kapur (2008), Productive Failure](https://doi.org/10.1080/07370000802212669)
- [Soderstrom & Bjork (2015), Learning Versus Performance](https://doi.org/10.1177/1745691615569000)
- [Hattie & Timperley (2007), The Power of Feedback](https://doi.org/10.3102/003465430298487)
- [Investigating the effects of an LLM-based Socratic conversational agent (Computers & Education, 2025)](https://doi.org/10.1016/j.compedu.2025.105494)
