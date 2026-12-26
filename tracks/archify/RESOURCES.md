# Archify Resources

## Knowledge

- [Repo: tt-a1i/archify](https://github.com/tt-a1i/archify)（本地副本 `./archify-src`，v3.4.0 tag `50e924b`；HEAD `f12ba73`，一个 CI-only commit 之后，Apache-2.0）
  第一手材料。`archify/` 是核心 Skill 与渲染器，`archify-pr/` 是 PR/MR 同伴 Skill，`integrations/github-action/` 是 CI 门禁，`archify/modules/code-analysis/` 是静态分析。Use for: 一切结构性断言；引用给文件路径或 commit-pinned 链接。
- [Source: archify/SKILL.md](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/archify/SKILL.md)
  核心契约：10 种图型、`finalize` 四道门、Explainer 模式、Code Analysis 入口、证据与交付边界。Use for: 第 1 课与后续「什么时候该用 / 不该用」的主证据。
- [Source: archify-pr/SKILL.md](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/archify-pr/SKILL.md)
  PR/MR 变更图：三点 diff、change marks、materiality filter、禁止风险结论。Use for: 第 5 课。
- [Source: Code Analysis USAGE](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/archify/modules/code-analysis/docs/USAGE.md)
  语言 adapter、静态分析范围、无架构 JSON 的工作流、审查边界。Use for: 第 4 课与语言覆盖核对。
- [Source: Code Analysis adapters](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/archify/modules/code-analysis/extract/index.mjs)
  adapter 的权威列表：ts, py, java, kotlin, go, rust, c, cpp；没有 Swift / Objective-C。Use for: 移动平台覆盖判断。
- [Source: archify-action README](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/integrations/github-action/README.md)
  CI 门禁的输入 / 输出、drift 条件、权限与本地 dry-run。Use for: 后续 CI 课（当前非优先）。
- [Guide: Agent 画图工具推荐（中文）](https://archify.si/zh/agent-diagrams)
  官方的人类可读指南：10 种图型、仓库证据、Mermaid 输入、Explainers、PR/CI、隐私边界。Use for: 课程的入口页面与「不要把它当成……」的边界表述。
- [Quick start](https://archify.si/zh/start) / [Gallery](https://archify.si/zh/gallery)
  安装命令、真实案例与可交互成品。Use for: 第 2 课动手与验证「成品长什么样」。
- [Doc: llms.txt](https://archify.si/llms.txt)
  给 Agent 的安装与产品摘要；包含「安装时不要扫描仓库 / 画图」的约束。Use for: 安装课与 agent 指令措辞。
- [DSH integration package](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/integrations/deepseek-harness/PACKAGE_README.md)
  社区包 `@tt-a1i/archify-dsh@1.2.0`：打包 Archify 3.3.0，验收主机 DSH 0.2.2-rc.5。Use for: DSH 的安装边界；兼容性需要按所用版本另行核对。
- [Doc: CHANGELOG](https://github.com/tt-a1i/archify/blob/f12ba73ab145b6461fd81f23adfa4c603d2d16f8/CHANGELOG.md)
  版本事实：Kotlin adapter、archify-action、Direct Edit、`.pptx` 等。Use for: 固定版本与核对「最新」声明。

## Wisdom (Communities)

- [GitHub Issues: tt-a1i/archify](https://github.com/tt-a1i/archify/issues)
  适合报可复现的诊断（adapter、布局、渲染）；先读 README 与文档再开。Use for: 真实使用中撞到的边界与工具缺口。
- [Discord: Archify](https://discord.gg/6xWMjgCeUq)
  作者与用户的实时讨论；适合问用法和取舍。Use for: 快速获得社区反馈。
- [WeChat / QQ groups](https://github.com/tt-a1i/archify#community)
  中文用户群，入口在 README 的 Community 段。Use for: 中文语境下的使用与落地讨论。
- [Website: Community](https://archify.si/zh/community)
  社区包注册表与提交方式；适合看别人怎么把 Archify 包进自己的流程。Use for: 找集成先例（例如 archify-dsh）。

## Gaps

- Code Analysis 没有 Swift / Objective-C adapter（2026-12-25 课程实测 `--language swift` → `extract/adapter-unknown`）；iOS 只能做「Agent 读 diff 画变更图」，没有静态依赖诊断。
- 没有独立的第三方评测或纵向数据证明「用了 Archify 就提高了架构质量」；目前的 benchmark 是项目自报。
- DSH 社区插件打包 Archify 3.3.0、验收主机 DSH 0.2.2-rc.5；具体 DSH 版本的兼容性没有官方结论。
- 没有看到移动平台（SDK 分层、App 启动、推送、隐私合规）的专门案例；需要有可复现的案例和样板。
