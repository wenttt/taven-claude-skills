# SREAI · Onyx 07

424 个功能，27 个分类。下载后在现代浏览器打开 demo.html，搜索中英文名称、切换背景、复制内联 SVG 或下载 SVG 和 PNG。浏览器需支持 DecompressionStream。

| 风格 | 浅底 | 深底 | 用途 |
| --- | --- | --- | --- |
| Line | 石墨黑 #202534 | 暖白 #F6F8FC | 导航与操作 |
| Duotone | 炭灰与雾青灰 | 珍珠白与浅石青 | 选中态与分组 |
| Chroma | 墨黑与干邑棕 | 象牙白与香槟金 | 模块入口 |

- 以 line/svg/home.svg 和 chroma/svg/light/home.svg 为路径示例。20px 及以上用 svg，小尺寸请将 svg 目录名替换为 16px。双色与彩色图标分别提供 light 和 dark 两种背景适配版。
- Line 采用 currentColor，内联后可随文字颜色切换。外部 img 不继承网页文字颜色，需要固定颜色时请从预览下载。只显示图标的按钮应配置可读标签，故障等级需同时提供文字。
- 保留 web/icons.json 和 chroma/svg/outline 兼容路径，后者与 line/svg 相同。精灵图标的 ID 为 sreai- 加英文名称。
- 系列基于 24 × 24 画布重新绘制。source 目录内含独立的几何定义、名称表和生成脚本，可使用 Python 3 在空目录中运行 python source/forge.py 生成 SVG。运行前请将 names.json 放在当前目录，或直接在 source 目录中运行 python forge.py。生成脚本不需要外部图标库。
