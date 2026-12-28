# 斯普利河畔 · V18 导航白模

直接打开 [交互预览](index.html)。初始镜头为白鸥湾游乐园。点击冰淇淋车、园区餐厅可进近景。通过右上方可随时开关标注。主图正交投影，水平方位 ±45°，俯角 35.264°。可以切换反向等轴测、高位全景、正射与平面。图幅坐标依据场景自定义属性「图幅原点」，向右为 X 正向，图面向下对应 Blender 的 −Y。主视图和特写均为预渲染，点选依据每个视角的可见轮廓。

## 白鸥湾与地标

[白鸥湾平面](../spreli-v18/fair.svg)和[设施表](../spreli-v18/fair.csv)对应 9 个项目及园区配套。游乐园位于东湖片区的东南河湾，渡轮码头站东南侧。地块面积 34726.5 平方图面单位。取一、二级路面之外、不接触图框且大于 300 平方图面单位的 102 个围合街块，中位数 6777.89，折合约 5.12 个典型街块。城市尺度采用示意比例，园内以步行道连通。

[24 座展馆与附近车站](../spreli-v18/museums.csv)沿用既有轨道站位，展馆名暂定。大剧院单独建模，位于 U6 大剧院站附近。芦苇湾设一栋疗养主楼与七栋山居。轨道图为 V15 交通参考，新增地标见 V18 全城图。

艺术中心参考 [皇家音乐学院剧院与音乐厅叠层](https://www.ritchie.studio/literature/the-architectural-historian-issue-12-may-2021/)和[曼彻斯特皇家交易所剧院](https://www.levittbernstein.co.uk/project-stories/royal-exchange-theatre/)。前厅上方布置办公室是本方案的选择。

## 模型

- 01_Berlin.blend 保留主河、铁路与地标。中心城区外逐步过渡为小体量街屋、独立住宅及林地。全城地标为小比例概括，街区内部以二级图为准。
- 02_University.blend 保留三校边界。教学楼带采光院，主图书馆围绕下沉树庭，艺术中心西侧高台、北侧缓坡，前厅上方设矩形 CAC 办公区，东侧为排练厅和琴房。礼堂、办公室、排练厅和琴房可分别查看，共用大学艺术中心地点。田径场、球场、体育馆分别显示，沿用体育馆地点卡。
- 03_Twelfth.blend 以 210 号 A 单元三层为家，保留两户一梯、内院、街角便利店与南园湖。屋顶山墙、社区屋顶花园和水榭是新设计。
- 04_Soho.blend 西侧封闭超市与东侧挑空集市各三层。集市北门右手为花店，东门通往步行街。三馆保持原有关系。

## 集市选店

在商店街全区点集市进入 1F，切换 2F、3F 和本层平面。超市是一个独立目的地。Blender 里场景属性「选铺屋盖不透明度」默认为 1，选店渲染设为 0.085，按目标楼层关闭「02 苏活市场」内更高楼层集合的渲染可见性。屋盖材质用透明着色器，在 Cycles 渲染模式下查看。上层环廊内净空为 12 × 14.7 图面单位，占东侧厅体约 50.6%。设备、楼梯、摊位按导航尺度简化。

## 平面与交接

[街区图和店铺表](../neighborhoods-v18/README.md)与[全城图](../spreli-v18/city.svg)独立保存。未改 V15 底图、V17 模型及 Ren’Py 逻辑。预览内的可选空间用于检查视觉范围，未添加剧情或新行动。

## 复现

四份工程独立可编辑。source 是本机制作脚本，依赖同项目 spreli-v15、neighborhoods-v15、Python 3 的 shapely 2.1、numpy、contourpy，Node 的 sharp 和 Blender 5.2 的 Cycles / OptiX。在 source 的工作副本运行 python maps.py，接着用 blender -b --factory-startup -P build.py -- final campus shops home city，随后运行 python plan.py、python pick.py、python labels.py、python site.py、python parkplan.py、node proof.cjs、node annotate.cjs ../。build.py、plan.py、site.py 会写回 V18，改稿前请调整输出目录。visible.json 是预览 1920 × 1080 坐标系的可见轮廓。

参考 [宁波美术馆](https://www.nma.org.cn/about/about-content.html)、[中国美术学院访谈](https://www.caa.edu.cn/info/1199/171822.htm)、[布达佩斯中央市场](https://budapestinfo.hu/en/great-market-hall) 与[六分街导航示例](https://news.17173.com/content/06062025/191212142.shtml)。建筑模型由地图几何生成。
