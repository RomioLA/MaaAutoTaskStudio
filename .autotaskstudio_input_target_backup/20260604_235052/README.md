# AutoTaskStudio Input Coverage Target v0.1.0

本地“录入能力测试靶场”。

覆盖：
- click
- double click
- right click
- long press
- wheel / scroll
- text input
- wait / delayed UI change
- checkbox / radio / combobox
- drag/drop
- OCR 友好标签，例如“胜利女神”“开始加速”

## 安装

从包目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\install_autotaskstudio_input_target.ps1" -ProjectRoot "D:\codex\MaaLab\MaaLeigodMvp"
```

安装脚本只复制文件，不运行 MaaPiCli，不点击任何真实窗口。

## 启动

在项目根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\tools\test_targets\input_coverage_target\run_input_target.ps1"
```

窗口标题：

```text
AutoTaskStudio Input Coverage Target v0.1.0
```

Recorder 里可以用关键词：

```text
AutoTaskStudio Input Coverage Target
```
