# 折光 01 · 交互阅读灯发布页

Visual Coding / 网站开发 / 产品发布页 / 专家

**直接体验**　下载并解压整个目录，在现代桌面浏览器中打开 [index.html](index.html)。无需构建、安装、联网或启动服务。拖动灯头橙色关节，或聚焦角度滑块后用方向键控制。调节可用桌宽，观察光斑越界提醒。页面为中文，所有尺寸为概念设计值。

**用作题目**　只向解题者提供 [委托和变更](brief.md) 及 [输入目录](inputs/)。输入含 [部件图](inputs/lamp.svg)、[尺寸与颜色](inputs/spec.json) 和 [文案](inputs/copy.md)。测试时请将参考成品、评分表和验证材料留在评测侧。

**用作参考答案**　index.html 包含全部布局、绘图和交互代码。页面内嵌部件图，后续改动输入文件不会自动重建页面。将 #angle=60&finish=clay&desk=50 加到地址末尾，刷新检查颜色和读数。此配置越过桌边 5.6 cm，点击调整会转到 71°。名称和尺寸为虚构，几何演示未模拟实际光学效果。

**复验**　按 [二元验收表](rubric.md) 逐项检查。可参照 [窄屏](verification/default-390.png) 和 [宽屏](verification/default-1280.png) 的浏览器完整页面截图。可选自动复测需要现成的 Python 3.10+、Playwright 和 Chrome。在项目根目录运行以下命令。

```text
python -X utf8 verification/test_page.py
```

[实测输出](verification/results.txt) 包含测试环境与结果。触摸通过浏览器模拟，非实体手机测试。自动检查不替代视觉检查。来源及 AI 训练、评测、改写许可见 [SOURCES.md](SOURCES.md)。
