# SREAI / Aqua 03

424 个功能图标，三种风格，包含原 128 个英文标识和 296 个新增标识。打开 [demo.html](demo.html) 的本地副本可离线搜索、切换主题、复制 SVG、导出 SVG 或 PNG。请用支持 DecompressionStream 的现代浏览器。可通过 URL 的 #line、#chroma、#duotone 指定初始风格。

| 风格 | 适用位置 | 示例路径 |
| --- | --- | --- |
| Line 雾蓝线条 | 导航和常规操作 | [line/svg/agent.svg](line/svg/agent.svg) |
| Duotone 冰蓝填充 | 当前选项和关键流程 | [duotone/svg/light/agent.svg](duotone/svg/light/agent.svg) |
| Chroma 天青双色 | 工作台入口和功能卡片 | [chroma/svg/light/agent.svg](chroma/svg/light/agent.svg) |

### 接入

- 20px 及以上用 svg 目录。16px 用同层的 16px 目录。两者均采用 24 × 24 viewBox。小尺寸调整了笔画，少数图标还简化了内部细节。
- 彩色与双色按背景选择 light 或 dark。Line 推荐内联并使用 currentColor，浅底建议 #224765，深底建议 #E1F5FF。外部 img 不会继承页面颜色，可从预览页下载已写入颜色的版本。
- 名称和中文分类见每个风格的 web/icons.json。16px 的路径将索引中的 svg/ 替换成 16px/ 即可。兼容目录 chroma/svg/outline 对应 line/svg，小尺寸直接用 line/16px。
- 旧版两个 demo 入口均已更新。彩色精灵继续用 #sreai- 加英文标识。旧 line/original 已移出当前版本，历史素材可从 [上一版](https://github.com/wenttt/taven-claude-skills/tree/fa81c398228717db0aec974f76ee58117bd1cece/assets/sreai-icons) 取得。
- 图标按钮请加可读标签。严重程度与告警状态请同时配合文字标识。数据库和云服务图形表示功能，不代表官方商标。

### 来源与许可

[逐项来源](sources.json) · [Lucide 与 Feather 许可](LICENSE-Lucide.txt)。保留 Aqua 03 样稿，补充业务符号，通用图形基于 Lucide 1.8.0 调整。分发时请同时保留许可声明。
