<div align="center">

# 心灵鸡汤

**Soul Quotes Archive**

收藏阅读与看番途中，那些让人停留的话。

[开始阅读](https://sakuraloveforever.github.io/soul_quotes_archive/) · [语录原文](心灵鸡汤.md) · [本地运行](#本地运行)

</div>

<br>

[![蕾姆深蓝主题页面预览](assets/preview.png)](https://sakuraloveforever.github.io/soul_quotes_archive/)

## 留住共鸣，安静阅读

- **按作品收藏** — 冰菓、龙族、CLANNAD、紫罗兰永恒花园……分类折叠，目录直达。
- **沉浸式阅读** — 蕾姆深蓝配色、细腻动效，适配桌面与移动端，支持键盘操作与减少动态效果。
- **用 Markdown 记录** — 编辑一份文档，刷新即可更新；支持引用与 Obsidian Callout，无需构建。

## 本地运行

安装 Python 3，在项目目录运行：

```bash
python serve.py
```

Windows 也可双击 `打开网页.cmd`。浏览器会自动打开页面，保持命令窗口开启即可。

修改 [心灵鸡汤.md](心灵鸡汤.md) 后刷新页面。请通过本地服务访问，直接打开 `index.html` 无法读取语录文件。

## 发布

在仓库 **Settings → Pages** 中选择 **Deploy from a branch**，指定发布分支与 **`/(root)`**。

保留 `index.html`、`marked.min.js`、`心灵鸡汤.md`、`assets/` 和 `.nojekyll`。之后只需将更新的 Markdown 提交到发布分支，等待部署完成。

<details>
<summary>开发与测试</summary>

<br>

纯静态页面，使用 HTML、CSS、原生 JavaScript 与本地 [marked.js](https://marked.js.org/)。Google Fonts 不可用时回退系统字体。

- `index.html` — 页面与交互
- `心灵鸡汤.md` — 语录内容
- `assets/` — 插画与预览
- [设计规范](design-system/soul-quotes-archive/MASTER.md) — 视觉与动效约定

```bash
node tests/load-content.test.cjs
python tests/motion_browser_test.py
```

内容测试需要 Node.js；浏览器测试需要 Python 环境已有 `playwright`，并安装 Google Chrome。测试使用临时服务与无头浏览器，不读取个人浏览器配置。

检查覆盖内容加载、分类动效、目录与阅读进度、响应式布局、键盘焦点及减少动态效果。可用 `--artifacts 路径` 保存截图，或用 `--baseline-index 原版HTML路径` 对照原版；截图不替代实际视觉检查。

</details>

<details>
<summary>Star History</summary>

<br>

<a href="https://www.star-history.com/?repos=SakuraLoveForever%2Fsoul_quotes_archive&type=date&legend=top-left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=SakuraLoveForever/soul_quotes_archive&type=date&theme=dark&legend=top-left" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=SakuraLoveForever/soul_quotes_archive&type=date&legend=top-left" />
    <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=SakuraLoveForever/soul_quotes_archive&type=date&legend=top-left" />
  </picture>
</a>

</details>
