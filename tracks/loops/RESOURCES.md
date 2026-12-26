# Agentic SDLC：Loop 与 Graph Resources

## Knowledge

- [Blog: Loop Engineering](https://addyosmani.com/blog/loop-engineering/)（Addy Osmani, Google Cloud AI，2026-06）
  这一轮命名的源头之一，也是最克制的一份：五块积木（automations / worktrees / skills / connectors / sub-agents）+ 一条外置记忆脊柱，末尾三个警告（验证仍在你身上、理解会腐烂、舒服的姿势最危险）。Use for: 第 1 课的主干；「loop 在 harness 之上一层」的定位。
- [Article: Are we still talking about loops, or have we moved on to graphs?](https://eu.36kr.com/en/p/3904771418867330)（InfoQ / 36Kr，2026-07）
  把 Ralph → /goal → graph 的转向按时间线串起来，含 Steinberger 的原推、Catacora 的那句判词、以及 Org Graph / Work Graph 的原始讨论。Use for: 第 1 课第 4 节；任何关于「graph 是不是下一个热词」的讨论。
- [Post: Ralph](https://ghuntley.com/ralph/)（Geoffrey Huntley, 2025-07）
  最原始的循环工程文本：一行 bash while、一轮一件事、把计划和规格确定性地分配进每轮、以及 back pressure（测试/类型检查/编译器）作为拒绝非法产出的闸门。Use for: 第 1 课第 2 节的验证信号；「用磁盘代替上下文」这个反直觉点。
- [Docs: Common workflow patterns for AI agents](https://claude.com/blog/common-workflow-patterns-for-ai-agents-and-when-to-use-them)（Anthropic, 2026-03）
  三种图的形状：sequential / parallel / evaluator-optimizer，每种都给了 when to use / when to avoid / tradeoff。明确建议「先当成单个 agent 试一遍」。Use for: 第 2、3 课的图的形状库；反驳「先上图」的冲动。
- [Docs: LangGraph Graph API](https://docs.langchain.com/oss/javascript/langgraph/graph-api)（LangChain）
  state / node / edge / super-step / checkpointer / reducer 的定义，以及恢复时节点从头重跑、必须幂等的硬约束。Use for: 第 3 课画图时的词表；「图的代价」那一栏的证据。
- [Post: Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents)（Cognition, 2025-06）
  两条原则：共享完整上下文；动作携带隐含决策。反方立场，而且论证质量高。Use for: 并行 fan-out 之前必须先回答的反问；第 4 课的并发上限讨论。
- [Spec: 12-factor agents, Factor 8 — Own your control flow](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-08-own-your-control-flow.md)（HumanLayer）
  把「控制流归你」拆成可执行的形态：请求澄清、等待外部事件、压缩上下文、LLM-as-judge、限流。Use for: 第 2 课 DSH 映射时判断「哪些该自己写，哪些交给 harness」。
- [Article: The Three Developer Loops](https://itrevolution.com/articles/the-three-developer-loops-a-new-framework-for-ai-assisted-coding/)（Gene Kim & Steve Yegge, 2025-10）
  inner（秒–分）/ middle（小时–天）/ outer（周–月），每个时间尺度各有预防、检测、纠正三套动作。Use for: 第 1 课第三节的消歧；流水的「检查点频率」议题。
- [Post: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)（Anthropic, 2024-12）
  更早的一篇，工作流 vs 自主 agent 的经典划分，是上面那篇 2026 版的祖本。Use for: 追溯词汇来源，避免把 2026 的包装当成新原理。

## Wisdom (Communities)

- [GitHub Discussions: langchain-ai/langgraph](https://github.com/langchain-ai/langgraph/discussions)
  图的边界条件、checkpointer 的坑，讨论密度高，维护者在场。Use for: 「我这个节点为什么恢复后重复执行」这类具体问题。
- [Hacker News: loop engineering / Ralph 相关讨论串](https://news.ycombinator.com/)
  反方意见最集中的地方（token 成本、可维护性、是否只是「更贵的 CI」）。Use for: 给自己的设计找最强反驳。
- 待补：中文语境下真正跑过生产级 agentic SDLC 的社区。目前看到的多数是概念转述，缺少失败复盘。

## Gaps

- 「graph engineering」还没有稳定定义：至少三种用法（工作流 DAG、agent 组织图、推理期动态图，见 arXiv 2609.05774），彼此引用但边界不清。教学时必须每次先定义。
- 没有中立的成本数据：一个 loop 跑一夜的 token 账、返工率、人审时间，只有零散轶事（Osmani 自己也在文中提示 token 成本可能失控）。
- 缺纵向证据：同一团队从 loop 迁到 graph 之后，故障率与吞吐的真实变化。
- DSH 侧没有公开规范：语义只能对着当前工具面核对，结论要标注版本与日期。
