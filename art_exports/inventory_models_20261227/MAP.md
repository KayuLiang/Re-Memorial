# 《柏林交通旅游图》

[封面与半展开实物渲染](map-studio.png) · [双面印刷文件](柏林线路图-双面印刷.pdf) · [完全展开](map-open.png) · [Blender 场景](inventory.blend)

## 印刷与折页

| 项目 | 制作参数 |
| --- | --- |
| 成品 | 展开 360 × 210 mm，折后 90 × 210 mm |
| 纸张 | 可先用 120 g/m² 哑面纸打样，纸纹平行于 210 mm 折边 |
| 印刷 | CMYK 双面，内嵌字形，矢量线网，封面实拍照片 381 ppi，按原尺寸输出 |
| 页面 | PDF 共两页，含出血 366 × 216 mm，TrimBox 四边各内收 3 mm |
| 方向 | 两面上边朝同一方向，横向短边翻页。第一面从左到右为线路索引、两联中心城区详图、列车封面。第二面是全城线网 |
| 折线 | 沿裁后左边起 90、180、270 mm 压痕。第一面朝上，山折、谷折、山折。封面和索引收在最外侧 |
| 打样 | 先核对双面对位、折向、色样和小字号。纸样尚未经实体印刷，照片采用通用 SWOP 转换，未按具体印厂校色 |

出版物内容属于游戏世界，96 个车站均来自项目原图。线路编号沿用西铁设定，原图城际线路的 G 在成品中排为 R，保留西站、中心站、东站三个停靠站。现有数据没有电车线路，未绘制推测的线路。印刷页面上没有工程版本号、制作标记或游戏名。

## 模型与文件

- [半展开](map.png)是背包图，[内页展开](map-open.png)用于检视，[合起](map-folded.png)用于封面展示。模型对象 Faltplan 的两个形态键 Folded、Spread 分别对应合起和展开。两者都为零时显示背包视角。
- [外侧贴图](transit-cover.png)和[内侧贴图](transit-paper.png)来自同一份双面印刷稿，裁去出血后是 4320 × 2520 像素。Blender 已把两面贴图打包进场景。
- [站点与线形](../../docs/map-study-20261213/spreli-v15/transit.svg)和[线路表](../../docs/map-study-20261213/spreli-v15/lines.csv)来自自绘地图。线网配色和站名字位在 rail_art.py 中调整，索引和封面版式在 map_print.py 中调整。
- 游戏读取 [game/gui/inventory](../../game/gui/inventory/) 里的 map.png 和 map-open.png。外部工程重渲染后，将这两张图复制到该目录。

在本目录依次运行以下命令。使用 Python 3.12、ReportLab 4.4、Poppler 的 pdftoppm 与 Blender 5.2。运行建模脚本会重写 inventory.blend，请将手工修改过的场景另存。

~~~sh
python map_print.py
blender -b --factory-startup --python build.py -- map
blender -b --factory-startup --python studio.py
~~~

## 封面照片与书名

书名参照中国地图出版社[《北京交通旅游图》](https://winclc.com/ProductDetails.aspx?id=2156)，将城市名换成柏林。封面的列车、电视塔与沿途街景出自 [Maksym Kaharlytskyi 的柏林实拍](https://unsplash.com/photos/a-train-on-the-railway-tracks-zHfNIE61r2o)，采用 [Unsplash 许可](https://unsplash.com/license)。

仓库内的 [cover-photo.jpg](cover-photo.jpg) 为印刷用裁切调色稿，1395 × 2205 像素，含右侧和下侧出血。直接重排版时可复用。要更改照片处理，请下载[未裁剪照片](https://images.unsplash.com/photo-1665008787679-a206fa03e3e8?fm=jpg&q=97&w=4752)，用安装了 NumPy 和 Pillow 的 Python 运行 `python cover_photo.py 原片.jpg`，再按上节重建印刷稿、贴图和模型。[处理脚本](cover_photo.py) 做了竖向裁切、局部反差、分色调色、天空渐变滤镜和 CMYK 转换。默认使用 Windows 的 RSWOP.icm，可通过 `--profile` 指定印厂的 CMYK 配置。

## 版式参考

窄幅封面和翻折结构参考 [freytag & berndt 的 City Pocket](https://www.freytagberndt.com/en/berlin-stadtplan-1-10-000-freytag-berndt.html)、[MARCO POLO 城市地图](https://www.marcopolo.de/produkte/karten-and-atlanten-9/werk/marco-polo-cityplan-berlin-1-15-000-1165)与[四联风琴折排版模板](https://assets.ctfassets.net/d3bnr0l99nhx/5thWvGOkaccNksyCAp74pe/f225ea2a8a9a482fdc4052c16077f35f/Folded_Leaflet_-_DL_-_Concertina_Fold_-_8_Pages.pdf)。
