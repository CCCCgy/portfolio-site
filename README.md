# Portfolio-Site ｜ Agent 工程手记

双击 [首页](site/index.html) 即可阅读。三页共用原生 CSS 和传统脚本，无构建、包安装、后端、CDN 或在线字体。页面用相对路径，可放在仓库子路径。Canvas 在本地绘制山脊图。

## 一分钟换资料

用 UTF-8 打开 [profile.config.js](site/profile.config.js)。只改引号里面的内容。name 是昵称，school 是学校，role 是求职方向，github 只写用户名，email 写愿意公开的地址。留空的联系方式显示为待填写。所有页面共用此文件。主题默认浅色，浏览器允许时在本地记忆，文件模式下不同页面可能独立保存。

## 发布静态站

发布根目录应直接包含 index.html、另两份 HTML、三个 JS 和一个 CSS。文档及 tests 不需要对外发布。

- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) 可将 site 内七个文件放在单独发布仓库 main 分支根目录，选择 Settings → Pages → Deploy from a branch → main → /(root)。如保留仓库完整结构，可在本目录先提交本地版本，配置对应远程 origin 后，用 Git 的 `git subtree push --prefix site origin gh-pages` 发布子树，再选择 gh-pages 根目录。该命令会写远端，仅供日后决定发布时使用。
- [Vercel](https://vercel.com/docs/builds/configure-a-build) 导入完整项目，根目录选 site，预设 Other，构建命令留空，输出用当前目录。
- [Cloudflare Pages](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/) 导入完整项目，框架选 None，构建命令可用 exit 0，输出目录 site。也可直接上传 site 内容。

发布后从首页进入两篇文章、刷新文章并返回首页，核对联系资料。若首页 404，先确认发布根目录是否能直接找到 index.html。

## 本机验收

仅测试使用本机 Chrome、Node 24、Python 3.12 及现有路径保护模块。测试用临时配置启动无头 Chrome，不使用日常浏览器配置。以下 PowerShell 命令适用于本机已核验的路径。

```powershell
Set-Location D:/Google_agy/portfolio-site
$env:TEMP=$env:TMP=$env:TMPDIR='D:/NarrativeOS-runtime/temp/portfolio-tmp'
$env:PYTHONPYCACHEPREFIX="$env:TEMP/pyc"
$py='D:/NarrativeOS/backend/.venv/Scripts/python.exe'
node --check site/profile.config.js
node --check site/shared.js
node --check site/widgets.js
& $py -B -m py_compile tests/test_portfolio_chrome.py
Get-ChildItem site -File | Select-String -Pattern 'innerHTML|https?://'
& $py -B -m unittest tests.test_portfolio_chrome -v
```

扫描预期无输出。验收会更新同名截图。详见 [报告](DELIVERY_REPORT.md)。
