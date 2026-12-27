"""Grade Maksym Kaharlytskyi's Berlin photograph for the folded map. See MAP.md."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageFilter, ImageOps

OUT = Path(__file__).resolve().parent


def grade(source):
    # Keep the antenna tip, the train and the sweep of the tracks in the same frame.
    h = round(source.height * .948)
    w = round(h * 93 / 147)
    x = round(source.width * .278)
    photo = source.crop((x, 0, x+w, h)).resize((1395, 2205), Image.Resampling.LANCZOS)
    photo = photo.filter(ImageFilter.UnsharpMask(radius=9, percent=34, threshold=4))
    rgb = np.asarray(photo, dtype=np.float32)
    lum = rgb @ np.array([.213, .715, .072], dtype=np.float32)

    # Split tones for offset print. Hold blue detail in the shade and warm the rails.
    points = [0, 26, 59, 110, 170, 218, 255]
    inks = [[10, 25, 44], [28, 49, 65], [65, 82, 90], [134, 139, 136],
            [196, 193, 181], [235, 228, 213], [255, 252, 238]]
    tones = np.stack([np.interp(lum, points, col) for col in zip(*inks)], axis=-1)
    color = tones + 1.29 * (rgb - lum[..., None])

    # Graduated blue filter on the sky. Luminance weighting retains the tower silhouette.
    y = np.linspace(0, 1, photo.height)[:, None]
    sky = np.clip((lum - 92) / 67, 0, 1) * np.clip((.54 - y) / .55, 0, 1)
    color += sky[..., None] * [-88, -26, 27]

    # Warm up sunlit yellows on the S-Bahn livery, preserving the original lettering.
    yellow = np.clip((rgb[..., 0] - rgb[..., 2]) / 44, 0, 1)
    color += yellow[..., None] * [11, 1, -11]
    return Image.fromarray(np.clip(color, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Uncropped original, Unsplash zHfNIE61r2o')
    parser.add_argument('--profile', default='C:/Windows/System32/spool/drivers/color/RSWOP.icm',
                        help='CMYK output profile for the photograph')
    args = parser.parse_args()
    with Image.open(args.source) as raw:
        image = grade(ImageOps.exif_transpose(raw).convert('RGB'))
    cmyk = ImageCms.profileToProfile(image, ImageCms.createProfile('sRGB'), args.profile,
                                     outputMode='CMYK', renderingIntent=ImageCms.Intent.PERCEPTUAL)
    cmyk.info.clear()  # DeviceCMYK throughout the PDF, no extra profile in the JPEG.
    cmyk.save(OUT / 'cover-photo.jpg', quality=97, subsampling=0, dpi=(381, 381))
