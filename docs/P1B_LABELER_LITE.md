# P1-B Labeler Lite 使用说明

这是 AutoTaskStudio / MaaLab 实验项目里的一个小工具，只服务于当前 P1-B 阶段。

它的目标很简单：减少手动编辑 JSON 的痛苦。

## 它做什么

P1-B Labeler Lite 会打开一个 trace，并读取：

```text
<trace>\p1b\candidates_manifest.json
<trace>\p1b\elements_candidates.json
<trace>\p1b\actions_candidates.json
```

然后在 GUI 里显示每个 step：

- click step：显示 crop、screenshot、point、roi。
- gesture step：显示 start_crop、end_crop、direction、start_point、end_point。
- 允许填写或修改 `name`。
- 允许选择 `kind`。
- 允许选择 `action`：`click`、`swipe_left`、`swipe_right`、`swipe_up`、`swipe_down`、`wait`。

保存后会生成：

```text
<trace>\p1b\elements_annotated.json
<trace>\p1b\actions_annotated.json
```

如果原来已有这两个文件，会自动备份为 `.bak_yyyyMMdd_HHmmss`。

## 它不做什么

第一版故意不做这些：

- 不做 Maa Pipeline 导出。
- 不做 OCR。
- 不做 template 分数测试。
- 不做 ROI 拖拽框选。
- 不做真实窗口自动点击。
- 不做条件分支、倒计时、多页面状态。
- 不引入大型依赖。

## 安装

### 方式 A：在项目目录运行

先解压 zip，然后在 PowerShell 里运行：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File "<解压目录>\install_p1b_labeler_lite.ps1" -TargetDir "D:\codex\MaaLab\MaaLeigodMvp"
```

这里的“项目目录”就是：

```text
D:\codex\MaaLab\MaaLeigodMvp
```

### 方式 B：用绝对路径运行

```powershell
powershell -ExecutionPolicy Bypass -File "<解压目录>\install_p1b_labeler_lite.ps1" -TargetDir "D:\codex\MaaLab\MaaLeigodMvp"
```

安装后会得到：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_LABELER_LITE.md
```

## 打开 Labeler Lite

推荐从项目目录运行：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python .\tools\p1b_labeler_lite.py --trace ".\traces\trace_20260602_215943"
```

也可以用绝对路径：

```powershell
python "D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py" --trace "D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943"
```

## 手动验收步骤

1. GUI 能打开。
2. 左侧能看到 5 个 step。
3. gesture step 能看到 start_crop / end_crop / pre_screenshot / post_screenshot。
4. click step 能看到 crop / screenshot。
5. 修改某个 `name`，例如给 `gesture_002` 填一个名字。
6. 点击“保存 annotated”。
7. 检查下面两个文件是否生成：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p1b\elements_annotated.json
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p1b\actions_annotated.json
```

8. 保存后再运行 finalize / validate：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python .\tools\p1b_finalize_annotations_swipe.py --trace ".\traces\trace_20260602_215943"
python .\tools\p1b_validate_swipe.py --trace ".\traces\trace_20260602_215943"
```

预期：validate 仍然通过。允许出现 name 为空的 warning，因为当前阶段你已经判断这些 warning 可以暂时接受。

## 术语解释

- trace：一次录制留下来的完整记录文件夹，不是单个日志文件。里面通常有 `events.jsonl`、`screenshots`、`crops`、`p1b` 等内容。
- crop：围绕点击点或滑动点裁出来的小图，方便人工判断点到了什么。
- screenshot：操作前后保存的整张截图。
- ROI：Region Of Interest，识别区域。可以理解成“将来只在这块区域里找图”，减少误识别。
- template：模板图识别。现在通常就是拿 crop 当模板，之后在截图里找相似区域。
- fixed_point：固定坐标兜底。识别失败时，可以先按窗口坐标点击固定位置，但稳定性不如识别。
- gesture：滑动或拖拽动作，不是按钮元素。
