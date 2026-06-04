# MaaAutoTaskStudio

这是 AutoTaskStudio 的 MaaFramework 本地实验项目，基于 MaaPracticeBoilerplate 和 MaaFramework Windows 运行包做最小验证。

当前阶段是 P1/P2 前的实验验证，重点是确认项目结构、资源加载、P1/P1-B 辅助工具、候选标注和 MaaFramework 最小运行链路。这里还不是正式自动化任务仓库，也不代表 P2 已进入真实执行阶段。

## 当前内容

- `assets/interface.json`: Maa PI V2 接口配置。
- `assets/resource/pipeline/`: MaaFramework pipeline 实验配置。
- `assets/resource/image/`: 可提交的最小模板/示例图片资源。
- `docs/`: P1/P1-B 阶段说明、交接记录和下一步记录。
- `tools/`: P1/P1-B 候选生成、标注、校验和轻量运行辅助脚本。
- `run_maa_task.ps1`: 本地 MaaFramework 最小运行入口。
- `PROJECT_CONTEXT.md` / `AGENTS.md`: 当前实验边界和协作约束。

## 不纳入仓库

本仓库不提交本机运行包、日志、trace、截图/crop、OCR 模型、虚拟环境、缓存、账号信息或任何本地隐私配置。需要运行时，请在本机重新放置 MaaFramework 运行包和 OCR 模型，并按 `.gitignore` 保持这些文件只存在于本地。

## 验证边界

默认只做文件级和命令级验证。涉及真实窗口、GUI 点击、录制器、截图或长时间交互式验证时，应由使用者手动执行，或在明确同意后再由 Codex 执行。
