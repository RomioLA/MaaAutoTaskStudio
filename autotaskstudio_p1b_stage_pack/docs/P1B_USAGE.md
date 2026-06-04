# AutoTaskStudio P1-B 使用说明

本包用于 AutoTaskStudio / MaaLab 实验项目的 P1-B：**元素标注与识别候选**。

当前目标不是进入 P2，也不是生成 Maa Pipeline，而是基于已有 trace 生成：

- `elements_candidates.json`：自动候选，给人看的初稿
- `review.html`：浏览器查看 crop 和点击信息
- `elements_annotated.json`：你人工编辑后的标注
- `elements.json`：正式元素库
- `steps_p1b.json`：引用元素 id 的结构化步骤

## 0. 这些词是什么意思

**trace**：一次录制留下来的完整记录文件夹。  
例如：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145
```

里面通常有：

```text
events.jsonl
screenshots\
crops\
steps.json
```

**crop**：点击点附近的小截图，用来观察你当时点了哪个按钮或图标。

**ROI**：识别区域，格式是：

```json
[100, 200, 80, 60]
```

意思是：从 x=100、y=200 开始，宽 80、高 60 的矩形区域。  
ROI 的作用是让后续识别只在这一块找，减少误识别。

**template**：图片模板匹配候选。简单理解就是“拿 crop 这张小图去截图里找相同图案”。

**fixed_point**：固定点兜底。识别失败时，至少还知道当时点击的是哪个坐标。它不如 template/OCR 稳，但适合作为 P1-B 阶段的保底信息。

## 1. 文件放到哪里

把本包里的文件复制到项目根目录：

```text
D:\codex\MaaLab\MaaLeigodMvp
```

复制后应该是：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate.py
D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_USAGE.md
```

也可以运行包内的 `install_p1b_files.ps1` 自动复制。

## 2. 进入项目目录

打开 **管理员 PowerShell**。

推荐先进入项目根目录：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
```

后面的命令都默认在这个目录运行。

## 3. 生成候选

以 vivo 手机投屏 trace 为例：

```powershell
python .\tools\p1b_build_candidates.py --trace ".\traces\trace_20260602_201145"
```

成功后会生成：

```text
traces\trace_20260602_201145\p1b\review.html
traces\trace_20260602_201145\p1b\elements_candidates.json
traces\trace_20260602_201145\p1b\p1b_report.md
```

打开这个文件查看 crop：

```powershell
Start-Process ".\traces\trace_20260602_201145\p1b\review.html"
```

## 4. 复制并人工标注

先复制一份：

```powershell
Copy-Item ".\traces\trace_20260602_201145\p1b\elements_candidates.json" ".\traces\trace_20260602_201145\p1b\elements_annotated.json"
```

然后用 VSCode、记事本或其他编辑器打开：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145\p1b\elements_annotated.json
```

主要改这些字段：

```json
"id": "game_card_nikke",
"name": "妮姬游戏卡片",
"kind": "button",
"action": "click",
"roi": [100, 200, 160, 120]
```

不确定的字段可以先不改。  
`recognizers` 里的 `template` 和 `fixed_point` 可以先保留。

## 5. 生成正式 elements.json 和 steps_p1b.json

```powershell
python .\tools\p1b_finalize_annotations.py --trace ".\traces\trace_20260602_201145"
```

成功后会生成：

```text
traces\trace_20260602_201145\p1b\elements.json
traces\trace_20260602_201145\p1b\steps_p1b.json
```

## 6. 验证

```powershell
python .\tools\p1b_validate.py --trace ".\traces\trace_20260602_201145"
```

看到类似下面内容就算通过：

```text
[OK] elements.json exists
[OK] steps_p1b.json exists
[OK] every step has a valid element_id
[OK] every element has template or fixed_point
[OK] P1-B validation passed
```

## 7. 如果要测试雷神 trace

同样在项目根目录运行：

```powershell
python .\tools\p1b_build_candidates.py --trace ".\traces\trace_20260602_195736"
```

后续步骤一样，只是把 trace 文件夹名换成：

```text
trace_20260602_195736
```

## 8. 注意事项

本阶段不要做：

- 不要生成 Maa Pipeline
- 不要点击真实雷神/vivo 窗口
- 不要做 UI 级自动验证
- 不要重构 recorder
- 不要引入大型依赖
- 不要接 OCR 模型

P1-B 的任务只是把已有录制结果整理成“人能标注、AI 能继续处理”的中间层。
