# P1-A.5 / P1-B 滑动支持使用说明

这个包先不大改 recorder，而是增加一个过渡层：把当前 recorder 记录出来的两个相邻、距离较远的 click-like 事件合并为一个 `mouse_drag / swipe`。这样你可以继续录制，然后让 P1-B review 里看到 “swipe_left / swipe_right”等动作。

## 1. 安装

在本包解压目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install_p1a5_swipe_files.ps1 -ProjectRoot "D:\codex\MaaLab\MaaLeigodMvp"
```

这次为了降低风险，不覆盖旧的 P1-B 主脚本，而是新增带 `_swipe` 的工具：

```text
tools\p1a5_gesture_postprocess.py
tools\p1b_swipe_common.py
tools\p1b_build_candidates_swipe.py
tools\p1b_finalize_annotations_swipe.py
tools\p1b_validate_swipe.py
```

## 2. 重新录制

继续用你现在的 P1 recorder 重新录一条 trace，比如：

```text
滑动桌面 → 点击起点图标
```

得到新 trace 后，把下面命令里的 trace 名换成新的。

## 3. 先做滑动后处理

在项目根目录运行：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python .\tools\p1a5_gesture_postprocess.py --trace ".\traces\trace_20260602_201145" --auto --overwrite
```

生成：

```text
p1a5\events_p1a5.jsonl
p1a5\gesture_review.html
```

打开确认：

```powershell
Start-Process ".\traces\trace_20260602_201145\p1a5\gesture_review.html"
```

## 4. 生成带滑动支持的 P1-B 候选

```powershell
python .\tools\p1b_build_candidates_swipe.py --trace ".\traces\trace_20260602_201145" --overwrite
Start-Process ".\traces\trace_20260602_201145\p1b\review.html"
```

如果 `p1a5\events_p1a5.jsonl` 存在，它会优先读取这个事件流。

## 5. 标注

复制候选文件：

```powershell
Copy-Item ".\traces\trace_20260602_201145\p1b\elements_candidates.json" ".\traces\trace_20260602_201145\p1b\elements_annotated.json"
Copy-Item ".\traces\trace_20260602_201145\p1b\actions_candidates.json" ".\traces\trace_20260602_201145\p1b\actions_annotated.json"
```

动作标注在：

```text
p1b\actions_annotated.json
```

元素标注在：

```text
p1b\elements_annotated.json
```

## 6. finalize 和 validate

```powershell
python .\tools\p1b_finalize_annotations_swipe.py --trace ".\traces\trace_20260602_201145" --overwrite
python .\tools\p1b_validate_swipe.py --trace ".\traces\trace_20260602_201145"
```

成功后会有：

```text
p1b\elements.json
p1b\actions.json
p1b\steps_p1b.json
```

## 注意

如果 `gesture_review.html` 把两个普通点击误判成滑动，先不要继续，反馈给 ChatGPT 或 Codex。
