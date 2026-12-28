# 素材与字体来源

## 真实状态排版数据

- `../../game/systems/rm_core.py` 的 `sleep_status_summary`、`vnext_status_summary`：状态名称、层数／天数、说明。
- `../../game/systems/rm_hud_status.py` 的 `snapshot`、`normalize`、`display_count`：当前 HUD 名称、数量上标、排序和时段习惯名称。
- `export-status-sample.py` 调用上述程序生成 `status-data.js`，不是手写状态名称列表；样本不包含互相抵消的情绪或饥饿／饱腹等替代状态。

## 作者资产

源文件：`E:/DOWNLOAD/IMG_2464(2).psd`。源文件未修改。

任务栏、状态栏、场景、对话框、磁带时间组件、路牌图案、纸签和省略号来自作者。按作者本轮授权，将几何贴纸和其原有符号轮廓矢量化。日期字库中两个 x 从第 54 个展开图层（图层 50）的手写部分提取。

## Noto Sans SC

- 官方项目：https://github.com/notofonts/noto-cjk
- Google Fonts 文件与许可：https://github.com/google/fonts/tree/main/ofl/notosanssc
- 本地源：Windows 已安装的 `Noto Sans SC Bold (TrueType).otf` 与 `NotoSansSC-VF.ttf`。
- 正文采用真实 Bold 700；标签采用可变字体的 wght=900 静态实例，不合成加粗。
- SIL Open Font License 1.1；授权副本为 `fonts/NotoSansSC-OFL.txt`。

## 日期字库 ReMemorial Date Study

- 补足字体：Rock Salt。
- 官方分发：https://github.com/google/fonts/tree/main/apache/rocksalt
- 原始字体：https://raw.githubusercontent.com/google/fonts/main/apache/rocksalt/RockSalt-Regular.ttf
- 原始许可：https://raw.githubusercontent.com/google/fonts/main/apache/rocksalt/LICENSE.txt
- Apache License 2.0；副本为 `fonts/DateStudy-Apache-2.0.txt`。
- 2026-11-10 修改：保留 ASCII 日期用字符，替换两个作者 x 笔形，增加两组轻微字形变体与 calt 上下文替换，改名为 ReMemorial Date Study，导出 TTF/WOFF2。
- 作者原始版权信息保留在字体 name 表中；作者手写 x 的权利仍归项目作者。本文件记录这部分与开源字体的来源区别，不把它包装成原作者的完整手写字体。

## 说明板标题

得意黑 Smiley Sans v2.0.1，用于预览页的说明标题；实际 HUD 标签已改用 Black 900。

- 官方项目：https://github.com/atelier-anchor/smiley-sans
- 下载：https://github.com/atelier-anchor/smiley-sans/releases/tag/v2.0.1
- 许可：https://github.com/atelier-anchor/smiley-sans/blob/main/LICENSE
- SIL Open Font License 1.1；副本为 `fonts/SmileySans-OFL.txt`。

## 五个对话框按钮

沿用已确认的 MingCute Core Filled：diary、eye-close、refresh-2、fast-forward、settings-horizontal。只改大小和颜色。

- 官方项目：https://github.com/mingcute-design/mingcute-icons
- Apache 2.0 许可：https://github.com/mingcute-design/mingcute-icons/blob/main/LICENSE
- 项目既有记录：`../dialogue_icon_candidates_20261109/SOURCES.md`
- 本包授权副本：`assets/LICENSE-MingCute.txt`

## 天气图标

2026-11-10 沿用已批准的 MingCute Core Filled 图标库与风格。`vectors/weather-*.svg` 均为官方原始 SVG，仅通过页面设置显示尺寸；没有重绘或变更轮廓。黄色圆形角标是布局容器，不是重绘图标。

- 原始图标：https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/sun.svg
- 下载地址：https://raw.githubusercontent.com/mingcute-design/mingcute-icons/main/packages/svg/core-filled/sun.svg
- 官方许可：https://github.com/mingcute-design/mingcute-icons/blob/main/LICENSE
- Apache License 2.0 允许商业使用；授权副本继续使用 `assets/LICENSE-MingCute.txt`。

| 程序天气 | 原始图标与来源 |
| --- | --- |
| sunny 晴天 | [sun](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/sun.svg) |
| cloudy 多云 | [sun-cloudy](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/sun-cloudy.svg) |
| overcast 阴 | [clouds](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/clouds.svg) |
| light_rain 小雨 | [rain](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/rain.svg) |
| heavy_rain 大雨 | [heavy-rain](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/heavy-rain.svg) |
| storm 暴雨 | [rainstorm](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/rainstorm.svg) |
| light_snow 小雪 | [light-snow](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/light-snow.svg) |
| heavy_snow 大雪 | [heavy-snow](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/heavy-snow.svg) |
| blizzard 暴雪 | [snowstorm](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/snowstorm.svg) |
| 附加 fog 起雾 | [fog](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/fog.svg) |
| 附加 wind 大风 | [wind](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/wind.svg) |
| 附加 thunder 闪电 | [lightning](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/lightning.svg) |

基础天气枚举及旧值映射核对 `game/systems/rm_core.py` 的 `WEATHERS`、`WEATHER_LABELS`、`generate_weather` 与 `ensure_second_stage_state`。11 个枚举值中，9 个为基础天气；旧 fog／thunderstorm 按程序映射为基础天气＋角标。

## 随身听底片更新

当前 `assets/time-shell.png` 使用已有 PSD 导出的原始图层 45、46、49、50、51、52 重新合成，不合成文字纸条图层 47、53。原 PSD 和原底片均未修改。贯穿顶部的白条、三个斜向断口及底部细条均为 CSS 布局装饰，地点／时间的描边跟白条同色。先前黄色独立框已被作者否决并从预览移除。

## DAY 字体与早期数字参考

- 字体：Barlow Condensed Black Italic，真实 900 Italic，不使用 Noto 数字或合成倾斜。
- 官方字体页：https://fonts.google.com/specimen/Barlow+Condensed
- 官方字体文件：https://github.com/google/fonts/blob/main/ofl/barlowcondensed/BarlowCondensed-BlackItalic.ttf
- 官方许可：https://github.com/google/fonts/blob/main/ofl/barlowcondensed/OFL.txt
- 本地文件：`fonts/BarlowCondensed-BlackItalic.ttf`；SIL OFL 1.1 副本 `fonts/BarlowCondensed-OFL.txt`。
- 编号比例参考：[Maxell UD XLII 90 标签](https://tapestore.com.ua/audiokaseta-maxell-ud-xlii-1980/)、[TDK SA90 标签](https://www.tapedeck.org/400/TDK_SA90_2.php)。仅参考字母／大号数字的层级和紧凑排版，没有复制商标、照片或原始字形资产。
- 顶部白条断口、地点描边与底部对称对齐直接依据作者本轮指示；不再使用灰条或高饱和黄框。

## P5 数字本地试排（2026-11-10）

- 本轮作者要求参考 P5 风格与素材，并验证三位天数。数字改用社区高清重制素材；灰色 DAY 继续使用上面的 OFL Barlow Condensed。
- 实际素材来自 BHDown 重制、Mive82 分发的 P5 日历： https://github.com/Mive82/Persona-5-Calendar 。不是 The Spriters Resource 原始图集下载，也不宣称是游戏原始提取。
- 只取 0–9 的 `Assets/Day/0/{digit}Top.png`，裁掉透明留白、按原始比例缩放、页面改为黑色；没有描摹或重造数字轮廓。
- 完整来源、处理与授权状态见 `assets/p5-day-study/SOURCES.md`。未核实到商业发行授权，当前限本地未发布 UI 试排；没有纳入正式游戏资源。
- P5 原日历图集参考：https://www.spriters-resource.com/playstation_3/persona5/asset/92120/

## 随身听矢量底图

`vectors/time-shell.svg` 依照作者的随身听底图重绘。播放区沿用 MingCute Core Filled 原始路径，仅调整尺寸、位置和颜色。

- [skip-previous](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/skip-previous.svg)
- [pause](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/pause.svg)
- [skip-forward](https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/skip-forward.svg)
- [Apache 2.0](https://github.com/mingcute-design/mingcute-icons/blob/main/LICENSE) 随附于 `assets/LICENSE-MingCute.txt` 和运行目录的 `LICENSE-MingCute.txt`。
