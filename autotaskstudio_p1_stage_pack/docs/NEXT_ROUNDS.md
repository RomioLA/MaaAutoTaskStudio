# 后续闭环建议

## Round 1：本机兼容验证

只验证：

- 依赖安装
- 窗口探测
- GUI 启动
- 点击记录
- trace 校验

## Round 2：修复截图和坐标问题

可能问题：

- 多屏幕 DPI 缩放导致坐标偏移
- vivo 投屏窗口黑边导致相对坐标包含边框/工具栏
- mss 截图区域与 Win32 窗口矩形略有偏差
- 管理员权限影响全局鼠标监听

只修这些，不加新功能。

## Round 3：元素标注

基于 crop 人工生成 elements.json。

不要做完整视觉编辑器，只做：

- crop 预览
- 元素 id/name
- kind
- template/fixed_point 候选
- 保存 elements.json

## Round 4：等待元素和 OCR/模板候选

在 elements.json 稳定后再做：

- OCR 候选
- TemplateMatch 候选
- Wait Exists
- Wait Gone
- 识别测试按钮

## Round 5：Maa Pipeline 草稿

等 events、steps、elements 三件套稳定后，再开始 Maa Pipeline 导出。
