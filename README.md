# MotorcycleName — 多语言摩托车车名资料库 / Multilingual Motorcycle Name Database

一个经过整理的全球摩托车品牌、车型、术语与分类的多语言参考资料库，面向人类与 AI。每个条目均提供**英语、简体中文、繁体中文、日语**四种语言。

A curated, multilingual reference of global motorcycle brands, models, terminology, and classes. Built for humans and AI — every entry is available in **English, Simplified Chinese, Traditional Chinese, and Japanese**.

<p align="center">
  <img src="website/assets/motorcycle-name-banner.webp" alt="MotorcycleName multilingual motorcycle model index" width="960" height="480">
</p>

## 为什么做这个项目 / Why

摩托车车名在不同市场间常不一致：同一车型在不同地区使用不同名称、译名或本地变体。本项目将全球摩托车数据整理为干净、机器可读的数据集，并提供可核验的来源标注。

Motorcycle names are notoriously inconsistent across markets: the same model ships under different names, translations, and local variants. This project collects them into one clean, machine-readable dataset with verified source attribution.

## 数据亮点 / Highlights

| 项目 / Item | 数量 / Count |
|---|---|
| 品牌 / Brands | 90（15 个国家与地区 / 15 countries & regions） |
| 车型 / Models | 1,597 |
| 分类 / Classes | 41（排量、欧盟驾照、日本分类、车身形式、动力类型 / displacement, EU license, JP category, body style, powertrain） |
| 术语 / Glossary | 116 条（赛事、安全、电控 / racing, safety, electronics） |
| 跨市场异名 / Cross-market aliases | 77 |

## 语言 / Languages

品牌、车型、术语与跨市场异名条目均包含四种语言变体 / Brand, model, glossary, and cross-market-alias entries each include four language variants:

- `en` — English / 英语
- `zh-CN` — Simplified Chinese / 简体中文
- `zh-TW` — Traditional Chinese / 繁体中文
- `ja` — Japanese / 日语

## 目录结构 / Repository Layout

```
data/                       唯一数据源（SSOT）— 请勿直接编辑 dist/
  brands.json               品牌注册表 / Brand registry
  motorcycle_classes.json   分类引用 / Classification references
  glossary.json             术语表 / Terminology
  models/*.json             按品牌拆分车型 / Per-brand model lists
  models/cross_market.json  跨市场异名 / Same model, different market names
scripts/
  validate.py               数据完整性校验 / Integrity checks
  build.py                  合并 data/ 生成 dist/ / Merges data/ into dist/
dist/                       构建产物 / Generated outputs (JSON + Markdown)
website/                    官网源码 / Website source
docs/                       开发与官网维护 / Development and website guides
LICENSE                     CC BY-SA 4.0
```

## 使用方法 / Usage

```bash
# 校验数据 / Validate the data
python3 scripts/validate.py

# 构建合并产物 / Build the merged outputs
python3 scripts/build.py
```

构建产物 / Generated outputs:

- `dist/motorcycle-names-database.json` — 机器可读 / machine-readable
- `dist/motorcycle-names-database.md` — 人类可读表格 / human-readable tables

## 在线目录 / Online directory

访问 [Motorcycle Name Database](https://ixiehao.github.io/MotorcycleName/) 可检索四语车型名称，并按品牌和状态筛选。页面从本仓库生成的 `dist/` 数据自动加载。

Visit the [Motorcycle Name Database](https://ixiehao.github.io/MotorcycleName/) to search model names in four languages and filter by brand or status. The page loads the generated `dist/` data from this repository.

## 车型条目格式 / Model Entry Format

```json
{
  "id": "model:brand:model-name",
  "brand": "Brand",
  "names": {
    "en": "...",
    "zh-CN": "...",
    "zh-TW": "...",
    "ja": "..."
  },
  "segment": "class:disp:400cc",
  "body_style": "body:naked",
  "powertrain": "pt:ice",
  "status": "current",
  "years": "2000–present",
  "note": "Short description",
  "verified": "verified",
  "source_url": "https://manufacturer.example/model"
}
```

`segment`、`body_style`、`powertrain` 引用 `data/motorcycle_classes.json` 中定义的 ID。

`source_url` 为新近录入或更新车型的可选核验链接，应优先使用制造商或展会主办方的页面。

官方车名由来另存于 `data/name_origins*.json`：`source_language` 表示官方来源页面的语言；`explained_name_form` 记录官方实际解释的词形或词缀；`canonical_name_column` 指定“车名由来”入口出现在哪个名称列，不代表来源网页语言或当前界面语言。先确认官方解释的具体形式及其语言依赖：特定语言的谐音或双关放在该含义成立的语言列；若官方明确把词源写法对应到本地官方表记（如罗马字与假名），可填写 `canonical_name_form` 记录目标列实际显示的名称形式，并以官方来源为依据，不得自行转写或猜测。校验器会核对 `explained_name_form` 或官方对应的 `canonical_name_form` 是否出现在目标名称列。相同拉丁拼写跨多列时，优先有依据的原始/主要命名市场列；只有无法区分时才以 `en` 列作为回退锚点。展开文案随界面语言变化，但入口固定在同一个名称列且只出现一次。若官方只解释名称的一部分，简述须限定范围；无法确认解释、词形对应或语义所属语言时，不添加释义。

`segment`, `body_style`, and `powertrain` reference IDs defined in `data/motorcycle_classes.json`.

## 数据政策 / Data Policy

- 数据来源：官方品牌档案、维基百科（英/中/日）、公开参考资料 / Data is sourced from official brand archives, Wikipedia (EN/CN/JA), and public references.
- 每个条目标记为 `verified`（已核实）或 `pending`（待复核，见 `data/pending_verification.json`）/ Each entry is flagged `verified` (confirmed) or `pending` (to be reviewed, see `data/pending_verification.json`).

## 参与贡献 / Contributing

参见 / See [CONTRIBUTING.md](docs/CONTRIBUTING.md)。

## 许可证 / License

[CC BY-SA 4.0](LICENSE) — 完整许可证文本见 `LICENSE` 文件 / See the full license text in `LICENSE`.

## 免责声明 / Disclaimer

参见 / See [DISCLAIMER.md](docs/DISCLAIMER.md).

## 开发与维护文档 / Maintainer documentation

[文档索引 / Index](docs/README.md) · [开发与验证 / Development](docs/DEVELOPMENT.md) · [官网维护 / Website](docs/WEBSITE.md)。

官网源码统一位于 `website/`；`docs/` 仅保存维护文档，权威数据目录保持原有结构。
