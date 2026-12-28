# 小弹窗按钮：原游戏素材来源

2026-10-20，按作者“直接从程序里面拿出来，重点是手绘感”的要求，从本机《Cult of the Lamb》安装文件读取按钮素材，用于当前 Web UI 原型。

- 游戏数据目录：`D:/Program Files (x86)/Steam/steamapps/common/Cult of the Lamb/Cult Of The Lamb_Data/`
- 原包：`StreamingAssets/aa/StandaloneWindows64/cb6c235e6b422e75dcbb560045e4e105.bundle`
- 图集：`Assets/Art/UI/UI-Elements/UI-Elements.spriteatlas`，`UI-Elements`
- 原 Sprite：`ButtonRect`，path_id `-6816242672753811435`，285×86。

| 文件 | 处理与用途 |
|---|---|
| button-rect-source.png | UnityPy 从原 Sprite 导出的原始像素，保留灰色底和端部色带，供核对来源 |
| button-outline.png | 从原图亮度边界分离外轮廓与端部线条；透明线稿保留原始毛边、粗细变化和不对称，用作 CSS alpha mask |
| button-fill.png | 同一原图分离出的轮廓填充，用作悬停／聚焦暖红底的 alpha mask |

线稿处理：原图灰度28～44映射为外轮廓遮罩，62～76映射为内部色带遮罩；分别减去5×5最小值滤波结果，取二者较大值。没有另画直线、矩形或用规则双线代替原笔触。显示时仅普通改色、缩放；按钮文字仍是独立HTML文字。其他卡牌和纸页素材不受影响。

素材来源和权利归原游戏相关权利方所有。本文件记录本次原型的实际提取与处理，不作额外许可声明。
