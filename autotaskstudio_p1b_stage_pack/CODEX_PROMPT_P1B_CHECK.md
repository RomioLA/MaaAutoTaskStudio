你现在接手的是 AutoTaskStudio 的 MaaLab 实验项目，不是正式主项目。

项目路径：
D:\codex\MaaLab\MaaLeigodMvp

我为了节约 Codex 额度，已经让 ChatGPT 网页端写好了 P1-B 小工具包，并把文件复制进项目了。你这轮不要大改代码，不要重构，不要进入 P2，不要生成 Maa Pipeline，不要做 UI 级自动验证。

当前阶段：
P1-B：元素标注与识别候选。

已有 P1-A trace：
1. 雷神窗口：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_195736
2. vivo 手机投屏：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145

新加入的文件应该是：
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate.py
D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_USAGE.md

请你只做以下事情：
1. 检查这些文件是否放在正确位置。
2. 快速阅读脚本，确认没有明显路径错误、语法错误、危险操作。
3. 不要点击真实窗口，不要做 UI 级验证。
4. 运行纯文件级验证命令即可：
   - python -m py_compile .\tools\p1b_common.py .\tools\p1b_build_candidates.py .\tools\p1b_finalize_annotations.py .\tools\p1b_validate.py
5. 如果语法通过，再用 vivo trace 跑一次：
   - python .\tools\p1b_build_candidates.py --trace ".\traces\trace_20260602_201145"
6. 如果已经生成过文件导致拒绝覆盖，不要乱删。先告诉我，让我决定是否加 --overwrite。
7. 运行结束后告诉我：
   - 是否 py_compile 通过
   - 是否生成 trace\trace_20260602_201145\p1b\review.html
   - 是否生成 elements_candidates.json
   - 是否有 warning
   - 下一步我应该人工改哪个文件

重要规则：
- UI 级验证优先由我手动做，Codex 主要负责写代码/改文件/告诉我怎么验收。
- Codex 只有在必要时，说明原因并得到我同意后，才做 UI 级验证。
- 我编程基础不强，命令必须说明在哪个目录运行，或者给绝对路径。
- 不要一次性做完整平台。
- 不要引入大型依赖。
- 不要修改第三方框架源码。
- 所有未知大输出命令必须限制输出长度。
- 每次改动要说明改了哪些文件。
- 优先保留可运行状态。
