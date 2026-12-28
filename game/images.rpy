# Art asset labels.

image bg doctor_office = Transform("images/bg/bg_doctor_office.png", xysize=(2560, 1440))
image bg nurse_station = Transform("images/bg/bg_nurse_station.png", xysize=(2560, 1440))
image bg bathroom = Transform("images/bg/bg_bathroom.png", xysize=(2560, 1440))
image bg hospital_corridor = Transform("images/bg/bg_hospital_corridor.png", xysize=(2560, 1440))
image bg hospital_entrance = Transform("images/bg/bg_hospital_entrance.png", xysize=(2560, 1440))
image bg train_station = Transform("images/bg/bg_train_station.png", xysize=(2560, 1440))
image bg train_platform = Transform("images/bg/bg_train_platform.png", xysize=(2560, 1440))
image bg train_carriage = Transform("images/bg/bg_train_carriage.png", xysize=(2560, 1440))
image bg mountain_station_placeholder = Composite(
    (2560, 1440),
    (0, 0), Solid("#2f3b46"),
    (1013, 667), Text("神山山脚车站 背景占位", size=75, color="#ffffff")
)
image bg hotel_bathroom = "images/bg/bg_hotel_bathroom.png"
image bg mountain_inn_interior = "images/bg/bg_mountain_inn_interior.png"
image bg mountain_inn_exterior = "images/bg/bg_mountain_inn_exterior.png"
image bg mountain_shrine = "images/bg/bg_mountain_shrine.png"
image bg snow_forest = "images/bg/bg_snow_forest.png"

image bg ami_bedroom = "images/bg/bg_ami_bedroom.png"
image bg ami_living_room = "images/bg/bg_ami_living_room.png"
image bg ami_front_door = "images/bg/bg_ami_front_door.png"
image bg ami_bathroom = "images/bg/bg_ami_bathroom.png"
image bg ami_storage_room = "images/bg/bg_ami_storage_room.png"
image bg ami_hallway = "images/bg/bg_ami_hallway.png"

image bg bedroomfro_home = "images/bg/bg_bedroomfro_home.png"
image bg frontdoorpal_home = "images/bg/bg_frontdoorpal_home.png"
image bg livingroompal_home = "images/bg/bg_livingroompal_home.png"
image bg roompal_home = "images/bg/bg_roompal_home.png"
image bg frontdoorcarol_home = "images/bg/bg_frontdoorcarol_home.png"
image bg livingroomcarol_home = "images/bg/bg_livingroomcarol_home.png"
image bg bedroomcarol_home = "images/bg/bg_bedroomcarol_home.png"

# Legacy scene names kept for existing story references and saves.
image bg mountain_inn_placeholder = "bg mountain_inn_interior"
image bg snow_forest_placeholder = "bg snow_forest"
image bg mountain_shrine_placeholder = "bg mountain_shrine"

# Horizontal anchors follow the face rather than the tail-inclusive canvas.
transform fro_left:
    xpos 0.2785
    xanchor 0.695
    yalign 1.0
    yoffset 800
    zoom 0.56

transform fro_underwear_left:
    xpos 0.2785
    xanchor 0.695
    yalign 1.0
    yoffset 800
    zoom 0.56

transform fro_casual_left:
    xpos 0.2785
    xanchor 0.695
    yalign 1.0
    yoffset 800
    zoom 0.56

transform ami_casual_right:
    xpos 0.7215
    xanchor 0.59
    yalign 1.0
    yoffset 800
    zoom 0.56

# Keep the existing story transform name; Pal joins the pair in the middle.
transform pal_casual_right:
    xpos 0.50
    xanchor 0.51
    yalign 1.0
    yoffset 800
    zoom 0.56

image fro underwear default = "images/sprites/fro/spr_fro_underwear_default.png"
image fro hospital_pajamas default = "images/sprites/fro/spr_fro_hospital_pajamas_default.png"
image fro casual default = "images/sprites/fro/spr_fro_casual_default.png"
image ami underwear default = "images/sprites/ami/spr_ami_underwear_default.png"
image ami casual default = "images/sprites/ami/spr_ami_casual_default.png"
image pal casual default = "images/sprites/pal/spr_pal_casual_default.png"
image pal casual nobag = "images/sprites/pal/spr_pal_casual_nobag.png"
image pal sleeveless default = "images/sprites/pal/spr_pal_sleeveless_default.png"
image pal shirtless default = "images/sprites/pal/spr_pal_shirtless_default.png"
image pal underwear default = "images/sprites/pal/spr_pal_underwear_default.png"

# The raised-arm wink uses the same baked outline as the other full sprites.
image pal underwear wink_armraised = "images/sprites/pal/spr_pal_underwear_wink_armraised.png"
image pal shirtless wink_armraised = "images/sprites/pal/spr_pal_shirtless_wink_armraised.png"
image pal sleeveless wink_armraised = "images/sprites/pal/spr_pal_sleeveless_wink_armraised.png"
image pal sleeveless_bag wink_armraised = "images/sprites/pal/spr_pal_sleeveless_bag_wink_armraised.png"
image pal casual wink_armraised = "images/sprites/pal/spr_pal_casual_wink_armraised.png"

# The same eye expression can also be used with the original pose.
define pal_wink_eye = "images/sprites/pal/spr_pal_wink_eye.png"
image pal underwear wink = Composite((2160, 3840), (0, 0), "pal underwear default", (881, 581), pal_wink_eye)
image pal shirtless wink = Composite((2160, 3840), (0, 0), "pal shirtless default", (881, 581), pal_wink_eye)
image pal sleeveless wink = Composite((2160, 3840), (0, 0), "pal sleeveless default", (881, 581), pal_wink_eye)
image pal casual nobag_wink = Composite((2160, 3840), (0, 0), "pal casual nobag", (881, 581), pal_wink_eye)
image pal casual wink = Composite((2160, 3840), (0, 0), "pal casual default", (881, 581), pal_wink_eye)
