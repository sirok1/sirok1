import argparse
from collections import Counter
from math import cos, radians, sin
from random import Random

from PIL import Image, ImageDraw, ImageSequence


PIXEL_SCALE = 2
POND_SIZE = (448, 256)
NEAREST = Image.Resampling.NEAREST


def water_surface():
    water_colors = [
        "#071923", "#091f2a", "#0b2630", "#0d2c37", "#10333d",
        "#133b43", "#16434a", "#1a4a50", "#1f5156",
    ]
    dither = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    pond = Image.new("RGB", POND_SIZE, water_colors[0])
    draw = ImageDraw.Draw(pond)

    for y in range(7, 249):
        for x in range(7, 441):
            distance = ((x - 232) / 232) ** 2 + ((y - 115) / 149) ** 2
            current = 0.39 * sin(y / 9 + x / 43) + 0.24 * sin(y / 5 - x / 58)
            shade = 7.2 - 3.8 * distance + current
            step = int(shade + dither[y % 4][x % 4] / 16)
            draw.point((x, y), fill=water_colors[max(0, min(step, 8))])

    return pond


def ripple(draw, center, radii, color, angle):
    x, y = center
    for index, radius in enumerate(radii):
        height = round(radius * 0.36)
        box = (x - radius, y - height, x + radius, y + height)
        start = angle + index * 23
        draw.arc(box, start, start + 113, fill=color)
        draw.arc(box, start + 159, start + 243, fill=color)


def lily_pad(draw, center, size, opening, light):
    x, y = center
    width, height = size
    box = (x - width, y - height, x + width, y + height)
    start, end = opening + 14, opening + 344
    draw.pieslice((box[0] + 1, box[1] + 3, box[2] + 1, box[3] + 3), start, end, fill="#09232b")
    draw.pieslice(box, start, end, fill="#367363" if light else "#245b51", outline="#103937")
    draw.arc((box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), 205, 318,
             fill="#68917a" if light else "#447f69")
    for angle in (opening + 68, opening + 141, opening + 219, opening + 290):
        tip = (round(x + (width - 3) * cos(radians(angle))),
               round(y + (height - 2) * sin(radians(angle))))
        draw.line(((x, y), tip), fill="#488372" if light else "#30695b")
    draw.point((x, y), fill="#83a086")


def blossom(draw, center, scale):
    x, y = center
    draw.ellipse((x - 10 * scale, y - 2 * scale, x + 10 * scale, y + 6 * scale), fill="#0b2932")

    petal = ((0, 2), (-4, -2), (-3, -6), (0, -9), (3, -6), (4, -2))
    for angle, color in zip(
        (0, 60, 120, 180, 240, 300),
        ("#f2b1a1", "#e5968d", "#bc6875", "#9d5069", "#c47780", "#f7cabb"),
    ):
        turn = radians(angle)
        points = [
            (x + round(scale * (px * cos(turn) - py * sin(turn))),
             y + round(scale * 0.72 * (px * sin(turn) + py * cos(turn))))
            for px, py in petal
        ]
        draw.polygon(points, fill=color)
    draw.ellipse((x - scale, y - scale, x + scale, y + scale), fill="#e6a76c")
    draw.point((x, y - 1), fill="#ffe2a6")


def draw_pond():
    pond = water_surface()
    draw = ImageDraw.Draw(pond)
    random = Random(97)
    for _ in range(190):
        x, y = random.randrange(13, 433), random.randrange(13, 243)
        length = random.choice((0, 0, 1, 2, 4, 7))
        ink = random.choice(("#19424a", "#205159", "#285b62", "#2e6569"))
        draw.line((x, y, x + length, y), fill=ink)

    for center, radii, color, angle in (
        ((58, 60), (25, 34, 47), "#316a6b", 20),
        ((378, 194), (22, 32, 45, 54), "#367171", 52),
        ((370, 45), (9, 15, 24), "#285a61", 140),
        ((74, 194), (10, 17, 26), "#2c6169", 5),
        ((175, 55), (13, 20, 33), "#27545c", 185),
        ((286, 133), (17, 33, 54), "#23555c", 300),
        ((170, 205), (15, 27, 38), "#2a5b63", 100),
    ):
        ripple(draw, center, radii, color, angle)

    for center, size, opening, light in (
        ((42, 49), (21, 12), 30, False),
        ((72, 46), (13, 8), 148, True),
        ((61, 68), (24, 14), 303, True),
        ((33, 83), (8, 5), 110, False),
        ((397, 187), (19, 11), 192, False),
        ((358, 188), (11, 7), 12, True),
        ((381, 206), (24, 14), 265, True),
        ((414, 215), (11, 7), 153, False),
    ):
        lily_pad(draw, center, size, opening, light)

    blossom(draw, (44, 58), 0.8)
    blossom(draw, (392, 194), 1.4)

    for x, y in ((29, 66), (87, 72), (112, 43), (73, 185), (98, 201),
                 (168, 52), (300, 208), (361, 45), (380, 49), (367, 211), (408, 185)):
        draw.point((x, y), fill="#81adaa")
        draw.point((x + 2, y + 1), fill="#4a8181")

    draw.rectangle((6, 6, 441, 249), outline="#29505a")
    for x, y, dx, dy in ((6, 6, 1, 1), (441, 6, -1, 1), (6, 249, 1, -1), (441, 249, -1, -1)):
        draw.line(((x, y + 13 * dy), (x, y), (x + 13 * dx, y)), fill="#69958f")
        draw.line(((x + 3 * dx, y + 9 * dy), (x + 3 * dx, y + 3 * dy),
                   (x + 9 * dx, y + 3 * dy)), fill="#45716f")

    return pond.resize(tuple(side * PIXEL_SCALE for side in POND_SIZE), NEAREST)


def render_animation(source, destination):
    pond = draw_pond()
    fish_frames = []
    durations = []
    fish_colors = Counter()
    with Image.open(source) as koi:
        loop = koi.info.get("loop", 0)
        for frame in ImageSequence.Iterator(koi):
            fish = frame.convert("RGBA")
            fish.thumbnail((pond.height, pond.height), NEAREST)
            fish_frames.append(fish)
            durations.append(frame.info.get("duration", 70))
            for count, (r, g, b, alpha) in fish.getcolors(fish.width * fish.height):
                if alpha:
                    fish_colors[r, g, b] += count

    # A single palette keeps the water identical across frames so GIF can store
    # just the changed pixels. Leave one entry free for transparent deltas.
    water_colors = {color for _, color in pond.getcolors(255)}
    for color in water_colors:
        fish_colors.pop(color, None)
    palette_colors = sorted(water_colors)
    palette_colors.extend(color for color, _ in fish_colors.most_common(255 - len(water_colors)))
    color_indices = {color: index for index, color in enumerate(palette_colors)}
    palette_colors += [palette_colors[0]] * (256 - len(palette_colors))
    palette_data = [channel for color in palette_colors for channel in color]
    palette = Image.new("P", (1, 1))
    palette.putpalette(palette_data)
    water = Image.frombytes("P", pond.size, bytes(color_indices[color] for color in pond.get_flattened_data()))
    water.putpalette(palette_data)

    frames = []
    for fish in fish_frames:
        frame = water.copy()
        offset = ((pond.width - fish.width) // 2, (pond.height - fish.height) // 2)
        indexed_fish = fish.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
        frame.paste(indexed_fish, offset, fish.getchannel("A"))
        frames.append(frame)

    frames[0].save(destination, save_all=True, append_images=frames[1:],
                   duration=durations, loop=loop, disposal=1, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Composite an animated koi into a pixel-art pond.")
    parser.add_argument("source", help="Transparent koi GIF")
    parser.add_argument("destination", help="Output pond GIF")
    args = parser.parse_args()
    render_animation(args.source, args.destination)
