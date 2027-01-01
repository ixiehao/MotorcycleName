# MotorcycleName 开发与数据维护

[文档索引](README.md) · [贡献指南](docs/CONTRIBUTING.md)

## 环境与目录

建议使用 Python 3.11；官网为原生 HTML / JavaScript，不需要 npm 构建。

- `data/`：品牌、车型、术语、分类与核验状态的权威数据。
- `scripts/`：校验、合并与官网预览数据生成脚本。
- `dist/`：已跟踪的生成 JSON / Markdown，供使用者直接下载。
- `website/`：官网源码；`assets/`：根 README 使用的展示资源。
- `docs/`：维护文档；`.github/workflows/`：Pages 部署。

## 维护顺序

先确认来源与多语言命名，再修改 `data/`，执行验证和构建，审查数据差异，最后预览官网。保留原有 ID、引用关系和核验状态；新增或修正名称应附可复核来源。

民间昵称单独维护在 `data/model_nicknames.json`，与官方名称及官方车名由来分开；每项记录原文、语言、地区、可核验来源，适用单一版本时填写 `scope`。昵称可能随地区和年代变化，不推断跨语种译名。构建时按车型 ID 加入 `nicknames`；同一个昵称可能指向多个车型，检索应展示所有匹配结果。

每个昵称还须提供 `source_title`、简短转述的 `evidence` 及 ISO 日期 `checked_at`，用于复核称呼与具体车型的对应。车系合并条目须限定代际或版本；官方商品名、品牌通称与没有明确车型对应的梗不作为民间昵称入库。审计清单记录逐车待查状态；品牌批量检索不等于逐车查阅，无搜索结果不等于不存在昵称。

官网在昵称原文对应的语言列内仅显示“民间俗称：称呼”，不显示地区、范围括号或来源链接；详细出处与版本限定保留在数据文件中。

逐车检索批次通过 `python3 scripts/import_nickname_reviews.py BATCH.json ...` 合入。每条须记录独立的精确型号检索词；结果分为 `sourced_alias`、`searched_no_confirmed_alias`、`needs_source_review`。后两者均不表示该车型没有昵称。导入会检查车型 ID、来源及重复记录，保留 `individual_review`；未处理条目维持 `pending_individual_review`。

完整查询、逐批审查和 QA 日志保存在受控位置；默认审查账本为已忽略的 `.research/nickname-research-2026-12-12.json`，也可用 `--audit-path PATH` 指定受控文件。新检出会从车型源数据初始化本地账本；公开仓库保留正式昵称的出处和核验摘要，不发布逐轮过程记录。推送前检查暂存内容；官网产物只含 `website/` 与生成的两份数据 JSON。

## 验证与构建

从仓库根目录运行。统一维护入口需要 Python 和 Node.js（用于现有 JavaScript 语法检查）：

```sh
# 检查现有分发数据与官网生成
python3 scripts/maintain.py check
# 修改源数据后，验证并重新生成分发数据
python3 scripts/maintain.py build
```

`check` 在临时目录重新构建，逐字节比对两份 `dist/`，运行数据校验、自动发现的全部回归测试、JavaScript 语法检查及官网生成。`build` 执行同样的检查并更新有变化的分发数据。两者均支持 `--site-dir PATH` 将验证过的官网输出到一个新目录。

也可单独执行原有脚本：

```sh
python3 scripts/validate.py
python3 scripts/test_nicknames.py
python3 scripts/test_nickname_reviews.py
python3 scripts/test_model_inventory.py
python3 scripts/build.py
git diff -- dist
git diff --check
```

构建会更新 `dist/`；提交源数据时一起审查生成结果，不将已跟踪的分发数据误加入忽略规则。Pages 工作流复用 `maintain.py check`：包含数据源码的改动会触发验证，生成数据过期会使验证失败。通过验证后使用同一份官网产物部署。发布前仍需完成本地校验与差异审查。

## 官网与版本

官网从生成数据构建小型预览与完整检索数据，详见 [WEBSITE.md](WEBSITE.md)。数据修正同步 [CHANGELOG](docs/CHANGELOG.md)；只整理文档或官网目录时不虚增数据版本。使用与再分发以 [LICENSE](../LICENSE) 及[免责声明](docs/DISCLAIMER.md)为准。
