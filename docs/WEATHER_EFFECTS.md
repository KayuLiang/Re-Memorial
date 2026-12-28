# 剧情天气特效

在 2560×1440 游戏画布上叠加三层不同速度和景深的雪或雨；雪参考[风吹雪素材视频](https://www.bilibili.com/video/BV1Mw411o7St/)的斜向运动和近景拖影，未使用其视频素材。天气图片位于剧情画面层，不自动改变天气数值或音效。

```renpy
scene bg snow_forest
show weather snow with dissolve
"……"
show weather rain with dissolve  # 同标签直接替换雪
show weather_lightning           # 一次双闪，约 0.55 秒后透明
pause 0.6
hide weather_lightning           # 下次触发前清除
hide weather with dissolve
```

默认按显示顺序覆盖此前显示的背景和立绘；后显示的立绘会处于天气前方。对话框属于 screens 层，不受遮挡。闪电是画面照明，不含天空中的闪电形状或雷声音效；再次触发前先 `hide weather_lightning`。场景切换的 `scene` 会清除同层天气，需要延续时重新 `show`。如需跨场景保留或置于立绘后，请明确指定适当的层或显示顺序。

实现参考 Ren'Py 自带 [SnowBlossom 粒子系统](https://www.renpy.org/doc/html/sprites.html)及 [Ren'Py 天气与氛围包的分层思路](https://vnshaderkit.itch.io/renpy-weather-atmosphere-pack-11-animated-gpu-effects)；未复制该素材包。粒子图为本项目自制的透明渐变素材。

正式剧情由场景脚本显式开关特效。1-1-1 在旅店外、雪林和神社显示雪，进旅店、雪势转小和切黑时清除。日常行动、出行和 HUD 不根据日期或数值天气播放画面特效。
