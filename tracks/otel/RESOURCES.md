# OpenTelemetry Resources

## Knowledge

- [Docs: What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/)
  官方定义与边界：负责 generation / export / collection；开源、vendor- and tool-agnostic；不是 backend；以及主要组件清单。Use for: 回答「OTel 是什么、不是什么」。
- [Docs: Components](https://opentelemetry.io/docs/concepts/components/)
  规格、API / SDK、instrumentation、exporters、collector、propagators、samplers 的权威概述。Use for: 每层的职责与边界；第 1 课的主源。
- [Docs: Signals](https://opentelemetry.io/docs/concepts/signals/)
  traces / metrics / logs / baggage，以及 events、profiles 的当前状态。Use for: 三种信号的语义与当前成熟度。
- [Docs: Context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)
  context 与 propagation 的区别、W3C TraceContext 的 `traceparent`、安全注意事项。Use for: 端到端串联的原理。
- [Docs: Client-side Apps](https://opentelemetry.io/docs/platforms/client-apps/)
  移动端与 server-side 的五个关键差异、RUM、与后端 trace 的串联。Use for: 移动端方案的第一手约束。
- [Docs: Android](https://opentelemetry.io/docs/platforms/client-apps/android/)
  Android Agent 的自动埋点清单、session、offline buffering、attribute redaction、Kotlin DSL 配置。Use for: Android 端能力与限制的权威说明。
- [Docs: Swift](https://opentelemetry.io/docs/languages/swift/)
  Swift 的三信号状态（traces stable；metrics / logs development）与 API / SDK 文档。Use for: iOS 现状与限制。
- [Docs: Swift instrumentation](https://opentelemetry.io/docs/languages/swift/instrumentation/)
  Swift 的 SDK 初始化、OTLP exporter、手动埋点。Use for: iOS PoC 与封装。
- [Docs: Swift instrumentation libraries](https://opentelemetry.io/docs/languages/swift/libraries/)
  NSURLSession、SDKResourceExtension、Signpost 等现成 instrumentation 的说明。Use for: 判断 iOS 哪些能力可复用、哪些要自建。
- [Docs: Kotlin](https://opentelemetry.io/docs/languages/kotlin/)
  Kotlin Multiplatform SDK 的状态（三信号均为 development）。Use for: 评估跨平台复用 API 的限制。
- [Docs: Collector Architecture](https://opentelemetry.io/docs/collector/architecture/)
  pipeline（receivers / processors / exporters）、fan-out、agent / gateway 两种运行模式。Use for: 采集拓扑与治理边界。
- [Spec: OTLP](https://opentelemetry.io/docs/specs/otlp/)
  1.12.0：trace / metric / log stable，profiles development；gRPC / HTTP、默认端口、重试、背压、partial success。Use for: 协议层细节与实现校验。
- [Spec: OpenTelemetry specification](https://opentelemetry.io/docs/specs/otel/)
  跨语言的 API / SDK / data 规范。Use for: 有争议时回到源头。
- [Docs: Status](https://opentelemetry.io/status/)
  各语言 SDK 的 signal 成熟度矩阵。Use for: 选型时核对「现在能不能用」。
- [Docs: Semantic Conventions](https://opentelemetry.io/docs/concepts/semantic-conventions/)
  属性与命名的标准。Use for: 统一数据标准的依据；Android 另有 registry。
- [Docs: Android Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/registry/android/)
  Android 相关属性命名。Use for: 平台 SDK 的属性规范。
- [Blog: CocoaPods Deprecation Notice for OpenTelemetry Swift](https://opentelemetry.io/blog/2026/otel-swift-cocoapods-deprecation/)
  CocoaPods 支持终止时间表与 SPM 迁移建议。Use for: iOS 分发与平台 SDK 打包决策。
- [GitHub: open-telemetry/opentelemetry-android](https://github.com/open-telemetry/opentelemetry-android)
  Android Agent 的源码、README、issue 与 release。Use for: 版本、自动埋点细节、bug 核对。
- [GitHub: open-telemetry/opentelemetry-swift](https://github.com/open-telemetry/opentelemetry-swift)
  Swift SDK 与 instrumentation（Crash、MetricKit、Sessions 等）的源码与 issue。Use for: iOS 能力核对与封装评估。
- [GitHub: open-telemetry/opentelemetry-kotlin](https://github.com/open-telemetry/opentelemetry-kotlin)
  Kotlin Multiplatform API / SDK。Use for: 跨平台选型。
- [Demo: OpenTelemetry Demo](https://opentelemetry.io/docs/demo/)
  端到端 demo，包含 React Native App 等客户端与服务。Use for: 观察一条 trace 如何跨客户端与服务端；也可作为自建 PoC 的参照。
- [Repo: grafana/mobile-o11y-demo](https://github.com/grafana/mobile-o11y-demo)
  带移动 App 的 QuickPizza 端到端 OTel demo（Grafana 生态）。Use for: 看移动端到 backend 的接线方式；注意厂商偏向。

## Wisdom (Communities)

- [CNCF Slack #otel-sig-end-user](https://cloud-native.slack.com/archives/C01RT3MSWGZ)
  End User SIG 的入口；不确定去哪个频道时先问这里。Use for: 找对的人、问组织层面的落地问题。
- [CNCF Slack #otel-android](https://cloud-native.slack.com/archives/C05J0T9K27Q)
  Android SDK 维护者与用户。Use for: Android Agent 的行为、限制与 bug。
- [CNCF Slack #otel-swift](https://cloud-native.slack.com/archives/C01NCHR19SB)
  Swift SDK 维护者与用户；官方公告提到每周 SIG meeting（日历在 [calendar-swift](https://groups.google.com/a/opentelemetry.io/g/calendar-swift)）。Use for: iOS 端问题与路线。
- [CNCF Slack #opentelemetry](https://cloud-native.slack.com/archives/CJFCJHG4Q)
  项目级动态；其它子项目在 `#otel-*` 频道。Use for: 关注新能力与 breaking change。
- [OpenTelemetry End-user Resources](https://opentelemetry.io/community/end-user/)
  Slack、survey、podcast、feedback 渠道总览。Use for: 组织层面的经验交流。
- [GitHub: opentelemetry-android issues](https://github.com/open-telemetry/opentelemetry-android/issues) / [opentelemetry-swift issues](https://github.com/open-telemetry/opentelemetry-swift/issues)
  维护者与用户的真实问题记录。Use for: 验证一个限制是否已知、是否有人踩过。
- [Stack Overflow: open-telemetry](https://stackoverflow.com/questions/tagged/open-telemetry)
  实践问题与答案。Use for: 具体 API 用法。
- 加入 CNCF Slack：<https://slack.cncf.io/>。

## Gaps

- iOS 的官方 client-apps 页面仍是 “Content coming soon”；iOS 端信息分散在 Swift 文档、仓库与 issue 里。
- Swift 的 metrics / logs 仍是 development；Android 文档与 README 的版本 / BOM 标注不一致，引用时要以 release 为准。
- 多 App 移动平台如何封装与下发 OTel SDK、统一 semantic conventions、做版本治理：官方文档没有现成答案，需要自己的设计 + 厂商经验。
- 没有找到中立的移动端 OTel SDK 横向评测（Swift / Android / Kotlin + 厂商 RUM）；需要自己做 PoC。
- 商业 APM 的 OpenTelemetry 接入路径与移动端支持范围尚未核对；列入后续调研。
- 中文语境下未找到稳定的高信噪社区入口（待补）。
