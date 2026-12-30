# 更新日志 / Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/) 与 [语义化版本](https://semver.org/lang/zh-CN/)。

The format follows [Keep a Changelog](https://keepachangelog.com/) and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

完成剩余五款 Suzuki 车型的官方车名由来审查，补充 NEX 125（2022 年 NEX GSR 125）、SUI 125 及 SV-7GX 的三条有明确官方出处的释义；Saluto 125、Swish 125 记录已审，暂未确认符合收录要求的官方解释。同步校验台铃及英国铃木官方域名。

Completed the name-origin review of the five remaining Suzuki models. Added three officially documented origins for NEX 125 (2022 NEX GSR 125), SUI 125, and SV-7GX; recorded reviews of Saluto 125 and Swish 125 without adding unsupported explanations. Added official Tai Ling Motor and Suzuki GB motorcycle domains to validation.

新增 300 条官方车名由来，均按车型 ID 绑定并注明官方来源与名称列；同步扩充校验脚本的官方来源域名许可列表，新增 `explained_name_form` 与 `canonical_name_form` 校验，确认官方实际解释的词形确实出现在目标名称列。修订既有 Suzuki、Yamaha、Kawasaki 车名由来，更正 14 条 `canonical_name_column` 归属，并补充 Address/Let's 与 Colleda ST 的官方出处及释义。

更正三阳 Formica 150 的繁体中文名称，修订本田 CR250M Elsinore 与哈雷 EL Knucklehead 的注释，去除缺乏官方依据的推断。官网在缺少 `canonical_name_column` 时不再回退到英文列，并放大车名由来文字、增强键盘焦点可见性。README 补充官方车名由来字段与校验规则说明。

Added 300 official name-origin entries bound to exact model IDs with official sources and canonical name columns; expanded the validator's official-source host allowlist and added `explained_name_form` and `canonical_name_form` checks so the explained form must appear in the target name column. Revised existing Suzuki, Yamaha and Kawasaki name origins, corrected 14 `canonical_name_column` assignments, and updated the official sourcing and wording for Address/Let's and Colleda ST.

Corrected the Traditional Chinese name for SYM Formica 150 and revised notes for Honda CR250M Elsinore and Harley-Davidson EL Knucklehead to drop claims without official support. The website no longer falls back to the English column when `canonical_name_column` is absent, enlarges name-origin text and strengthens focus visibility. README now documents the name-origin fields and validation rules.

统一维护入口新增正式官网回读，Pages 部署后自动比较已验证产物与公开站点所有文件的 HTTP 状态和 SHA-256；暂时失配的文件可有限重试，持续失配会使回读作业失败。

Added public-site readback to the maintenance command and Pages workflow. It checks HTTP responses and SHA-256 against the verified artifact, retries transient failures, and fails the readback job for persistent mismatches.

## [1.1.2] — 2026-12-12

补齐台湾铃木 Saluto 125、SUI 125、Swish 125、NEX 125；UY/UU/UE/US125 按 Suzuki 品牌检索，并保留济南轻骑铃木制造商信息及原有车型 ID。逐车检索记录随核验批次持续更新。

继续补充铃木 SV-7GX，交叉核验全球首发公告与台湾上市资料；逐车昵称审计同步纳入新增车型。

一并修正 Gixxer155 与 GS125 的 Suzuki 品牌归属，保留原车型 ID 并补充官方品牌依据。

深挖台湾 GSR125、MUSIC125、Address V125G/V125SS 的原厂型录、手册和认证资料，整理四个独立车型证据；现售/停售状态未确认，纳入待核验清单，不推断停产年份。

完成原待查 1,552 个车型的逐车型检索，实际检索词及结果留在受控账本；来源或代际仍待核实的候选暂不入库。另对本次新增的地区车型开展独立检索，公开结论见 `docs/nickname-research-results-2026-12-12.md`。

补充可追溯的地区民间昵称，记录来源、核验日期和适用代际；官网按昵称原文语言分栏显示并支持搜索。全量车型审计区分已核实昵称与仍待逐车检索的条目。

Added sourced regional nicknames with review dates and generation scopes, searchable and displayed in their original-language columns. The audit distinguishes supported nicknames from models awaiting individual research.

## [1.1.1] — 2026-10-16

补充 2025、2026 中国摩博会已确认的新车：Honda CB500 SUPER FOUR、CBR500R FOUR，奔达吉普赛系列，以及张雪机车 600V 和 820RR-RC；同时修订张雪机车本届已发布车型的信息。P51 Concept 因公开规格尚不完整，列入待核验清单。新增/更新车型现可带 `source_url`，校验脚本会检查其为有效 HTTP(S) 地址。

Added verified 2025–2026 China International Motorcycle Trade Exhibition entries: Honda CB500 SUPER FOUR and CBR500R FOUR, Benda's Gypsy series, plus ZXMOTO's 600V and 820RR-RC; updated the exhibition information for already listed ZXMOTO models. P51 Concept is tracked as pending until complete public specifications are available. New or updated models can now carry a `source_url`, which validation checks as an HTTP(S) URL.

## [1.1.0] — 2026-08-29

跨市场异名条目现已具备英语、简体中文、繁体中文和日语主名，并由校验脚本强制检查；合并 Markdown 产物同步展示四种语言。

Cross-market alias entries now provide English, Simplified Chinese, Traditional Chinese, and Japanese primary names, enforced by validation and displayed in the merged Markdown output.

## [1.0.0] — 2026-08-10

首个版本：多语言摩托车车名资料库。

First release: Multilingual Motorcycle Name Database.

- 90 个品牌，覆盖 15 个国家与地区 / 90 brands across 15 countries/regions
- 1,585 款车型，四语言（英/简/繁/日）覆盖 / 1,585 models in four languages (EN/zh-CN/zh-TW/JA)
- 41 个分类、116 条术语、77 条跨市场异名 / 41 classes, 116 glossary terms, 77 cross-market aliases
- 中英双语文档（README、CONTRIBUTING、DISCLAIMER 等）/ Bilingual docs (README, CONTRIBUTING, DISCLAIMER, etc.)
- 采用 CC BY-SA 4.0 许可 / Licensed under CC BY-SA 4.0
