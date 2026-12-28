# 原生 HUD 运行素材

剧情和行动选择共用 [A+B 仪表与磁带布局](../../../docs/implementation/sticker-hud.md)。位置、数值、状态和交互由 Ren’Py 管理。运行时直接读取本目录的 PNG，无需启动网页。

| 素材 | 导出脚本 |
| --- | --- |
| 磁带、圆槽、标签、旗帜与按钮 | `tools/export_sticker_hud.cjs` |
| 仪表底座、定位点、精力锁和侧栏底板 | `tools/export_hud_dashboard.cjs` |
| 旗帜与魔力槽的单锁覆盖层 | `tools/export_hud_locks.cjs` |

锁定旗帜使用写有「未解锁」的无图标底图，中央叠加 `lock-flag.png`。魔力槽使用无星形底图和 `lock-magic.png`。两者都只画锁头。旧链条原件和 CC0 许可留档。

图标、字体与美术来源见 [基础层](SOURCES-preview.md)、[仪表](SOURCES-meters.md) 和 [锁头](SOURCES-locks.md)。MingCute、Material 和字体的许可随素材保存。早期来源记录中的接入状态以本页为准。

[DAY 数字](day-digits/SOURCES.md) 沿用已确认的本地排版参考，仅供本机开发。对外发行前需确认授权或替换字形。
