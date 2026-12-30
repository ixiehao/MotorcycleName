# MotorcycleName 官网维护

[文档索引](README.md) · [开发指南](DEVELOPMENT.md)

## 源码与发布产物

- 官网源码：[`website/`](../website/)，包含页面、推广脚本、robots 与 sitemap。
- 公开地址：https://ixiehao.github.io/MotorcycleName/
- 完整数据：`dist/motorcycle-names-database.json`。
- 预览生成器：`scripts/build_pages_preview.py`。
- 语言页与 Markdown 生成器：[`scripts/build_pages_languages.py`](../scripts/build_pages_languages.py)。
- AI 检索入口：[`website/llms.txt`](../website/llms.txt) 指向四语 `.md` 镜像；robots 放行常规与 AI 搜索抓取，sitemap 列出四语 `.html` 地址及 `hreflang` 互指。
- 部署工作流：[`deploy-pages.yml`](../.github/workflows/deploy-pages.yml)。

`docs/` 仅放维护文档。权威数据与生成数据保留原位置，部署时组合到临时 `_site/`，不在 `website/` 复制一份手工维护的数据。

## 图片与分享卡

`website/assets/` 是 Pages 会一并发布的公开图片目录。根 README 与官网共用此目录内的资源；不要为同一语言、同一内容重复导出图片。

| 资源 | 用途 | 尺寸与格式 | 体积 |
| --- | --- | --- | --- |
| `assets/banner.jpg` | 旧的 GitHub Raw 外链兼容资源，保留 | 1280 × 640 JPEG | 164,823 B |
| `website/assets/motorcycle-name-banner.webp` | README 横幅 | 1200 × 600 WebP | 96,022 B |
| `website/assets/motorcycle-name-share.png` | Open Graph / X 分享卡 | 1200 × 630 PNG（无损） | 573,186 B |

- 根 README 目前是中英双语，未维护独立的语言版 README；其横幅使用同一张公开 WebP。若新增语言版 README，应继续复用该语种对应的公开图片，而非复制二进制文件。
- 分享卡以 Pages 的绝对 HTTPS URL 提供，并在页面中声明 `og:image`、MIME、宽高、替代文字和 `twitter:image`。界面语言切换会同步更新分享卡替代文字；卡片本身保持多语、语言中立的产品标题。
- `scripts/build_pages_languages.py` 在发布目录生成 `en.html`、`zh-CN.html`、`zh-TW.html`、`ja.html` 与同名 `.md` 镜像，从 `promotion.js` 读取标题、描述、导语与信任说明，写入各语言的静态分享元数据、`hreflang`、canonical、`<link rel="alternate" type="text/markdown">` 与 `<link rel="describedby" type="text/plain" href="…/llms.txt">`，并把语言导航的 `aria-current` 落到当前语言。分享时使用这些地址；旧 `?lang=` 链接在浏览器中跳转，静态托管无法为旧查询链接向不执行脚本的抓取器提供不同元数据。
- 当前首页首屏与正文没有位图：品牌标识均为内联 SVG 或 `tabler-icons.svg` 精灵，故没有不必要的首屏图片请求。后续加入首屏主图时，必须声明 `width`、`height`，使用 `fetchpriority="high"`；首屏以下的 `<img>` 使用 `loading="lazy" decoding="async"`。

## 界面图标

官网固定使用 Tabler Icons Outline **v3.57.0** 的六个图标，仅打包实际用到的路径：`motorbike` 为项目标识，`brand-github` 链接源码，`search` 表示搜索，`database` 表示资料概览，`chevron-down` 展开筛选选项，`file-info` 链接数据说明。上游路径与 MIT 许可见 [`THIRD-PARTY-NOTICES.md`](../website/THIRD-PARTY-NOTICES.md)。更新版本时同步精灵、favicon、许可说明和资源版本参数。

界面中的装饰 SVG 不进入辅助功能树；手机端纯图标的 GitHub 链接保留各语言辅助功能名称。图标按位置显示为14–24px，页眉项目标识使用透明背景。当前网站采用固定浅色主题；验收同时检查系统浅色和深色偏好下的呈现。

## 本地预览

以下命令从仓库根目录运行，验证数据与官网后通过临时目录启动本地预览：

```sh
python3 scripts/maintain.py preview
```

打开 <http://127.0.0.1:8000/>，按 Ctrl+C 停止临时预览。也可用 `python3 scripts/maintain.py check --site-dir _site` 生成可单独检查的官网目录（目标目录须不存在）。

原有分步预览方式仍可使用；先按[开发指南](DEVELOPMENT.md)确认生成数据存在并与源数据一致：

```sh
mkdir -p _site/data
cp -R website/. _site/
cp dist/motorcycle-names-database.json _site/data/motorcycle-names-database.json
python3 scripts/build_pages_preview.py dist/motorcycle-names-database.json _site/data/motorcycle-names-preview.json
python3 scripts/build_pages_languages.py _site
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

打开 <http://127.0.0.1:8000/>。`_site/` 是可再生成的本地产物，不提交。直接服务 `website/` 时可能缺少本地数据；不能只依赖远程回退判断预览成功。复用预览目录前检查其中是否有旧页面遗留。

## 验证

```sh
node --check website/app.js
node --check website/promotion.js
git diff --check
```

检查英语、简体中文、繁体中文、日语，品牌筛选、搜索、状态、清空条件和窄屏。确认预览 JSON 与完整 JSON 均返回成功，并抽查实际数据；检查页面控制台无错误。

## 发布

Pages 使用 **GitHub Actions**。工作流监听官网、权威数据、分发数据、维护脚本及自身配置。验证阶段生成并上传 `_site/`；部署阶段直接使用该产物。公开地址不增加 `website/`。

发布后的 `readback` 作业使用 verify 阶段记录的文件 SHA-256，逐一检查正式站包含的所有文件及站点根地址，HTTP 200 且内容一致才通过。暂时获取不到或内容过期的文件会有限重试；失败时可在站点同步后单独重跑 readback 作业。

在干净检出中也可执行同一回读（依赖 `curl`，会先生成并验证本地站点，再通过 HTTPS 访问公开官网）：

```sh
python3 scripts/maintain.py readback
```

取得发布授权后推送；部署完成再回读官网、语言与搜索功能、数据请求、robots 和 sitemap。源码移动不需要重发数据库版本或更改数据许可。
