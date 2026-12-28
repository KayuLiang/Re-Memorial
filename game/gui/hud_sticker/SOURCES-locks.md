# 灰色锁头组件

- 中央锁图标沿用已批准的 MingCute Core Filled，原件为 https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/lock.svg，保留于 `source/lock.svg`。Apache-2.0 许可见 https://github.com/mingcute-design/mingcute-icons/blob/main/LICENSE，运行时目录保留 `LICENSE-MingCute.txt`。
- 生成器为 `tools/export_hud_locks.cjs`。它以 2× PNG 导出 `lock-flag.png` 与 `lock-magic.png`，并保留对应 SVG。
- 用途为未解锁功能旗帜与预留魔力圆槽。锁定背景隐藏功能图标和魔力星形，旗帜统一标注「未解锁」。状态栏、生命和余额不显示锁。
- 锁头在各自原框内居中。锁面为浅暖灰，深色外描边和钥匙孔来自同一批准图标的双层着色。
- 旧版链条源、旧版截图与 CC0 许可文件作为历史记录保留，运行时导出不再引用或绘制链条。
