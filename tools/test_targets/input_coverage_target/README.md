# AutoTaskStudio Input Coverage Target v0.1.3

本地“录入能力测试靶场”。

v0.1.3 更新：

- 保留 v0.1.1 的拖拽修复：点“拖我”文字也能拖。
- 增加 Tab 页面，避免测试项太多挤在一个窗口。
- 增加页面变化幅度测试：
  - 小变化：只改计数/状态文字
  - 中变化：展开局部面板
  - 大变化：切换首页/详情页
  - 位置变化：同一目标移动
  - 内容刷新：列表文字大幅变化
- 增加 OCR 文本区、颜色状态块、ROI 重复文字、表格行、动态出现、延迟启用、遮挡面板。
- 保留 `open_input_target.cmd`，可以双击打开。

## 安装

```powershell
powershell -ExecutionPolicy Bypass -File ".\install_autotaskstudio_input_target.ps1" -ProjectRoot "D:\codex\MaaLab\MaaLeigodMvp"
```

安装脚本只复制文件，不运行 MaaPiCli，不点击任何真实窗口。

## 非代码打开方法

打开：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
```

双击：

```text
open_input_target.cmd
```

## PowerShell 启动方法

在项目根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\tools\test_targets\input_coverage_target\run_input_target.ps1"
```

窗口关键词：

```text
AutoTaskStudio Input Coverage Target
```


## v0.1.3

- 将双击打开文件改为 ASCII 文件名 `open_input_target.cmd`，避免 Windows PowerShell 中文文件名编码问题。
