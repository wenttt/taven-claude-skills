# SREAI · Intelligence Compass

以用户选定的蓝紫罗盘图为母稿。

- Original: 完整原始海报，含环境光晕；另附用户上传的参考图。
- SVG: 可编辑 Bézier 路径及渐变。图标、字标、横版/竖版组合、黑白单色均为透明背景。没有嵌入位图。
- PNG: original 为原图颜色经几何蒙版提取（移除背景光晕，1024px 为插值放大，不代表原始分辨率）；vector 为矢量重绘导出的透明 PNG。
- Web: 16–1024px、favicon.ico、favicon.svg、Apple Touch Icon。
- Motion: 呼吸 SVG、四态交互 HTML、深色背景 GIF。SVG/HTML 使用 CSS 呼吸、环形脉动与节点变化，并支持 prefers-reduced-motion。HTML 无外部依赖；可调用 window.setSREAIState('idle'|'thinking'|'answering'|'done')。

## 推荐使用
深色背景选择 logo-white；浅色背景选择 logo-black（字标颜色不同）；单色印刷选择 logo-mono-black / white。AI 头像使用独立图标；浏览器使用 favicon。

## 色彩
- 深墨 #080A17
- 鸢尾紫 #9755F7
- 靛蓝 #4059D8
- 冰青 #8EF3FF
- 白 #FFFFFF

矢量版为手工描摹与渐变近似，轮廓与光泽并非逐像素完全一致；透明提取版也会失去原始海报的背景光效。未做商标查重与生产环境集成测试。
