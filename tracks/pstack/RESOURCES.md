# pstack and Formal Verification Resources

## Knowledge

- [Repo: cursor/plugins · pstack](https://github.com/cursor/plugins/tree/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack)（官方，pstack v0.15.51，commit `3f7f415`）
  pstack 没有独立的官方仓库；它是 `github.com/cursor/plugins` 的 `pstack/` 子目录，MIT 单独开源。`pstack/plugin.json` 是版本与许可的入口，`pstack/README.md` 是人类入口，`pstack/skills/poteto-mode/SKILL.md` 是路由与 principles 的总表，`pstack/skills/poteto-mode/playbooks/` 是 22 份步骤清单。Use for: 一切结构性结论；引用时给到文件路径或 commit-pinned 链接。
- [Local copy: `./cursor-plugins/pstack`](cursor-plugins/pstack)
  本地 clone（sparse-checkout 只取 `pstack/`），commit `3f7f415`。Use for: 可直接打开源文件核对；公开链接仍用上面的 commit-pinned 官方地址。
- [Source: `README.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/README.md)
  设计论点（go fast, go deep first）、安装方式、22 个 playbooks、全部 skills 的直接入口。Use for: 第 1 课的「为什么这样设计」与数量口径。
- [Source: `plugin.json`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/plugin.json)
  官方元数据：`pstack`、`version: 0.15.51`、`license: MIT`、homepage 在 `cursor/plugins/tree/main/pstack`。Use for: 版本、许可和官方归属的核对。
- [Source: `docs/guide/06-verify-and-ship.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/docs/guide/06-verify-and-ship.md)
  官方如何把 runtime verification、formal verification 和 statechart 串成一个交付流程。Use for: 第 1–5 课的主线；source of truth 仍是 skills 里的契约。
- [Source: `skills/create-formal-verification-skill/SKILL.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/create-formal-verification-skill/SKILL.md)
  生成 formal verification 资产的核心契约：选目标、选工具、可失败、诚实范围、sync commit、故障注入。Use for: 第 3 课全文。
- [Source: `skills/maintain-formal-verification-skill/SKILL.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/maintain-formal-verification-skill/SKILL.md)
  drift 与 bug 的区分、四类 verdict、edit scope、报告格式。Use for: 第 4 课全文。
- [Source: `skills/statechart/SKILL.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/statechart/SKILL.md)
  TLA+ 的 TLC 检查、Mermaid 状态图、view module；Lean 4 的 lemma graph / proof tree、trust classes、exit codes。Use for: 第 5–6 课全文。
- [Source: `skills/setup-pstack/SKILL.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/setup-pstack/SKILL.md)
  setup 只 offer 一次 formal verification skill；拒绝后不追着推。Use for: 第 1 课「为什么 formal 不自动」的证据。
- [Source: `skills/principle-separate-before-serializing-shared-state/SKILL.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md)
  formal verification 之前的并发第一问：先消除共享，再考虑锁与证明。Use for: 第 2–3 课的「什么时候不该先建模」。
- [Source: `docs/guide/08-principles.md`](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/docs/guide/08-principles.md)
  官方确认 pstack 把 24 条 principles 做成 24 个独立 skills。Use for: 60 = 24 principles + 36 functional skills 的口径。
- [TLA+ Home](https://lamport.azurewebsites.net/tla/tla.html)（Leslie Lamport）
  TLA+ 的官方入口；高层的 concurrent / distributed systems 建模视角，TLC 与 TLAPS 的定位。Use for: TLA+ 是什么、解决哪类问题。
- [Learn TLA+](https://learntla.com/)（Hillel Wayne）
  免费、按线性顺序组织的 TLA+ 入门材料；先讲 design flaws 与 code bugs 的区别。Use for: 第 2、5 课之后的语法补齐；不是本课程的主线。
- [Lean 4](https://lean-lang.org/) / [Learn Lean](https://lean-lang.org/learn/)
  Lean 4 官方入口与学习材料；本课程只看 proof audit、axiom、`sorry`、`native_decide` 的语义，不教 tactic 精通。Use for: 第 6 课的 trust boundary。
- [TLA+ Foundation](https://foundation.tlapl.us/)（社区与标准）
  TLA+ 语言与工具的长期归属；适合核对工具版本和官方规范。Use for: 工具或生态变化后的第一手入口。

## Wisdom (Communities)

- [TLA+ Google Group](https://groups.google.com/g/tlaplus)
  作者、工具维护者和工业用户都在场；适合问「这个模型为什么没抓住」「这个 abstraction 是否合理」。
- [TLA+ Foundation / tools](https://github.com/tlaplus)
  issue 与讨论能暴露 TLC 的边界、状态空间爆炸和 abstraction 取舍。
- [Lean Zulip](https://leanprover.zulipchat.com/)
  Lean 社区的主要实时讨论区；适合问 trust boundary、axiom 和 proof engineering 问题。
- [Cursor plugins issues](https://github.com/cursor/plugins/issues)
  问 pstack 自身的 skill 结构、playbook 路由和跨 harness 问题；先读 README 和源文件，再判断是否真的需要开 issue。

## Gaps

- 没有独立的第三方评测证明 pstack 的 formal verification 在真实项目上降低了缺陷率；目前的证据是官方源文件里的设计契约。
- pstack 对「代码级 verifier」保持工具中立，没有给出各语言的推荐矩阵（Dafny / Kani / CBMC / Prusti / Miri / SMT 等）；这部分需要后续补齐，并核对各工具的 soundness 与成熟度。
- 缺少「TLA+ 模型与真实代码 drift」的纵向数据：pstack 用 `sync commit` 和 `/maintain-formal-verification-skill` 解决流程问题，但没有公开的长期数据。
- 本课程还没有跑通一个真实的 TLC 或 Lean 4 例子；后续如果要做 hands-on 课，需要先确认官方 statechart 所要求的 Node / TLC / Java / Lean 工具链。
