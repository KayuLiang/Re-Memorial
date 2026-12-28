# 原生主 HUD

剧情和行动选择已接入 [A+B 设计稿](../../art_exports/hud_mood_20261216/index.html)。字号按[项目统一规范](../../AGENTS.md)从 1920 × 1080 换算至 2560 × 1440 画布。

![医院首场对白，手机、药盒、背包未解锁，骰组和人物已开放](hud-hospital.png)

## 锁定与解锁

- 在 `story_1_1_2` 的时间转场后显示 HUD。右上角从左到右为手机、药盒、背包、骰组和人物。人物与骰组共用解锁条件，背包和药盒读取各自剧情标记，手机取决于背包内是否有手机。
- 锁定的旗帜统一标注「未解锁」，文字和锁头使用相同的暖灰色 `#c5c3b8`。锁定时无法点击或取得焦点。解锁后恢复米白色功能名称和图标，并启用交互。魔力预留槽也只显示锁头，锁定时隐藏星形。两处都不加载链条。
- 状态、生命和余额保持可见。余额与魔力沿用预留展示，未新增数值规则、解锁条件或存档字段。

## 运行时布局

| 文件 | 职责 |
| --- | --- |
| [rm_hud_flat.rpy](../../game/ui/rm_hud_flat.rpy) | 顶部水平黄带、旗帜、详情窗口、可见性和时间读取 |
| [rm_hud_sticker.rpy](../../game/ui/rm_hud_sticker.rpy) | 完整磁带、并排仪表、生命和预留圆槽 |
| [rm_hud_sides.rpy](../../game/ui/rm_hud_sides.rpy) | 任务与状态的自适应排版、角标和详情入口 |
| [screens_story_hud.rpy](../../game/screens_story_hud.rpy) | 剧情常驻界面与磁带图层 |
| [screens.rpy](../../game/screens.rpy) | 对白、人物姓名与五个快捷操作 |

磁带显示当前日期、地点、DAY、主天气和附加天气。长地点可悬停查看。右侧时刻优先使用测试日程的下一轮时间，其他场景使用 `story_hud_end_time_text`，未指定时显示 `--:--`。未指定天气时不补晴天。

MOOD 定位点随数值移动。精力使用角色当前上限分格，已填充和未填充分色，疲劳扣除的容量合并成带锁区。实际精力上限由 `rm_core.energy_max` 计算。

只显示实际任务和状态。任务读取 `story_hud_quests`，可选的 `unread` 控制未读角标。状态分两列，名称右上方放矩形计数角标。奇数项的最后一项可占满一行。超过七行时通过省略号打开完整详情。

## 素材与验证

在工程根目录按需导出。脚本使用 Node.js、Sharp 和 `@napi-rs/canvas`。图标来源和许可见[运行素材说明](../../game/gui/hud_sticker/README.md)。[DAY 数字](../../game/gui/hud_sticker/day-digits/SOURCES.md) 仅供本机开发，对外发行前需确认授权或替换。

```powershell
node tools/export_sticker_hud.cjs --clock-only
node tools/export_sticker_hud.cjs --locked-flags-only
node tools/export_hud_dashboard.cjs
node tools/export_hud_locks.cjs
```

测试进程使用独立存档目录。仅在测试时设置 `RENPY_HIGHDPI`，避免 Windows 显示缩放改变截图尺寸。

```powershell
$env:RENPY_HIGHDPI = '1'
python tools/run_renpy_suite.py hud_flat
python tools/run_renpy_suite.py status_hud
python tools/run_renpy_suite.py action_selector.map_and_cards
python -m unittest tests.test_story_hud_unlocks tests.test_status_hud tests.test_rm_test_flow.RMTestFlowRenpyTests.test_statuses_render_in_character_panel_and_right_story_overlay -q
```

`hud_flat.hospital_unlock` 直接进入医院剧情检查首次解锁。`hud_flat.locked_components` 覆盖全锁、分步解锁和五个功能入口。两项的 1280 × 720、1920 × 1080、2560 × 1440 截图在 `E:/ChatGPT/Temp/rememorial-hud-ab/`。其余 HUD 截图和测试日志在 `E:/ChatGPT/Temp/rememorial-hud-native-20261123/`。
