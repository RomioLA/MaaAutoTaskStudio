# P1 验收标准

## 第一闭环：点击录制

通过标准：

1. GUI 能启动。
2. 能用窗口标题关键词找到目标窗口。
3. 点击目标窗口 2-3 次后，能生成 trace 目录。
4. `events.jsonl` 每次点击一行 JSON。
5. 每行 JSON 至少包含：
   - `screen_xy`
   - `window_relative_xy`
   - `window_title`
   - `window_rect`
   - `pre_screenshot`
   - `post_screenshot`
   - `crop`
6. `screenshots` 目录有点击前/后截图。
7. `crops` 目录有点击附近裁剪图。
8. `validate_trace.py` 通过。

## 第二闭环：steps.json 草稿

通过标准：

1. `events_to_steps.py` 可以读取 `events.jsonl`。
2. 可以生成 `steps.json`。
3. 每个点击事件对应一个 step 草稿。
4. step 里保留 crop、窗口相对坐标、建议元素 id。

## 第三闭环：elements.json 人工雏形

通过标准：

1. `annotate_elements_gui.py` 可以打开 trace。
2. 可以逐个查看 crop。
3. 可以填写元素 id/name/用途。
4. 可以保存 `elements.json`。

## 本阶段不验收

- 不验收 OCR 自动识别质量。
- 不验收模板匹配质量。
- 不验收 Maa Pipeline 导出。
- 不验收回放点击。
- 不验收 vivo 手机坐标映射。
