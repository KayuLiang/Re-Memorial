# 行动选择和地图浮窗

[Ren’Py 界面](../../ui/rm_action_selector.rpy)使用游戏内的数据和操作。底图、照片、建筑投影与命中范围沿用[地图原型](../../../docs/ui-refactor-web/destination/README.md)。游戏运行时不需要浏览器或 Node.js。

## 图标和材质

- 沿用[项目已采用的 Phosphor Fill](../phone_modern/phosphor/SOURCES.md)。卡图为 npm 包 [@phosphor-icons/core 2.1.1](https://www.npmjs.com/package/@phosphor-icons/core/v/2.1.1) 的原始 SVG，仅在显示时缩放和着色。返回、确认和关闭图标沿用[地图资源](../../../docs/ui-refactor-web/destination/icons/SOURCES.md)。Copyright (c) 2023 Phosphor Icons，[MIT 许可全文](../phone_modern/phosphor/LICENSE.txt)。
  - [armchair-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/armchair-fill.svg)
  - [barbell-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/barbell-fill.svg)
  - [bed-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/bed-fill.svg)
  - [book-open-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/book-open-fill.svg)
  - [broom-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/broom-fill.svg)
  - [person-simple-run-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/person-simple-run-fill.svg)
  - [person-simple-tai-chi-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/person-simple-tai-chi-fill.svg)
  - [television-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/television-fill.svg)
  - [arrow-fat-left-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/arrow-fat-left-fill.svg)
  - [arrow-fat-right-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/arrow-fat-right-fill.svg)
  - [x-circle-fill](https://github.com/phosphor-icons/core/blob/main/assets/fill/x-circle-fill.svg)
- [MingCute](https://github.com/mingcute-design/mingcute-icons) 的 [star](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/star.svg)、[location](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/location.svg)、[refresh-2](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/refresh-2.svg) 来自项目已采用的实心系列，见 [Apache 2.0 许可全文](../hud_sticker/LICENSE-MingCute.txt)。
- 照片用纸为 Lennart Demes 的 [ambientCG Paper002](https://ambientcg.com/view?id=Paper002)，[CC0 与处理记录](../../../docs/ui-refactor-web/assets/materials/SOURCES.md)。文字使用游戏已有的 Noto Sans SC 和 Barlow Condensed。

## 更新地图

在项目根目录用已安装 `@napi-rs/canvas` 的 Node.js 运行 `node tools/export_action_selector.cjs`。导出器读取网页的地图投影、建筑模型渲染、地名和行程，生成地图分层图、卡片照片、通用控件，以及 `map.json` 中的坐标和文案。指令卡的规则和可执行条件由 Ren’Py 读取，网页演示的道具和结算数据不参与游戏。