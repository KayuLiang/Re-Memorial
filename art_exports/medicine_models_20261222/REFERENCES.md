# 药物模型与外观参考

[六组渲染图](collection.png) · [游戏内初始药盒](in-game.png) · [八格陈列](in-game-full.png) · [Blender 源文件](medicine.blend)

[剧情中的三只纸盒](../../game/story/1-1-2.rpy#L100)决定了文拉法辛、曲唑酮和阿普唑仑的白、黄、蓝主色。斜视角和深色轮廓参考项目图库中的 [GH-02 效果器商店](../../docs/ui-references/images/03-guitar-shop.jpg)与 [GH-04 效果器踏板](../../docs/ui-references/images/05-guitar-delay.jpg)。

纸盒、铝塑板和药片构成三角形。瓶装碳酸锂只搭配两片散装白片。画面左上方是主光源，金属压纹和透明泡罩有细小高光，药片保留哑光质感。同组前景药片共用一套尺寸，靠转角和遮挡表现层次。包装上的印刷字形轻微失焦，色带与盒边保持清晰。模型中没有真实商标、药名、剂量或药片编号。

## 外观取材

各组分别参考不同地区的包装和片形。铝塑板按各自盒型设计，长边约为盒长的 85% 至 89%，短边约为盒高的 71% 至 86%。板内药片按泡罩尺寸建模，前景散片单独放大。孔数和摆放角度是游戏美术选择，不代表实际包装规格或库存数量。下表记录美术取材，不能用于辨认实物。

| 药物 | 游戏里的包装与片形 | 参考 |
| --- | --- | --- |
| 文拉法辛 | 白盒配蓝青斜带，横向 5 × 2 圆形泡罩，两片白色圆片 | [包装图集](https://ypk.39.net/733958/tuji/) · [实拍](https://pimg.39.net/PictureLib/A/f80/c9/20231220/org/1737415253622394891.jpg) |
| 曲唑酮 | 黄盒配紫色弧带，斜立的 5 × 2 长孔铝箔背面，一片带刻痕的白色长椭圆片 | [包装图集](https://ypk.39.net/733865/tuji/) · [片形资料](https://www.medicines.org.uk/emc/product/12505/pil) |
| 阿普唑仑 | 蓝盒配浅蓝横带和红色小色块，7 × 2 窄椭圆泡罩，两片有刻痕的浅蓝椭圆片 | [包装照片](https://www.ratiopharm.de/produkte/details/alprazolam-ratiopharm-1-0-mg-tabletten-pzn-3337059.html) · [片形资料](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=563e09db-2f3d-4ce8-b356-ae44477be6d0) |
| 碳酸锂 | 白色螺纹盖、绿标白瓶，两片双凸白色圆片 | [包装图集](https://wapypk.39.net/734175/tuji/) · [瓶身实拍](https://pimg.39.net/PictureLib/A/f80/c9/20170329/org/974781.png) · [片形资料](https://www.medicines.org.uk/emc/product/13163/smpc) |
| 阿立哌唑 | 蓝白橙三色纸盒，4 × 2 横向长条泡罩，一片粉色圆角矩形片 | [包装实拍](https://pimg.39.net/PictureLib/A/f80/c9/20170329/org/974609.png) · [片形资料](https://www.medicines.org.uk/emc/product/7148/pil) |
| 拉莫三嗪 | 蓝盒配细绿弧线，4 × 3 方孔铝箔背面，三片浅黄色多切面方片 | [包装资料](https://www.liangjian11.com/Product?pcode=723136) · [包装实拍](https://rafpharmacy.com/cdn/shop/files/lamictal-tablets-50mg-30s.jpg?v=1778951120) · [片形资料](https://www.medicines.org.uk/emc/medicine/4228/spc) |

## 重新渲染

[medicine.blend](medicine.blend) 内含六组模型、打包的印刷纹理、六台单组相机和一台总览相机。可直接打开修改。要从脚本重新生成整套场景，在此目录下用 Blender 5.2 运行以下命令。它会覆盖本目录的同名源文件和渲染图。

```sh
blender --background --factory-startup --python build.py
```

游戏读取 [game/gui/pills](../../game/gui/pills) 下以药物英文名命名的六张 960 × 960 透明 PNG。重新渲染后，只需将这六张图同步到该目录。
