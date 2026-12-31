# Portfolio-Site 交付报告

最终结论为 PASS。静态站位于 D:/Google_agy/portfolio-site/site，尚未部署，未执行 git push，未接入付费服务。个人信息保留占位。测试与文档不属于发布内容。

## 文件清单

|路径|内容|
|---|---|
|README.md|预览、部署和复测命令|
|操作手册.md|换资料、免费发布和排错|
|DELIVERY_REPORT.md|本报告|
|site/index.html|首页、四项数据、四张项目卡、长文入口、工程信条|
|site/article-zcode-vs-p6.html|八项取舍和五路重放|
|site/article-author-control.html|版本、账单、知情与雷达|
|site/styles.css|双主题和响应式版式|
|site/shared.js|资料、主题及本地山脊绘图|
|site/profile.config.js|全站五项个人配置|
|site/widgets.js|排列枚举、顺序比较与账单计算|
|tests/test_portfolio_chrome.py|Python unittest、回环服务和 Node 内置 WebSocket 驱动的 Chrome DevTools 测试|

## 最终验证

- 三个脚本 node --check 通过，Python -B -m py_compile 通过。site 七个文件扫描 innerHTML、http://、https:// 均为 0。填写 GitHub 用户名后只生成主动点击的个人主页链接，无自动外部加载。
- 指定虚拟环境执行 python -B -m unittest tests.test_portfolio_chrome -v，最终 Ran 1 test in 3.642s，OK。一个测试内执行下表完整矩阵。每组均访问首页、架构文和作者控制文。

|入口|1440 × 900|390 × 844|
|---|---|---|
|本地回环 HTTP|3/3 通过|3/3 通过|
|file 双击模式|3/3 通过|3/3 通过|

- 12 组页面均验证浅色、键盘空格切深色、点击切回、页面宽度和相对链接目标。将链接解析后的地址及锚点与实际加载的页面及 ID 集合逐一比较。页面级 DevTools 记录 JS 异常 0、外部请求 0、横向溢出 0。手机为真 Chrome 模拟视口，未做手机硬件测试。
- 展开八项决策。四组环境各遍历 120 个不同选项，直返 119 失配，定序 120/120 通过。核对下一种循环、47.4% 与 90.0% 默认值、21,900 单位反例、重置以及三个方向键调节后的 2,010 单位。
- 初次合成 Enter 未触发预期主题变化。改用原生按钮空格键验证通过，未单独验收 Enter。中间轮退出 Chrome 时见回环空连接重置，改为正常关闭浏览器后最终复跑无报错。已调整手机介绍换行，截图放在键盘聚焦前。三张 PNG 经尺寸断言与人工目视检查。
- 临时配置与编译缓存放在 D:/NarrativeOS-runtime/temp/portfolio-tmp/。没有向 NarrativeOS 源码目录写入项目文件。

## 截图

|内容|像素|绝对路径|
|---|---|---|
|浅色首页|1440 × 900|D:/NarrativeOS-runtime/temp/portfolio-screenshots/portfolio-home-1440.png|
|第一篇重放组件|1440 × 900|D:/NarrativeOS-runtime/temp/portfolio-screenshots/portfolio-article-1440.png|
|手机首页|390 × 844|D:/NarrativeOS-runtime/temp/portfolio-screenshots/portfolio-mobile-390.png|

## 证据边界

沿用任务给出的本地实测数据，核对了本机 Harness Lab 缓存与重放实验源码。本轮重跑的是站点验收，未复跑上游全部基准。浏览器模拟用编号代表摘要，账单沿用实验权重，不代表货币扣款。19,604 为 Git 跟踪文件总数，ZCode 56/56 待测。零剧透是设计目标，真实连载仍需真人验证。
