# 实体骰子投掷动画

> 历史实现记录：检定投掷界面已于 2026-09-24 改为实时交互版，当前接口与行为见 [实时骰子接口](realtime-dice-interface.md)。下面的预渲染时序与验证数据仅对应旧版。

检定投掷已接入原有黑曜石骰子模型：D4、D6、D8、D10、D12、D20 均有三轴翻滚、落地回弹和停稳动作。多骰相隔 0.1 秒起投，落定后停留 0.65 秒再进入原结果界面。

模型与材质复用 `art_exports/D20_SAMPLE_20260920/obsidian_models`，每种骰型由 Blender 导出 42 帧透明影像及骰面投影数据，存于 `game/gui/dice_obsidian/roll`。这是预渲染三维动画，不是运行时刚体物理模拟。运行时把玩家骰面的数字投影到对应面上，数字随实体翻转。半透明投影在贴图边界淡出，避免矩形截断。

落定值取自已经完成的检定。显示层在开始前将该值所在面与可读结果面交换，整段动画保持一致；不修改玩家骰面、不调用随机数、不再次消耗精力。D4 从选定的可见侧面读数，其余骰型取最朝上的可见面。奖励/惩罚骰保留原有取值与重投明细。关闭动画偏好时直接显示落定姿态。

## 验证

- Python 全套：245 项通过。
- Ren’Py 8.5.3 lint：通过，仅有工程已有 `im.Scale` 提示。
- 实际 GL2 运行：`dice_roll` 9 用例/33 断言、`dice_collection` 6 用例/123 断言、`check_growth_ui` 12 用例/93 断言通过。
- 动画覆盖六种骰型、三骰同投、单骰、D4 重复面值、关闭动画、720p/1080p/1440p；检查骰面多重集、最终落点、玩家数据与随机状态不变。
- `dice-roll-animation/dice-roll.mp4` 是独立测试窗口的 720p / 30fps 实际运行录像。录制不使用逐帧截图计时，避免截图操作拖慢动画。证据截图与日志存于同目录。

复现：

```powershell
$env:RENPY_HIGHDPI='1'
& 'E:/renpy-8.5.3-sdk/lib/py3-windows-x86_64/python.exe' 'E:/renpy-8.5.3-sdk/renpy.py' 'E:/RenpyProject/ReMemorial' test dice_roll --overwrite-screenshots --savedir 'E:/ChatGPT/Temp/rememorial-check-dice-upgrade-ui/saves'
```

设置 `RM_DICE_ROLL_RECORD=1` 可在 720p 用例录制视频。该测试功能使用本机已安装的 FFmpeg，正式游戏不依赖 Blender 或 FFmpeg。
