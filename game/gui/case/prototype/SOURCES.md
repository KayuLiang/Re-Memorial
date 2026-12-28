# 病例交互原型素材

- `paper.png`：直接复用 `docs/ui-refactor-web/figma-editable/page-paper.png`，即现有 Web UI 导出的独立纸纹层，没有文字或卡牌内容。原材质来源与本次原型授权沿用 `docs/ui-refactor-web/assets/sultan-reference/SOURCES.md`；未生成新纹理。
- 五项属性图案：复用 `game/gui/case/attribute_atlas.png` 和现有 `rm_case_icon` 裁取方式。
- 精力、生命、魔力：复用 `game/gui/hud_flat/source/` 内已采用的 Phosphor 原版 `lightning.svg`、`heart.svg`、`star.svg`，MIT 原许可保存在该目录；仅缩放和配色。
- 心境：复用项目已采用的 `game/gui/hud_flat/neuron.svg`，来源及既有作者授权见相邻 `hud_flat/SOURCES.md`。
- 圆形仪表、关系图连线与雷达多边形为数据可视化；未绘制新图标。状态主图和属性中心图先使用文字标记/现有属性图案占位。

高精度素材后续替换 `RM_CASE_PROTO_ART` 对应入口。

## 导航栏迭代（2026-10-19）

- `close.png`：用户提供的苏丹素材包 `E:/BaiduNetdiskDownload/苏丹的游戏-素材/textures_from_resources/resources.assets/texture_976.png`，原始50×50透明PNG；仅缩放、黑白配色。作者于2026-10-19明确回复“采用这张”，确认用于病例关闭按钮；此记录不代表素材的公开商业许可。
- 页签边线、侧边双线、Q/R键帽及局部三角缺口为代码布局装饰，不是新绘图标。沿用已有宋体与纸纹。

后续导航修订：已按作者要求移除Q/R键帽与快捷键，五页签缩至设计坐标213～1493。手绘框采用固定轮廓的四倍栅格绘制与线性缩小，只有极窄的透明外沿；没有新增图标或纹理。导航线框及关闭原图由同一墨液密度场逐像素变换黑白，选中红底与浅色字保留原配色。

## 属性半圆构图（2026-10-20）

主要参考作者提供的`49debe19ecf34ed722017e29058f5ae1.png`中的上半弧节点、放射细线、冠状数值图和下置肖像构图；其他两图仅辅助参考数值强调。没有复制参考游戏的人物、文字、图标或整张画面。

中央肖像临时复用本项目`images/sprites/fro/spr_fro_casual_default.png`，运行时裁取原图(760,200,1160,1260)、普通缩放、去色及圆形容器裁切，并标明“肖像构图占位”；未生成新人物或图标。五项属性图标沿用已采用的attribute_atlas。弧线、刻度、数据点与冠状多边形属于数据图形，使用代码绘制；数值与详情沿用原有快照，图形继续按本页最高属性作相对归一化，不新增等级或属性上限。

## 正式属性页的五瓣图与人物

人物使用项目现有的透明图 `art_exports/CASE_ATTRIBUTES_HERO_20261020/portrait-concept.png`，随游戏保存在本目录。它以弗洛的便服立绘为依据。印墨切页保留原来的动态着色器，五个节点复用原属性图集。图形读取角色当前生效值，点按可查看正式属性、加值、临时加成和状态修正。上节的半圆构图为历史稿。
