# 检定、骰组与成长 UI（2026-09-23）

已在唯一正式工程 `E:\RenpyProject\ReMemorial` 实施。核心数值、判定概率、奖励应用函数、剧情调用顺序、字体、HUD 与手机源代码未修改；未提交或推送。

## 交互与排版

- 检定左列选骰，右列固定显示目标值、精力成本、允许/必选属性及真实参与骰组。两列共享上边界，底部确认位置固定。重复属性骰带顺序编号，满额时明确提示先移除一颗；不可用骰说明封印或属性不符。
- 确认弹层可取消或按 Esc 返回调整。投掷与结果显示全部参与骰，点数列共用基准线。结果以 core 的骰组倍率、总值倍率、修正和最终值分项显示，移除了忽略倍率的“至少还需要投出”提示。
- 骰组保留既有陈列美术与动画；详情对应项有选中标记，底部说明单击/再次点击行为。成长页明确每 6 点在小休转为奖励，并说明本页只查看、结算仍在原流程。
- 奖励卡、目标骰、目标面均先选择再确认；骰型和面值显示可确定的前后变化，随机部分仍用真实规则描述。取消/Esc 清除当前步骤的暂选；沿用原有卡牌 → 骰子 → 骰面顺序，不引入新的跨步骤返回状态。确认前不消费待结算次数、不改骰池。
- 浅纸色、深色字、窄分隔线与原 UI 字体；没有增加素材、图标库、字体、持久字段或新的系统抽象。

## 展示准确性与兼容

预览复制随机数生成器状态，枷锁骰的自动纳入不会推进正式随机序列；实际投掷仍由原 core 执行。预览直接调用现有选骰和费用规则。起床入口已传入情绪修正后的上限，展示使用与 `perform_wake_check` 相同的基础 spec，避免抑郁状态把 2 颗再次减为 1 颗。

即时检定返回字典仅补充 `_result`，保留原键；结果界面仍兼容没有该键的旧数据。存档模型不变。原生 call-screen 读档会重新开始未确认的选骰，已验证角色状态未提前结算且能继续完成检定。数值回滚及旧存档转换回归通过。

## 变更位置

- `game/screens_attribute_checks.rpy`：检定选择、确认、投掷、结果与局部样式。
- `game/opening_stats.rpy`：只读费用预览与真实结果对象接入。
- `game/systems/rm_dice_view.py`：纯展示选骰预览和确定性成长比较。
- `game/systems/rm_test_schedules.rpy`：替换原有成长选择屏，结算函数保持原样。
- `game/ui/rm_dice_collection.rpy`：选中指示、操作提示、成长说明。
- 新增 `game/tests/check_growth_ui.rpy`、`tests/test_check_growth_view.py`；更新既有成长点击测试及旧布局静态断言。

旧 UI 测试入口使用新的检定/成长选择界面，仍保留测试退出按钮；行动菜单原皮肤保留。所有新增场景只放在 `game/tests`，不进入正式剧情。

## 验收

Python 全套 **245 项通过**。Ren’Py 8.5.3 lint 通过；只剩工程原有的 `im.Scale` 过时提示。

运行使用独立 savedir，RENPY_HIGHDPI=1，真实 GL2 渲染；仅停止本任务启动的测试进程。**37 个运行用例、607 条断言通过**：

| 套件 | 用例 | 断言 | 结果 |
|---|---:|---:|---|
| check_growth_ui | 12 | 93 | 通过 |
| dice_growth | 4 | 31 | 通过 |
| sleep_cycle | 3 | 46 | 通过 |
| dice_collection | 6 | 123 | 通过 |
| hud_flat | 6 | 156 | 通过 |
| status_hud | 3 | 129 | 通过 |
| numeric_rollback | 3 | 29 | 通过 |

覆盖即时/混合属性检定、每枚落点与低情绪倍率、精力不足、长骰面滚动、抑郁起床两骰/免费成本、鼠标与键盘确认、Esc/取消、选骰存读档、成长确认前后数据、骰库筛选/翻页/展开/动画、HUD 与数值回滚。720p 新界面测试关闭动画偏好，1080p/1440p 保留动画。

三种真实截图尺寸均核对为 2560×1440、1920×1080、1280×720。日志在同名证据目录中，其他中间截图与原文件备份留在 `E:\ChatGPT\Temp\rememorial-check-dice-upgrade-ui`。

复现命令（从工程根目录执行；测试自行保存截图至上述任务临时目录）：

```powershell
python -m unittest discover -s tests
$env:RENPY_HIGHDPI='1'
& 'E:/renpy-8.5.3-sdk/lib/py3-windows-x86_64/python.exe' 'E:/renpy-8.5.3-sdk/renpy.py' 'E:/RenpyProject/ReMemorial' test check_growth_ui --overwrite-screenshots --savedir 'E:/ChatGPT/Temp/rememorial-check-dice-upgrade-ui/saves'
```

## 720p 实际界面

### 检定选择

![检定选择](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/check-selected.png)

### 检定结果

![检定结果](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/check-result.png)

### 成长奖励

![成长奖励](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/growth-cards.png)

### 骰型比较

![骰型比较](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/growth-die.png)

### 骰面比较

![骰面比较](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/growth-face.png)

### 骰组陈列

![骰组陈列](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/dice-collection.png)

### 成长进度

![成长进度](E:/RenpyProject/ReMemorial/docs/implementation/check-dice-growth-ui/1280x720/dice-growth.png)

