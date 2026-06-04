# Trace Format

## manifest.json

```json
{
  "app": "AutoTaskStudio P1 Recorder",
  "version": "p1-stage-pack-0.2",
  "started_at": "2026-06-02T19:00:00",
  "target_keyword": "雷神加速器",
  "initial_window": {
    "hwnd": 123456,
    "title": "雷神加速器",
    "rect": [100, 100, 1200, 900]
  }
}
```

## events.jsonl

每行一个事件。

点击事件示例：

```json
{
  "type": "mouse_click",
  "button": "left",
  "index": 1,
  "time": "2026-06-02T19:00:01.123456",
  "screen_xy": [800, 500],
  "window_relative_xy": [700, 400],
  "window_title": "雷神加速器",
  "window_hwnd": 123456,
  "window_rect": [100, 100, 1200, 900],
  "pre_screenshot": "screenshots/click_0001_pre.png",
  "post_screenshot": "screenshots/click_0001_after.png",
  "crop": "crops/click_0001_crop.png",
  "crop_box_in_window": [620, 320, 780, 480],
  "post_delay_ms": 300
}
```

## steps.json 草稿

```json
{
  "version": 1,
  "source_trace": "trace_20260602_190000",
  "steps": [
    {
      "id": "step_0001",
      "type": "click",
      "name": "Click recorded point 1",
      "target": {
        "suggested_element_id": "element_click_0001",
        "window_relative_xy": [700, 400],
        "crop": "crops/click_0001_crop.png"
      },
      "source_event_index": 1
    }
  ]
}
```

## elements.json 雏形

```json
{
  "version": 1,
  "elements": [
    {
      "id": "element_click_0001",
      "name": "待命名元素",
      "kind": "button",
      "roi": [620, 320, 160, 160],
      "recognizers": [
        {
          "type": "template",
          "image": "crops/click_0001_crop.png",
          "threshold": 0.82
        },
        {
          "type": "fixed_point",
          "window_relative_xy": [700, 400]
        }
      ],
      "action_point": "recorded_click"
    }
  ]
}
```
