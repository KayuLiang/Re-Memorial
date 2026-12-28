# 剧情天气：同一 weather 标签互相替换；闪电独立于天气。
# 用法和层级示例见 docs/WEATHER_EFFECTS.md。
image weather snow = Fixed(
    SnowBlossom("images/effects/weather/snow_far.png", count=350, border=80, xspeed=(170, 250), yspeed=(170, 250), fast=True),
    SnowBlossom("images/effects/weather/snow_mid.png", count=180, border=90, xspeed=(300, 420), yspeed=(300, 420), fast=True),
    SnowBlossom("images/effects/weather/snow_near.png", count=50, border=120, xspeed=(490, 650), yspeed=(490, 650), fast=True),
    xysize=(2560, 1440))

image weather rain = Fixed(
    SnowBlossom("images/effects/weather/rain_far.png", count=120, border=150, xspeed=(-150, -100), yspeed=(850, 1100), fast=True),
    SnowBlossom("images/effects/weather/rain_mid.png", count=95, border=160, xspeed=(-230, -170), yspeed=(1200, 1500), fast=True),
    SnowBlossom("images/effects/weather/rain_near.png", count=45, border=180, xspeed=(-300, -240), yspeed=(1600, 1900), fast=True),
    xysize=(2560, 1440))

image weather_lightning:
    Solid("#dceaff")
    alpha 0.0
    linear 0.035 alpha 0.55
    linear 0.10 alpha 0.08
    linear 0.035 alpha 0.38
    linear 0.38 alpha 0.0
