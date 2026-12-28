# 实体围边与卡渲材质更新

> 这是上一版五块围边的记录。当前游戏已改用 [简洁矩形骰盘](simple-table-integration.md)，包含连续凹环、四组材质网格和共享深度渲染。

2026-09-24。按用户要求，把平板桌面改成四侧抬高的浅骰盘，并重新处理材质。底部独立竖卡、弗洛心想、自动吸附和确认后转向俯视的流程继续使用。

## 美术方向

参考 [Bungie《Marathon》美术团队说明](https://magazine.artstation.com/2026/06/bungie-marathon-art-blast/) 中产品设计、清晰几何和图形化色块的方向，结合用户提出的明日方舟物品卡渲观感，采用原创配色与模型，没有复制游戏资产。

灰绿桌板、深色内壁、浅色压边和少量金色嵌线划分材质。运行时以三段明暗、切角高光和边缘接触阴影表现体积，去掉上一版的细碎石材纹理。骰子沿用现有材质，本轮集中修改桌面。

## 模型与可编辑入口

`tools/build_check_table.py` 在 Blender 中生成桌板和四根独立凸围边，输出到 `game/gui/dice_obsidian/`：`tabletop.glb`、`tabletop-north.glb`、`tabletop-south.glb`、`tabletop-west.glb`、`tabletop-east.glb`。运行时实际加载这五个网格。

- 围边高 0.30、宽 0.34 模型单位，带切角；桌板厚 0.24。
- 骰子中心活动范围仍为 X ±4.1、Y ±1.5，内壁位置为活动范围加最大骰子半径 0.82，即 X ±4.92、Y ±2.32。
- 配色集中在建模脚本的 `palette`。导出后写入 `tabletop.json`，运行时着色器直接读取；修改材质无需碰检定规则或骰面接口。
- 可编辑源文件：`art_exports/check_table/check_table.blend`。其中 Principled 材质用于建模预览，游戏中的分段明暗由 `rm_tabletop_shader.rpy` 实现，两者并非完全相同的渲染。

`rm_realtime_dice.rpy` 按当前固定方位相机依次合成桌板、后围边、骰子、两侧和前围边。贴近前围边的骰子下缘被正确遮挡。当前不提供任意绕桌旋转相机的共享深度缓冲；若以后增加横向环绕，需要重新处理遮挡。

围边视觉位置与现有保守碰撞边界对应，仍使用中心范围及外接半径，并未增加逐三角形围边碰撞。没有改变随机概率、单投骰面快照或落定逻辑。初始视角从 30° 调到 22°，终点仍为 90°，避免围边遮住公式和下方信息，并保持确认前后首帧连续。

## 实机证据

证据位于 [raised-table](raised-table/)：选骰、俯视、贴边遮挡截图及完整选择→运镜→投掷录像。`before-*` 图片保存上一版对照。

本轮验证结果见同目录日志：

- 相关 Python 测试 21 项通过，包含四侧反弹、模型内壁与碰撞范围对应、自然落定和 D4 角标。
- Ren’Py 三种分辨率（1280×720、1920×1080、2560×1440）的布局、投掷、成长界面和骰库共 54 用例、423 断言通过。
- Ren’Py lint 通过，仅有已有的 `im.Scale` 过时提示。

首次全量 Python 测试在同时被其他任务修改的药盒、生命和休息规则中出现 25 项失败；本轮未修改这些规则文件。最终重跑为 260/264 通过，剩余 4 项静态断言不匹配：`rm_allow_game_menu` 使用数量从 3 变为 4，以及训练检定函数签名、调用文本改变。没有为本轮材质修改重写这些并行工作涉及的断言。详见 `unit-final.log`。

复现：

```text
blender --background --python tools/build_check_table.py
python -m unittest tests.test_dice_motion tests.test_opening_rm_integration -v
renpy.py E:/RenpyProject/ReMemorial lint
renpy.py E:/RenpyProject/ReMemorial test check_layout --overwrite-screenshots
renpy.py E:/RenpyProject/ReMemorial test dice_roll --overwrite-screenshots
```
