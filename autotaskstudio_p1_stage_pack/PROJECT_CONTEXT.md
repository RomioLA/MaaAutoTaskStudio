# AutoTaskStudio P1 Context

AutoTaskStudio 是示教式自动化脚本生成器。

长期目标：

```text
用户手动演示
  ↓
events.jsonl 原始事件
  ↓
elements.json 元素库
  ↓
steps.json 结构化步骤
  ↓
Maa Pipeline / Playwright / Python / Win32 / ADB 等后端
```

当前阶段不是正式主项目，而是 P1 实验：

- 自动点击记录
- 点击前后截图
- 点击区域裁剪
- 圆点/圈选/等待/OCR/模板候选的前置数据基础

已完成 MaaFramework 阶段 0：

- MaaFramework v5.10.5
- MaaLeigodMvp 已能运行
- 雷神窗口 Win32 controller 已连接
- `DXGI_DesktopDup_Window` 可截雷神窗口
- OCR 已识别 `妮姬：胜利女神`
- 管理员 PowerShell 后点击成功
- MaaPiCli stdout 不能作为成功判断，必须看 maafw.log

现在进入 P1，不再继续零散 Maa smoke test。

## 当前 P1 的最小成功

只要能稳定生成下面结构，就算 P1 录制底座成立：

```text
traces/trace_YYYYMMDD_HHMMSS/
├─ manifest.json
├─ events.jsonl
├─ screenshots/
├─ crops/
├─ steps.json          # 可由 events_to_steps.py 生成
└─ elements.json       # 可由 annotate_elements_gui.py 人工标注生成
```

## P1 本机验证记录

- 2026-06-02：雷神加速器窗口 P1 Recorder MVP 在管理员 PowerShell 下通过。
- 验证 trace：`D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_195736`
- 已验证点击事件、窗口相对坐标、点击前后截图、crop、`validate_trace.py` 和 `steps.json` 生成链路。
- 中文窗口标题乱码属于后续可读性问题，不阻塞 P1 验收。

## vivo 投屏窗口

vivo 办公套件手机投屏窗口是第二个实验对象。

第一版只做：

- 找到 Win32 窗口
- 记录窗口内相对点击坐标
- 保存投屏窗口截图/crop

暂时不做：

- ADB
- 手机坐标映射
- 多分辨率换算
- 自动回放手机点击
