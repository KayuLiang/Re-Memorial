# 检定桌面与 D4 更新

> 本文记录最初的平板桌面和 D4 改造。桌面模型、材质和本轮验证已由 [实体围边与卡渲材质更新](raised-table-material.md) 接续；下文的浅色石材、单个网格和无围边描述属于上一版。

2026-09-24。按用户手绘图恢复底部独立竖卡，中部为无槽框的实体桌面。选中的骰子自动吸附排列，确认后同一组骰子保持位置和姿态，镜头在 0.8 秒内转到俯视。弗洛的头像与心想、成功率、精力、取消回上一步和确认骰面快照继续保留。

## 参考与资产

- [HoYoLAB：Genius Invokation TCG 基本规则](https://www.hoyolab.com/article/14133932)
- [GamerBraves：七圣召唤玩法与投骰阶段参考](https://www.gamerbraves.com/guide-genshin-impact-understanding-genius-invokation-tcg/)

参考用于桌面空间、投掷阶段和骰子独立呈现的方向；没有复制游戏模型或贴图。新桌面采用与现有纸色界面协调的浅色硬质石材、薄实体厚度和小切角。

`tools/build_check_table.py` 在 Blender 中建模，生成：

- `art_exports/check_table/check_table.blend`：可编辑桌面、材质、摄影机和灯光。
- `art_exports/check_table/tabletop-preview.png`：Blender 预览。
- `game/gui/dice_obsidian/tabletop.glb`：运行时实际加载的三角网格。
- `game/gui/dice_obsidian/tabletop.json`：顶点、面和活动区域数据。

运行时 `GLTFModel` 使用与骰子相同的相机投影，自定义材质和接触阴影。桌面形状为单个凸实体，着色器剔除背面后投影到 Ren'Py 的 2D 合成空间。当前实现不支持任意凹模型的深度遮挡。骰子沿用原有六种 Blender 模型导出的凸几何，用实时光线与平面求交着色；不是直接加载骰子 GLB，也不是完整复刻 Blender 材质节点。

## 碰撞与读数

D4 每面有三个角标，同一顶点周围的数字一致，读取朝上的顶点。四个规则槽与顶点的对应关系写入导出数据，改点数和升级不需要重新建模。详情见 [可变骰面接口](realtime-dice-interface.md)。

桌面接触为 120 Hz 固定步长的凸顶点冲量与摩擦，接触反弹系数 0.24。面贴桌后减速，棱边接触可以继续翻倒。结果由原规则概率抽取，通过起投前的旋转对称变换安排初始姿态；释放后自然落定，不在末尾转到结果。手势改变轨迹，不能改变已抽取的规则点数。

当前仍使用近似惯量和侧向骰间碰撞，已睡眠骰子视为静态障碍；不支持精确的多骰堆叠、被重新撞醒或桌外掉落。桌面没有可见槽框或高围栏，活动边界负责让骰子留在可见投掷区域。

## 验证与复现

证据保存到同目录 `tabletop/`。262 项 Python 测试通过，Ren'Py lint 通过（仅保留已有 `im.Scale` 提示）。Python 测试包括 100 个种子 × 两组三骰，覆盖所有六种形状、不同拖拽方向与力度、自然落点和规则结果一致、4.5 秒内停稳、旋转对称保持几何轨迹、D4 角标不越界和每顶点重复三次。

Ren'Py 实机覆盖 1280×720、1920×1080、2560×1440，包括竖卡布局、自动吸附、首帧连续、俯视运镜、点击和拖拽投掷、暂停和读档、减少动态、确认后改面、取消无副作用和骰库 D4 显示。合计 54 用例、466 断言通过：`dice_roll` 21/99，`check_layout` 15/129，`check_growth_ui` 12/102，`sleep_cycle` 3/46，`dice_collection.pages` 3/90。

回归时修正了测试工具对禁用卡片的坐标选择：该 SDK 在 vpgrid 内找不到禁用按钮的焦点时，会回退到错误的渲染树位置。起床上限测试现在先检查卡片不可用，再实际点击卡片中心并验证分类和选骰数量不变；没有放宽超时或删除交互验证。

复现命令：

```text
python -m unittest discover -s tests
renpy.py E:/RenpyProject/ReMemorial lint
renpy.py E:/RenpyProject/ReMemorial test dice_roll --overwrite-screenshots
renpy.py E:/RenpyProject/ReMemorial test check_layout --overwrite-screenshots
```

`RM_TABLETOP_RECORD=1` 仅让 `check_layout.tabletop_camera_and_snap` 的 720p 测试调用本机 FFmpeg 录制完整过程；游戏运行不依赖 FFmpeg 或 Blender。
