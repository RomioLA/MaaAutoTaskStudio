# AutoTaskStudio Input Coverage Checklist v0.1.2

## 结论：当前测试靶场还应覆盖什么

从通用 UI 自动化练习站、MaaFramework 能力、AutoTaskStudio 中间层三方面反推，优先覆盖这些能力：

### 1. 用户动作输入

- Click
- DoubleClick
- RightClick
- LongPress
- Drag
- Swipe
- Wheel / Scroll
- InputText
- Hotkey
- Wait
- WindowFocus

### 2. 控件类型

- Button
- Text / Label
- TextBox
- Checkbox
- Radio
- ComboBox / Dropdown
- List / Table
- Slider
- Canvas / Game UI
- Popup / Dialog
- Overlay
- Toast / Temporary Message

### 3. 识别策略候选

- OCR
- TemplateMatch
- FeatureMatch
- ColorMatch
- FixedPoint / DirectHit
- ROI
- Confirm Candidate
- State Candidate

### 4. 页面变化幅度

用于后续判断“是否应拆成新节点 / 新状态”。

- 小变化：只改状态文字、计数、局部数字，不应直接当成新页面。
- 中变化：局部面板展开、少量内容出现，可能是同一页面内状态变化。
- 大变化：整体布局、主标题、主要按钮都变化，应识别为新页面 / 新节点。
- 位置变化：同一目标移动位置，应考验 fixed point 的脆弱性。
- 内容刷新：列表文本大幅变化，但容器不变，应考验状态识别和 confirm 候选。

## v0.1.2 已覆盖

- click / double click / right click / long press
- text input
- wait / delayed UI change
- wheel / scroll
- drag/drop
- checkbox / radio / combobox / slider
- icon / TemplateMatch
- OCR text
- color/state block
- ROI duplicate text
- small / medium / large page change
- layout shift
- content refresh
- dynamic appear / delayed enable
- popup / overlay
- table/list row
