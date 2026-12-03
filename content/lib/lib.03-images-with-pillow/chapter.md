# Library 3: Images with Pillow

A photo on your phone, a logo on a web page, a chart saved by matplotlib, a scanned form: all are **images**, and sooner or later a program has to handle them. Make a small copy for a web page. Convert a folder of pictures from one format to another. Put a name on every photo. Cut the part that matters. Check that an upload really is a picture. Prepare pictures for a machine-learning model.

The library for all of this in Python is **Pillow**. (You install it as `pillow`, but you import it as `PIL`, the name of the old library it grew from: `from PIL import Image`.) This chapter is a **tutorial and a reference**: you will use almost every main control of the library, see the real output of each, and build three small projects.

There are **no graded problems** in this module. The chapter is the whole module. Read it with a Python prompt open next to you, type the examples, change them, and break them on purpose.

By the end you can:

- **Explain** what an image is in memory (a grid of numbers) and choose the right **mode**: `L`, `RGB`, `RGBA`, `P`, `1`.
- **Open, convert and save** images in other formats, and explain why a **PNG keeps transparency and a JPEG does not**.
- **Resize, crop, rotate, fit and paste**, and get the coordinate rules right (they are not all the same).
- **Draw** shapes and text, including a semi-transparent watermark.
- **Filter and measure**: blur, sharpen, find edges, brighten, compare two images, and read statistics from the pixels.
- **Process a whole folder safely**: originals are never touched, one bad file never stops the batch, and a report tells you what happened.
- **Avoid** the traps that surprise everyone once.

Along the way you will answer these questions:

- Why does a `1920 x 1080` photo need about 6 MB in memory when its JPEG file is much smaller?
- What is the difference between `resize` and `thumbnail`, and why does `img = img.thumbnail(...)` give you `None`?
- Is the crop box `(x, y, width, height)`? (No.) And is `size` `(width, height)` or `(height, width)`?
- Why does a photo from a phone appear **sideways** after I process it?
- Why does saving a transparent image as JPEG fail, and what is the right way to do it?
- How do I add text to an image so that it is readable on both dark and bright pictures?
- How do I make a batch tool that cannot destroy my originals?

Prerequisites: core.12 (files and `pathlib`), core.13 (modules and environments) and core.07 (exceptions). Section 2.4 shows the bridge to numpy; you can skip it if you do not know numpy yet.

## How to use this chapter

- **Install once.** In this course the library is in an optional group: `pip install -e ".[lib]"`, or with uv, `uv pip install pillow`. The first example prints the version.
- Code blocks marked `python run` share **one session**, in order, like a notebook: a name defined in an early block (like `LAB` or `ascii_art`) is still there in later blocks. If you run an example on its own, copy the first block of section 1 before it.
- **No picture files are needed.** Every example makes its own images with code, in a **scratch folder** (`LAB`) that is removed when Python ends. Your own files are never touched.
- **You will not see pictures in this text**, so a few small helpers (defined in section 1) show images as **numbers** and as **text art** (`ascii_art`), which is enough to check what the code did. To look at a real picture, save it to a file and open the file, or call `img.show()` in your own session.
- The text under each example is the **real output** of that code. Values that depend on the machine or on the library version (file sizes, the version number) are labelled.
- Where a block says "Predict the output", decide first, then open the hidden answer.
- Boxes marked "Visualise it" are optional: you can paste them into any AI chat that can draw, to see the idea as a picture. The chapter works without them.
- Section 10 is a **controls table**: every function of the chapter on one page. Section 11 holds **three projects**. Read them last, or jump to them when you need a pattern.

## 1. What an image is

### 1.1 A grid of numbers

A digital image is a **rectangle of pixels**. Each pixel is a small number or a few numbers that say "how bright" or "which colour". There is no curve and no object inside, only the grid. That is why enlarging a picture too much shows squares, and why every operation in this chapter is, underneath, arithmetic on a grid.

Pillow's main class is `Image`. Two things to learn first:

- **`size` is `(width, height)`.**
- **A pixel is addressed `(x, y)`**, with **`(0, 0)` at the top-left corner**, `x` growing to the right and `y` growing **downwards**. (Not like a maths graph, where `y` goes up.)

First the setup block for the whole chapter: imports, the scratch folder, and two helpers that let us *see* an image as text.

```python run
import atexit
import hashlib
import io
import random
import shutil
import subprocess
import sys
import tempfile
import textwrap
import warnings
from importlib.metadata import version
from pathlib import Path

from PIL import (Image, ImageChops, ImageColor, ImageDraw, ImageEnhance, ImageFilter,
                 ImageFont, ImageOps, ImageStat, features)

LAB = Path(tempfile.mkdtemp(prefix="pillow_lab_"))          # scratch folder for all examples
atexit.register(shutil.rmtree, LAB, ignore_errors=True)     # removed when Python ends

RAMP = " .:-=+*#%@"                                          # from dark to bright


def ascii_art(img, width=40):
    """Draw an image as text: one character per pixel, brighter pixel = denser character."""
    gray = img.convert("L")
    height = max(1, round(gray.height * width / gray.width * 0.5))   # characters are about twice as tall as wide
    gray = gray.resize((width, height))
    rows = ("".join(RAMP[min(9, gray.getpixel((x, y)) * 10 // 256)] for x in range(width))
            for y in range(height))
    return "\n".join(rows)


def grain(size, seed=1, mean=128, spread=30):
    """A grey image of random-looking grain. The seed makes it the SAME every run, so outputs are repeatable."""
    rnd = random.Random(seed)
    data = bytes(min(255, max(0, round(rnd.gauss(mean, spread)))) for _ in range(size[0] * size[1]))
    return Image.frombytes("L", size, data)


def hramp(n):
    """A horizontal ramp of n pixels (mode L): dark on the left, bright on the right."""
    return Image.linear_gradient("L").transpose(Image.Transpose.ROTATE_90).resize((n, 1), Image.Resampling.NEAREST)


def write(name, text, folder=LAB):
    """Write a small text file (dedented, first newline dropped) into the scratch folder; return its path."""
    path = Path(folder) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
    return path


def grid(img):
    """Print every pixel of a SMALL image, row by row."""
    for y in range(img.height):
        print(" ".join(f"{str(img.getpixel((x, y))):>16}" for x in range(img.width)))


print("Pillow", version("pillow"))                           # machine-specific: your version may differ
print("text drawing (FreeType) available:", features.check("freetype2"))
print("JPEG support:", features.check("jpg"), "| PNG needs zlib:", features.check("zlib"))
```

```text
Pillow 13.0.0
text drawing (FreeType) available: True
JPEG support: True | PNG needs zlib: True
```

`features.check(...)` tells you which optional parts your Pillow build has. Text drawing (section 6) needs `freetype2`; the normal wheels from `pip` have all of them.

### 1.2 A first image, pixel by pixel

```python run
tiny = Image.new("RGB", (4, 3), "red")        # width 4, height 3, filled with red
print("size:", tiny.size, "| width:", tiny.width, "| height:", tiny.height)
print("mode:", tiny.mode, "| bands:", tiny.getbands())

tiny.putpixel((1, 0), (0, 255, 0))             # x=1, y=0: second pixel of the top row
tiny.putpixel((3, 2), (0, 0, 255))             # x=3, y=2: last pixel of the bottom row
grid(tiny)

print()
print("out of range:", end=" ")
try:
    tiny.getpixel((4, 0))                      # x=4 does not exist: valid x is 0..3
except IndexError as error:
    print("IndexError:", error)
```

```text
size: (4, 3) | width: 4 | height: 3
mode: RGB | bands: ('R', 'G', 'B')
     (255, 0, 0)      (0, 255, 0)      (255, 0, 0)      (255, 0, 0)
     (255, 0, 0)      (255, 0, 0)      (255, 0, 0)      (255, 0, 0)
     (255, 0, 0)      (255, 0, 0)      (255, 0, 0)      (0, 0, 255)

out of range: IndexError: image index out of range
```

Read the grid: 3 rows (the height), 4 columns (the width). The green pixel is in the **top row, second column**, the blue one in the **bottom row, last column**. `(4, 0)` is outside, because the valid `x` values are `0, 1, 2, 3`: **indexes start at 0, as in a list**.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a grid of 4 columns and 3 rows of coloured squares: all red, except the second square of the top row which is green and the last square of the bottom row which is blue. Number the columns 0 to 3 along the top (x) and the rows 0 to 2 down the left side (y), with the origin (0,0) marked at the top-left corner. Add a callout 'size = (4, 3) = (width, height)' and arrows showing x growing to the right and y growing DOWN. Write the three-number colour (R, G, B) inside each of the three special squares."

### 1.3 Modes: how many numbers per pixel

The **mode** says what the numbers of one pixel mean. You will meet five all the time.

| Mode | Numbers per pixel | Meaning | Typical use |
|---|---|---|---|
| `1` | 1 bit | black or white | scanned text, masks |
| `L` | 1 (0 to 255) | **luminance**: a grey level, 0 black, 255 white | grayscale, masks, "alpha" layers |
| `RGB` | 3 (0 to 255 each) | red, green, blue | photos, screens |
| `RGBA` | 4 | RGB plus **alpha** (opacity: 0 transparent, 255 solid) | logos, icons, overlays |
| `P` | 1 (an index) | an index into a **palette** of up to 256 colours | GIF files, small graphics |

(Others exist: `CMYK` for printing, `LA` for grey with alpha, `I` and `F` for whole and decimal numbers in science. Section 4 converts between modes.)

The mode decides how much **memory** an image needs. Let us measure with `tobytes()`, which returns the raw pixel data:

```python run
for mode in ("1", "L", "RGB", "RGBA"):
    raw = Image.new(mode, (100, 50)).tobytes()
    print(f"mode {mode:<5} 100 x 50 pixels = 5000 pixels -> {len(raw):>6} bytes")
```

```text
mode 1     100 x 50 pixels = 5000 pixels ->    650 bytes
mode L     100 x 50 pixels = 5000 pixels ->   5000 bytes
mode RGB   100 x 50 pixels = 5000 pixels ->  15000 bytes
mode RGBA  100 x 50 pixels = 5000 pixels ->  20000 bytes
```

`L` uses one byte per pixel, `RGB` three, `RGBA` four. Mode `1` packs eight pixels into a byte (each row is padded to whole bytes, which is why it is 650 and not 625).

> **Predict the output.** A photo is `1920 x 1080` pixels, mode `RGB`. How many bytes does it take **in memory** once Pillow has loaded it? Its JPEG file on disk is only a few hundred kilobytes. Why the difference, and what does it mean for a program that opens a thousand photos at once?

<details><summary>Answer</summary>

`1920 * 1080 * 3 = 6,220,800` bytes, about **6 MB**. A JPEG file is a **compressed** description of the same grid; to work on pixels Pillow must expand it to the full grid. So the file size tells you nothing about the memory cost: 1,000 photos of this size held open at once would need about 6 GB. A batch tool opens **one image at a time**, finishes it, and lets it go (section 8). A 12-megapixel phone photo needs about 36 MB as RGB.

</details>

### 1.4 Colours: names, hex codes and tuples

Everywhere Pillow wants a colour you can give a **name** (`"red"`, `"steelblue"`), a **hex code** (`"#ff8000"`), a **tuple** `(255, 128, 0)`, or for mode `L` just a **number**. `ImageColor.getrgb` shows how Pillow reads them:

```python run
print(ImageColor.getrgb("steelblue"))
print(ImageColor.getrgb("#ff8000"))
print(ImageColor.getrgb("hsl(120, 100%, 50%)"))      # hue, saturation, lightness
print(Image.new("L", (1, 1), 200).getpixel((0, 0)))   # a grey level is a plain number
print(Image.new("RGBA", (1, 1), (255, 0, 0, 128)).getpixel((0, 0)))   # red at half opacity
```

```text
(70, 130, 180)
(255, 128, 0)
(0, 255, 0)
200
(255, 0, 0, 128)
```

### 1.5 When *not* to use Pillow

Pillow is the standard tool for **reading, writing, resizing, drawing on and simply changing** image files. It is **not** a computer-vision library. For finding faces or lines, tracking objects or heavy filtering, look at OpenCV or scikit-image (which work on numpy arrays; Pillow converts to and from them, section 2.4). For vector graphics (SVG) or charts, use a drawing tool or matplotlib and then let Pillow post-process the saved file. Rule of thumb: **if you can say what you want in terms of "make a copy that is smaller / cropped / converted / marked", Pillow is the right tool.**

## 2. Making images and reading pixels

### 2.1 `Image.new` and ready-made patterns

`Image.new(mode, size, color)` makes a filled rectangle. Most test images in this chapter are made with it and a little drawing. Pillow also ships two generators that are handy for experiments:

```python run
bar = Image.linear_gradient("L")           # 256 x 256: black at the top, white at the bottom
print(bar.size, bar.getpixel((0, 0)), bar.getpixel((0, 128)), bar.getpixel((0, 255)))

noise = Image.effect_noise((64, 64), 40)    # random grey grain around the middle grey (128); different on every run
low, high = noise.getextrema()
print("noise extrema inside 0..255:", low >= 0 and high <= 255)
print("this chapter uses its own seeded grain() instead, so that outputs repeat:", grain((4, 1)).tobytes() == grain((4, 1)).tobytes())

small = bar.resize((24, 12))
print(ascii_art(small, 24))
```

```text
(256, 256) 0 128 255
noise extrema inside 0..255: True
this chapter uses its own seeded grain() instead, so that outputs repeat: True
                        
::::::::::::::::::::::::
========================
++++++++++++++++++++++++
########################
@@@@@@@@@@@@@@@@@@@@@@@@
```

The text art shows the gradient: dark at the top, bright at the bottom.

### 2.2 `getpixel`, `putpixel`: fine for a few pixels, slow for many

`getpixel` and `putpixel` are perfect for checking a value or fixing a corner. They are **far too slow to loop over a whole image** in Python (a 12-megapixel photo has 12 million pixels). To change many pixels at once use the whole-image tools: `point`, `paste`, `ImageChops`, `ImageOps`, `ImageFilter` (sections 5 to 7) or numpy (section 2.4). They run in compiled code.

### 2.3 Whole-image data: `tobytes`, `frombytes`, `putdata`

```python run
levels = bytes([0, 64, 128, 255, 255, 128, 64, 0])        # 8 pixels
strip = Image.frombytes("L", (4, 2), levels)               # 4 wide, 2 high: the bytes fill the rows in order
grid(strip)
print(list(strip.tobytes()))

other = Image.new("L", (4, 2))
other.putdata([10, 20, 30, 40, 50, 60, 70, 80])            # also row by row
print(list(other.tobytes()))
```

```text
               0               64              128              255
             255              128               64                0
[0, 64, 128, 255, 255, 128, 64, 0]
[10, 20, 30, 40, 50, 60, 70, 80]
```

Pixel data is stored **row after row, from the top-left**. That one fact explains most "my picture is skewed" bugs: if the width you give `frombytes` is wrong by one, every row starts one pixel off.

(Older code uses `img.getdata()` to read all pixels. Newer versions of Pillow deprecate it in favour of `get_flattened_data()`. `tobytes()` works in every version, so this chapter uses it.)

### 2.4 The bridge to numpy

If you know numpy (ds and da tracks), an image becomes a **3-dimensional array** with `np.asarray`, and an array becomes an image with `Image.fromarray`. Skip this part if numpy is new to you.

```python run
import numpy as np

photo = Image.new("RGB", (5, 3), (1, 2, 3))             # 5 wide, 3 high
array = np.asarray(photo)
print("array shape (rows, columns, channels):", array.shape, array.dtype)
print("size of the image (width, height):    ", photo.size)
print("writable:", array.flags.writeable, "| after np.array(...) copy:", np.array(photo).flags.writeable)

back = Image.fromarray(np.zeros((3, 5), dtype=np.uint8))   # a 2-D uint8 array becomes mode L
print(back.mode, back.size)
```

```text
array shape (rows, columns, channels): (3, 5, 3) uint8
size of the image (width, height):     (5, 3)
writable: False | after np.array(...) copy: True
L (5, 3)
```

Three facts to keep:

1. **The shape is `(height, width, channels)`**, the opposite order of `size`, which is `(width, height)`. Rows come first in an array, as in any table.
2. `np.asarray` gives a **read-only** array on the same data; `np.array(img)` gives a writable **copy**.
3. The dtype is **`uint8`** (0 to 255). It does not clip: `200 + 100` wraps around to `44`. Trap 7.7 shows what that does to a picture.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw one 5-wide, 3-high image as a coloured grid, and next to it the same data as a numpy array drawn as a stack of three 3-row by 5-column tables labelled 'R', 'G', 'B' (channel 0, 1, 2). Label the image with 'size = (5, 3) = (width, height)' and the array with 'shape = (3, 5, 3) = (rows, columns, channels)'. Draw a red double arrow between '5' on the image and the second axis of the array, and between '3' and the first axis, to show that the order swaps."

## 3. Opening, saving and formats

### 3.1 Save a file and open it again

`img.save(path)` writes the file; the **format is chosen by the file extension** (`.png`, `.jpg`, `.webp`, ...). `Image.open(path)` opens it. First we make a small picture to work with: two white shapes on black.

```python run
scene = Image.new("RGB", (60, 30), "black")
draw = ImageDraw.Draw(scene)                       # a "pen" for this image (section 6)
draw.rectangle((2, 2, 27, 27), fill="white")
draw.ellipse((32, 2, 57, 27), fill=(200, 200, 200))
print(ascii_art(scene, 30))

path = LAB / "scene.png"
scene.save(path)

opened = Image.open(path)
print()
print("class:", type(opened).__name__, "| format:", opened.format, "| mode:", opened.mode, "| size:", opened.size)
print("file still open before load:", opened.fp is not None)
opened.load()                                       # now the pixels are read
print("file still open after load: ", opened.fp is not None)
```

```text
 =+++++++++++=     .:---:.    
 @@@@@@@@@@@@@   .+##%%%##+.  
 @@@@@@@@@@@@@  :#%#######%#: 
 @@@@@@@@@@@@@  *%#########%* 
 @@@@@@@@@@@@@  *%#########%* 
 @@@@@@@@@@@@@  :#%#######%#: 
 @@@@@@@@@@@@@   .+##%%%##+.  
 =+++++++++++=     .:---:.    

class: PngImageFile | format: PNG | mode: RGB | size: (60, 30)
file still open before load: True
file still open after load:  False
```

Two details of `Image.open` shape everything that follows:

1. **It is lazy.** `open` reads only the **header** (format, size, mode). The pixels are read on the first real use, or when you call `load()`. That makes opening a thousand files to check their sizes fast.
2. While the file is not fully read, Pillow keeps it **open**. Use a `with` block (3.4) so that it is always closed.

### 3.2 Formats, and which one for what

| Format | Compression | Transparency | Colours | Best for |
|---|---|---|---|---|
| **PNG** | lossless | yes (alpha channel) | up to 16 million | logos, screenshots, diagrams, anything with sharp edges or transparency |
| **JPEG** | **lossy** | **no** | 16 million | photographs |
| **WebP** | lossy or lossless | yes | 16 million | web images; usually smaller than PNG or JPEG |
| **GIF** | lossless | one transparent colour | **256** | simple animations, tiny graphics |
| **BMP** | none | usually no | 16 million | simple exchange, large files |
| **TIFF** | several | yes | many | scanning, printing, science |

"Lossy" means the file does **not** reproduce the pixels exactly: it throws away detail the eye is unlikely to miss, to get a smaller file. Every time a JPEG is saved, a little more is lost (trap 9.7). "Lossless" means that opening the file gives back **exactly** the same pixels.

Which one is smaller depends on the **picture**. Let us measure on two kinds, saving to memory with `io.BytesIO` (no files):

```python run
photo = grain((200, 150), 1, 128, 30).convert("RGB")            # grainy, like a photo: no flat areas
diagram = Image.new("RGB", (200, 150), "white")                  # a diagram: few flat colours
ImageDraw.Draw(diagram).rectangle((20, 20, 120, 100), fill=(30, 90, 200))


def size_in(img, fmt, **options):
    buffer = io.BytesIO()
    img.save(buffer, fmt, **options)
    return len(buffer.getvalue())


print(f"{'format':<14}{'grainy photo':>14}{'flat diagram':>14}   (bytes; measured here, Pillow {version('pillow')})")
for label, fmt, options in (("BMP", "BMP", {}), ("PNG", "PNG", {}), ("PNG optimize", "PNG", {"optimize": True}),
                            ("JPEG q=95", "JPEG", {"quality": 95}), ("JPEG q=75", "JPEG", {"quality": 75}),
                            ("JPEG q=20", "JPEG", {"quality": 20}), ("WEBP q=75", "WEBP", {"quality": 75})):
    print(f"{label:<14}{size_in(photo, fmt, **options):>14,}{size_in(diagram, fmt, **options):>14,}")
```

```text
format          grainy photo  flat diagram   (bytes; measured here, Pillow 13.0.0)
BMP                   90,054        90,054
PNG                   63,650           494
PNG optimize          59,353           368
JPEG q=95             23,053         2,761
JPEG q=75             12,543         2,148
JPEG q=20              4,195         1,690
WEBP q=75             11,842           310
```

The exact numbers belong to this machine and this Pillow version, but the **pattern** is stable: for grainy photographic content, PNG barely beats the raw BMP while JPEG is several times smaller; for the flat diagram, PNG is already tiny, JPEG is several times **bigger** than the PNG and still adds blur around the edges, and WebP is smaller than both. `quality` (1 to 95) trades size for fidelity; around 75 to 85 is the usual choice for photos. **Rule: photographs to JPEG (or WebP), everything with sharp edges, text or transparency to PNG.**

### 3.3 Why a PNG keeps transparency and a JPEG does not

Transparency is a **fourth number per pixel**, the *alpha* (0 = invisible, 255 = solid). Whether it survives depends on whether the **file format has a place to store it**:

- PNG stores every channel separately and exactly, **including alpha**.
- JPEG stores brightness and two colour-difference channels, compressed in small blocks. It was designed for camera photographs, which are never transparent, so **there is no alpha channel in the format at all**.

Pillow does not guess what you want; it refuses:

```python run
logo = Image.new("RGBA", (40, 20), (0, 0, 0, 0))                 # fully transparent
ImageDraw.Draw(logo).ellipse((5, 2, 34, 17), fill=(255, 0, 0, 128))   # a half-transparent red disc

png = io.BytesIO()
logo.save(png, "PNG")
png.seek(0)
reloaded = Image.open(png)
print("PNG round trip:", reloaded.mode, "| centre:", reloaded.getpixel((20, 10)), "| corner:", reloaded.getpixel((0, 0)))

try:
    logo.save(io.BytesIO(), "JPEG")
except OSError as error:
    print("JPEG:", type(error).__name__ + ":", error)
```

```text
PNG round trip: RGBA | centre: (255, 0, 0, 128) | corner: (0, 0, 0, 0)
JPEG: OSError: cannot write mode RGBA as JPEG
```

The error is a **gift**: silently dropping the alpha would turn the transparent corner into a black (or random) rectangle. To save as JPEG you decide what is behind the picture: **flatten** it onto a background first.

```python run
def flatten(img, background="white"):
    """Return an RGB copy of `img`, with transparent parts replaced by `background`."""
    rgba = img.convert("RGBA")
    base = Image.new("RGB", rgba.size, background)
    base.paste(rgba, mask=rgba.getchannel("A"))        # alpha says how much of the logo to use per pixel
    return base


flat = flatten(logo, "white")
print(flat.mode, "| centre:", flat.getpixel((20, 10)), "| corner:", flat.getpixel((0, 0)))
print("on dark blue, centre:", flatten(logo, (0, 0, 80)).getpixel((20, 10)))
print("JPEG bytes written:", size_in(flat, "JPEG") > 0)
```

```text
RGB | centre: (255, 127, 127) | corner: (255, 255, 255)
on dark blue, centre: (128, 0, 40)
JPEG bytes written: True
```

The half-transparent red became light red on white (`(255, 127, 127)`: half red, half white) and **darker red on dark blue**: the result depends on what is behind, exactly like a real sheet of coloured glass. `paste(image, mask=...)` is the tool that does this; we meet it again in 5.6 and 6.4. Keep `flatten`: the batch tools of section 8 and 11 use it.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a half-transparent red disc (a logo) held in front of three backgrounds side by side: white, dark blue, and a chequered pattern. Show the resulting colour of the disc centre on each: light red (255,127,127) on white, dark red (128,0,40) on dark blue. Below, two file icons: 'PNG: stores R, G, B and A (a fourth grey picture called the alpha mask)' and 'JPEG: stores only three channels, no alpha', with a red arrow from the mask to the JPEG icon labelled 'nowhere to put it: OSError'."

> **Predict the output.** A PNG has a pixel `(255, 0, 0, 0)` (red, alpha 0: fully transparent). What does `img.convert("RGB").getpixel(...)` give for it? What does `flatten(img, "white")` give? Why are they different?

<details><summary>Answer</summary>

`convert("RGB")` gives `(255, 0, 0)`: it simply **drops the fourth number**, so the colour that was hidden under the transparency appears (red). `flatten(img, "white")` gives `(255, 255, 255)`: it uses the alpha as a mask, and alpha 0 means "show only the background". The colour stored under a transparent pixel is arbitrary (often black), which is why a plain `convert` can turn a transparent logo into a black box. Always flatten.

</details>

### 3.4 Always close what you open

```python run
with Image.open(path) as picture:                   # the file is closed when the block ends
    print("inside the block:", picture.size)
    smaller = picture.resize((30, 15))              # a NEW image: its pixels are already in memory

print("after the block, size:", picture.size)       # the header information stays
print("the copy still works :", smaller.size, smaller.getpixel((15, 7)))
```

```text
inside the block: (60, 30)
after the block, size: (60, 30)
the copy still works : (30, 15) (10, 10, 10)
```

Rule of thumb: **inside the `with`, make the result you need** (a resized, converted or copied image); outside it, use only that result. Using the opened image itself after the block is trap 9.5.

You can also open from memory: `Image.open(io.BytesIO(data))`, for example for bytes that came from a web request or a database.

### 3.5 What goes wrong when opening

```python run
try:
    Image.open(LAB / "no-such-file.png")
except FileNotFoundError as error:
    print("1.", type(error).__name__)

try:
    Image.open(io.BytesIO(b"this is not a picture"))
except OSError as error:                                  # UnidentifiedImageError is an OSError
    print("2.", type(error).__name__, "| is OSError:", isinstance(error, OSError))

# a PNG cut in half, as after an interrupted download
whole = io.BytesIO()
grain((64, 64), 2, 128, 50).convert("RGB").save(whole, "PNG")
half = whole.getvalue()[: len(whole.getvalue()) // 2]

cut = Image.open(io.BytesIO(half))
print("3. open works, size =", cut.size)                  # only the header was read
try:
    cut.load()
except OSError as error:
    print("   load fails:", type(error).__name__ + ":", error)

try:
    Image.open(io.BytesIO(half)).verify()                 # checks the file without decoding all pixels
except OSError as error:
    print("4. verify fails:", error)

try:
    Image.open(io.BytesIO(whole.getvalue()), formats=["JPEG"])    # the data is a PNG
except OSError as error:
    print("5. only JPEG allowed:", type(error).__name__)
```

```text
1. FileNotFoundError
2. UnidentifiedImageError | is OSError: True
3. open works, size = (64, 64)
   load fails: OSError: image file is truncated
4. verify fails: Truncated File Read
5. only JPEG allowed: UnidentifiedImageError
```

Lessons from the five cases:

1. A missing file is a plain `FileNotFoundError`.
2. A file that is **not an image** raises `UnidentifiedImageError`, a subclass of `OSError`, so `except OSError` catches both this and truncation.
3. A **damaged** file may **open fine** and fail only when the pixels are read. So a program that must survive bad files has to call `load()` (or `verify()`) **inside** its `try`, not only `open`.
4. `verify()` checks a file without keeping the pixels; after `verify()` you must **open the file again** to use it.
5. `formats=[...]` limits what `open` accepts: a cheap guard for uploads ("only JPEG and PNG").

### 3.6 Metadata and the sideways phone photo

Photos carry **EXIF** metadata: camera model, date, GPS position, and the **orientation**. A phone does not rotate the pixels when you hold it upright; it stores the pixels as the sensor saw them and writes a note "rotate by 90 degrees when showing". Viewers obey the note. **Your program, unless you tell it to, does not.**

```python run
exif = Image.Exif()
exif[0x0112] = 6                                       # tag 0x0112 = Orientation; 6 = "turn 90 degrees clockwise to display"

sensor = Image.new("RGB", (40, 20), "blue")            # as stored: 40 wide, 20 high
ImageDraw.Draw(sensor).rectangle((0, 0, 9, 9), fill="red")      # a red mark at the top-left of the stored pixels
jpeg = io.BytesIO()
sensor.save(jpeg, "JPEG", exif=exif)
jpeg.seek(0)

photo = Image.open(jpeg)
print("stored size :", photo.size, "| orientation note:", photo.getexif().get(0x0112))

upright = ImageOps.exif_transpose(photo)               # apply the note to the pixels, and remove the note
print("upright size:", upright.size, "| orientation note:", upright.getexif().get(0x0112))
print("red mark moved to the top-right corner:", upright.getpixel((upright.width - 1, 0))[0] > 200)
```

```text
stored size : (40, 20) | orientation note: 6
upright size: (20, 40) | orientation note: None
red mark moved to the top-right corner: True
```

| EXIF orientation | Meaning |
|---|---|
| 1 | normal |
| 3 | upside down (rotate 180) |
| 6 | rotate 90 clockwise to display |
| 8 | rotate 90 counter-clockwise to display |
| 2, 4, 5, 7 | the mirrored versions of the above |

`ImageOps.exif_transpose(img)` does all of them. **Call it right after opening any photo you did not make yourself**, before resizing or saving; otherwise the output of your tool shows the picture lying on its side (trap 9.6).

Two more facts about metadata:

- Pillow **does not copy EXIF into the files it saves**, unless you pass `exif=...`. Re-saving a photo through Pillow therefore **removes the GPS position and camera data**: a feature if you publish pictures, a loss if you are building an archive.
- `img.info` is a dictionary of format-specific extras (for a PNG: for example text chunks; for a GIF: the frame delay). Look at it when something seems to be missing.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw four panels in a row, each showing the same small photo of an arrow pointing up. Panel 1 'pixels as stored by the sensor': the photo lies on its side (arrow pointing right), with a sticky note 'EXIF orientation = 6'. Panel 2 'viewer that obeys the note': the arrow points up. Panel 3 'your program that ignores the note': the arrow points right, red warning 'sideways!'. Panel 4 'after ImageOps.exif_transpose': arrow points up, sticky note removed, a green tick. Between panels add arrows labelled with the operation."

## 4. Changing the mode

`img.convert(mode)` returns a **new image** in another mode. It is the most used call after `open`, because most operations need a certain mode (JPEG wants `RGB` or `L`, a mask wants `L`, a watermark wants `RGBA`).

### 4.1 Between colour and grey

```python run
swatch = Image.new("RGB", (2, 2), (10, 20, 30))
for mode in ("L", "1", "P", "RGBA", "CMYK"):
    print(f"RGB -> {mode:<5}", swatch.convert(mode).getpixel((0, 0)))
print("grey by hand:", round(0.299 * 10 + 0.587 * 20 + 0.114 * 30, 2))
```

```text
RGB -> L     18
RGB -> 1     0
RGB -> P     46
RGB -> RGBA  (10, 20, 30, 255)
RGB -> CMYK  (245, 235, 225, 0)
grey by hand: 18.15
```

Grey is not the average of the three numbers. The standard formula is `L = 0.299 R + 0.587 G + 0.114 B`, because the eye is most sensitive to green and least to blue. Pure patches show it:

```python run
for name in ("red", "lime", "blue", "white", "yellow"):
    print(f"{name:<7}", ImageColor.getrgb(name), "-> L =", Image.new("RGB", (1, 1), name).convert("L").getpixel((0, 0)))
```

```text
red     (255, 0, 0) -> L = 76
lime    (0, 255, 0) -> L = 150
blue    (0, 0, 255) -> L = 29
white   (255, 255, 255) -> L = 255
yellow  (255, 255, 0) -> L = 226
```

Pure green (`lime`, `(0, 255, 0)`) is five times brighter in grey than pure blue, although both are "one full channel"; a plain average would have called them equal.

Converting to **`1`** (pure black and white) can use **dithering**: a pattern of black and white dots that, from a distance, looks like grey. It is the default; `dither=Image.Dither.NONE` is a plain threshold at 128.

```python run
ramp = Image.linear_gradient("L").resize((64, 64))                 # black to white
def white_share(img):
    values = img.convert("L").tobytes()
    return round(sum(1 for v in values if v == 255) / len(values), 2)

print("share of white pixels, dithered      :", white_share(ramp.convert("1")))
print("share of white pixels, plain threshold:", white_share(ramp.convert("1", dither=Image.Dither.NONE)))


def ramp_column(img):
    """The brightness down the middle of the text art: one character per text row."""
    return "".join(line[16] for line in ascii_art(img, 32).splitlines())


print("dithered :", repr(ramp_column(ramp.convert("1"))))
print("threshold:", repr(ramp_column(ramp.convert("1", dither=Image.Dither.NONE))))
```

```text
share of white pixels, dithered      : 0.5
share of white pixels, plain threshold: 0.5
dithered : '  .::-==+**##%@@'
threshold: '        @@@@@@@@'
```

Both images contain only black and white pixels, and about half of them are white. The dithered one spreads the white dots thinner at the top and denser at the bottom, so that **seen from a distance** (our text art averages neighbouring pixels) it still shows a smooth ramp of greys. The threshold version shows only a sharp step in the middle. Dithering is how a printer or a very old screen shows greys with only two inks.

### 4.2 The alpha channel: add, read, split, merge

```python run
red = Image.new("RGB", (4, 1), (255, 0, 0))
with_alpha = red.convert("RGBA")                       # alpha = 255 everywhere: fully solid
print("converted :", with_alpha.getpixel((0, 0)))

with_alpha.putalpha(100)                               # one number for every pixel
print("putalpha  :", with_alpha.getpixel((0, 0)))

ramp_alpha = hramp(4)
with_alpha.putalpha(ramp_alpha)                        # or a whole L image as the alpha channel
print("alpha ramp:", list(with_alpha.getchannel("A").tobytes()))

bands = with_alpha.split()                             # a tuple of four L images
print("bands     :", [band.mode for band in bands], "->", len(bands))
swapped = Image.merge("RGB", bands[:3][::-1])          # put the bands back in reverse order: R<->B
print("red as BGR:", swapped.getpixel((0, 0)))
```

```text
converted : (255, 0, 0, 255)
putalpha  : (255, 0, 0, 100)
alpha ramp: [32, 96, 160, 224]
bands     : ['L', 'L', 'L', 'L'] -> 4
red as BGR: (0, 0, 255)
```

`getchannel("A")` gives the alpha as an `L` image (the **mask** used by `paste`); `putalpha` writes it; `split` and `merge` take images apart into one `L` image per band and put them back together in any order.

### 4.3 Colours through a palette: mode `P`

A `P` image stores, for each pixel, a **number** that points into a list of up to 256 colours (the **palette**). It makes files small (GIF uses it) and it makes **`getpixel` return the number, not a colour**.

```python run
patch = Image.new("RGB", (4, 2), (255, 0, 0))
patch.paste((0, 0, 255), (3, 0, 4, 2))                 # make the last column blue
print("colours and how often:", patch.getcolors())

reduced = patch.quantize(2)                            # choose the 2 best colours, make a palette image
print("mode:", reduced.mode, "| getpixel gives an index:", reduced.getpixel((0, 0)), reduced.getpixel((3, 0)))
palette = reduced.getpalette()                         # a flat list: r, g, b, r, g, b, ...
for index in (reduced.getpixel((0, 0)), reduced.getpixel((3, 0))):
    print(f"  index {index} -> colour", tuple(palette[index * 3: index * 3 + 3]))
print("back to real colours:", reduced.convert("RGB").getcolors())

gif = io.BytesIO()
Image.new("RGB", (10, 10), "red").save(gif, "GIF")
print("a GIF reopens as mode:", Image.open(io.BytesIO(gif.getvalue())).mode)
```

```text
colours and how often: [(6, (255, 0, 0)), (2, (0, 0, 255))]
mode: P | getpixel gives an index: 0 1
  index 0 -> colour (255, 0, 0)
  index 1 -> colour (0, 0, 255)
back to real colours: [(6, (255, 0, 0)), (2, (0, 0, 255))]
a GIF reopens as mode: P
```

`quantize(n)` is how you reduce a picture to `n` colours, for smaller files or a poster look; it is also how project 11.3 finds a picture's **dominant colours**. Whenever you want to compute with the colours of a `P` image (compare, brighten, resize with smoothing), **convert to `RGB` first**.

| From | To | What `convert` does |
|---|---|---|
| `RGB` | `L` | weighted grey |
| `RGB` | `1` | dither or threshold |
| `RGB` | `RGBA` | adds alpha 255 |
| `RGBA` | `RGB` | **drops** alpha (use `flatten`, 3.3) |
| `P` | `RGB` | looks up each index in the palette |
| `L` | `RGB` | three equal bands |
| any | `P` | builds a palette (or use `quantize` to control the number of colours) |

## 5. Geometry: resize, crop, rotate, fit, paste

Most of what people do to pictures is geometry. The calls are easy; the **coordinate conventions** are where mistakes happen, so each call below states exactly what its numbers mean, and 5.7 puts them side by side.

A small helper first. It turns a small `L` image into rows of numbers so that we can read results exactly:

```python run
def rows(img):
    """A small L image as a list of rows of numbers."""
    data = list(img.tobytes())
    return [data[y * img.width:(y + 1) * img.width] for y in range(img.height)]


def numbered(width, height):
    """An L image whose pixel at (x, y) has the value 10*y + x: easy to follow through any operation."""
    img = Image.new("L", (width, height))
    for y in range(height):
        for x in range(width):
            img.putpixel((x, y), 10 * y + x)
    return img


for row in rows(numbered(6, 4)):
    print(row)
```

```text
[0, 1, 2, 3, 4, 5]
[10, 11, 12, 13, 14, 15]
[20, 21, 22, 23, 24, 25]
[30, 31, 32, 33, 34, 35]
```

### 5.1 `resize`: any size, any ratio

`img.resize((width, height))` returns a **new image** of exactly that size. If the ratio differs from the original, the picture is stretched. Making a smaller image means **inventing fewer pixels out of many**, and the **resampling filter** decides how:

| Filter (`Image.Resampling.`) | Idea | Use for |
|---|---|---|
| `NEAREST` | copy the closest pixel | masks, pixel art, palette images; **fast but blocky and can alias** |
| `BILINEAR` | mix the 4 nearest | quick, fair quality |
| `BICUBIC` | mix 16 nearest | enlarging; the default of `resize` |
| `LANCZOS` | mix with a sharp-preserving curve | **shrinking photos**: the best quality, a little slower |
| `BOX`, `HAMMING` | averages | very fast shrinking by whole factors |

A checkerboard is the cruel test for shrinking: every second pixel is white, so a good reduction should give **grey** (the average). Look at one row of the result:

```python run
board = Image.new("L", (8, 8), 0)
for y in range(8):
    for x in range(8):
        if (x + y) % 2 == 0:
            board.putpixel((x, y), 255)

print("original row 0:", rows(board)[0])
for name in ("NEAREST", "BOX", "BILINEAR", "BICUBIC", "LANCZOS"):
    small = board.resize((4, 4), getattr(Image.Resampling, name))
    print(f"{name:<9} 4x4 row 0:", rows(small)[0])

default = board.resize((4, 4))
print("default resize equals BICUBIC:", ImageChops.difference(default, board.resize((4, 4), Image.Resampling.BICUBIC)).getbbox() is None)
```

```text
original row 0: [255, 0, 255, 0, 255, 0, 255, 0]
NEAREST   4x4 row 0: [255, 255, 255, 255]
BOX       4x4 row 0: [128, 128, 128, 128]
BILINEAR  4x4 row 0: [130, 128, 128, 125]
BICUBIC   4x4 row 0: [130, 127, 128, 125]
LANCZOS   4x4 row 0: [131, 126, 129, 124]
default resize equals BICUBIC: True
```

`NEAREST` throws most pixels away and keeps whichever it lands on, so the checkerboard becomes **pure white or pure black**: an error called *aliasing*. The averaging filters give a **grey**, which is the truth. Lesson: for photos always pass `Image.Resampling.LANCZOS` when shrinking (many tools do this for you; `thumbnail` below).

Going the other way, enlarging with `NEAREST` gives visible blocks, and `BICUBIC` smooth blends:

```python run
corner = Image.new("L", (2, 2))
corner.putdata([0, 100, 200, 255])
for name in ("NEAREST", "BICUBIC"):
    print(name)
    for row in rows(corner.resize((4, 4), getattr(Image.Resampling, name))):
        print("  ", row)
```

```text
NEAREST
   [0, 0, 100, 100]
   [0, 0, 100, 100]
   [200, 200, 255, 255]
   [200, 200, 255, 255]
BICUBIC
   [0, 4, 64, 96]
   [40, 60, 113, 139]
   [155, 172, 210, 225]
   [212, 228, 255, 255]
```

Enlarging cannot add detail that was never there; it only chooses how to fill the gaps.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw an 8x8 black-and-white checkerboard on the left. On the right draw three 4x4 results of shrinking it: 'NEAREST' (all white squares in the top row, with a red note 'aliasing: the pattern vanished'), 'BOX' (all mid-grey, note 'average'), 'LANCZOS' (all grey, note 'average, edges kept sharp'). Show on the checkerboard which 2x2 groups of pixels become one output pixel, outlined in blue, and highlight the single pixel NEAREST picks in each group."

### 5.2 `thumbnail`: shrink to fit, keep the shape

`img.thumbnail((max_width, max_height))` changes the image **in place** so that it **fits inside** the box, **keeping the aspect ratio**, and **never enlarges**. It returns `None`. It uses a good filter by default.

```python run
big = Image.new("RGB", (400, 300), "white")
copy = big.copy()
print("returns:", copy.thumbnail((100, 100)), "| the copy is now", copy.size)    # 400x300 -> 100x75

tiny = Image.new("RGB", (40, 30))
tiny.thumbnail((100, 100))
print("a small image stays:", tiny.size)

print("resize ignores the ratio:", big.resize((100, 100)).size)
print("ImageOps.contain, same idea, returns a new image:", ImageOps.contain(big, (100, 100)).size)
print("ImageOps.contain CAN enlarge:", ImageOps.contain(Image.new("RGB", (40, 30)), (100, 100)).size)
```

```text
returns: None | the copy is now (100, 75)
a small image stays: (40, 30)
resize ignores the ratio: (100, 100)
ImageOps.contain, same idea, returns a new image: (100, 75)
ImageOps.contain CAN enlarge: (100, 75)
```

| Call | Changes `img`? | Returns | Keeps ratio? | Enlarges? |
|---|---|---|---|---|
| `img.resize((w, h))` | no | new image | **no** | yes |
| `img.thumbnail((w, h))` | **yes** | `None` | yes | **no** |
| `ImageOps.contain(img, (w, h))` | no | new image | yes | yes |

Trap 9.1 is what happens when you write `img = img.thumbnail(...)`.

### 5.3 `crop`: the box is `(left, upper, right, lower)`

```python run
grid_img = numbered(6, 4)                       # value = 10*y + x
inner = grid_img.crop((1, 1, 4, 3))             # left=1, upper=1, right=4, lower=3
print("box (1, 1, 4, 3) gives size", inner.size, "(width = right - left, height = lower - upper)")
for row in rows(inner):
    print(row)

outside = grid_img.crop((4, 2, 8, 6))           # reaches past the right and bottom edges
print("beyond the edges:", outside.size, rows(outside))
print("a crop is a NEW image:", inner is not grid_img)
```

```text
box (1, 1, 4, 3) gives size (3, 2) (width = right - left, height = lower - upper)
[11, 12, 13]
[21, 22, 23]
beyond the edges: (4, 4) [[24, 25, 0, 0], [34, 35, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
a crop is a NEW image: True
```

- The box is **`(left, upper, right, lower)`**: two corners, **not** `(x, y, width, height)`.
- **Right and lower are excluded** (like `range` and slices): `crop((1, 1, 4, 3))` keeps the columns 1, 2, 3 and the rows 1, 2.
- A box that reaches past the picture is **not an error**: the missing area is filled with black (0), and the size is what you asked for.

### 5.4 Rotating and flipping

```python run
tiny_rows = Image.new("L", (3, 2))
tiny_rows.putdata([1, 2, 3, 4, 5, 6])           # rows: [1, 2, 3] and [4, 5, 6]
print("original          ", rows(tiny_rows))
for name in ("ROTATE_90", "ROTATE_180", "ROTATE_270", "FLIP_LEFT_RIGHT", "FLIP_TOP_BOTTOM", "TRANSPOSE"):
    result = tiny_rows.transpose(getattr(Image.Transpose, name))
    print(f"{name:<18}", result.size, rows(result))
print("rotate(90) equals ROTATE_90:", rows(tiny_rows.rotate(90, expand=True)) == rows(tiny_rows.transpose(Image.Transpose.ROTATE_90)))
```

```text
original           [[1, 2, 3], [4, 5, 6]]
ROTATE_90          (2, 3) [[3, 6], [2, 5], [1, 4]]
ROTATE_180         (3, 2) [[6, 5, 4], [3, 2, 1]]
ROTATE_270         (2, 3) [[4, 1], [5, 2], [6, 3]]
FLIP_LEFT_RIGHT    (3, 2) [[3, 2, 1], [6, 5, 4]]
FLIP_TOP_BOTTOM    (3, 2) [[4, 5, 6], [1, 2, 3]]
TRANSPOSE          (2, 3) [[1, 4], [2, 5], [3, 6]]
rotate(90) equals ROTATE_90: True
```

`ROTATE_90` is **counter-clockwise**: look at the last column `3, 6` becoming the **top row**. (Clockwise is `ROTATE_270`.) The width and the height swap. `transpose` works on the pixels **exactly**, with no new pixels invented, so for multiples of 90 degrees and for flips it is the right tool.

For any other angle use `rotate(angle)`, which turns **counter-clockwise** by `angle` degrees and must invent pixels:

```python run
landscape = Image.new("RGB", (400, 300), "white")
print("rotate(30)               ->", landscape.rotate(30).size, "(same canvas: the corners are cut off)")
print("rotate(30, expand=True)  ->", landscape.rotate(30, expand=True).size, "(a bigger canvas holds everything)")
print("rotate(90, expand=True)  ->", landscape.rotate(90, expand=True).size)

corner = landscape.rotate(30, expand=True, fillcolor="gray").getpixel((0, 0))
print("new corners are filled with:", corner, "(default black; fillcolor= chooses)")
```

```text
rotate(30)               -> (400, 300) (same canvas: the corners are cut off)
rotate(30, expand=True)  -> (498, 460) (a bigger canvas holds everything)
rotate(90, expand=True)  -> (300, 400)
new corners are filled with: (128, 128, 128) (default black; fillcolor= chooses)
```

### 5.5 Fitting a picture into a box of a fixed size

A common job: "make every picture exactly 100 x 100 for the grid". There are **three honest ways**, and they differ in what they sacrifice:

```python run
wide = Image.new("RGB", (400, 200), "green")
print("fit     (crop the extra) :", ImageOps.fit(wide, (100, 100)).size)
print("contain (shrink inside)  :", ImageOps.contain(wide, (100, 100)).size, "<- not 100 x 100: there are empty bands")
padded = ImageOps.pad(wide, (100, 100), color="white")
print("pad     (fill the bands) :", padded.size, "| top-left corner:", padded.getpixel((0, 0)), "| middle:", padded.getpixel((50, 50)))
print("scale   (by a factor)    :", ImageOps.scale(wide, 0.5).size)
```

```text
fit     (crop the extra) : (100, 100)
contain (shrink inside)  : (100, 50) <- not 100 x 100: there are empty bands
pad     (fill the bands) : (100, 100) | top-left corner: (255, 255, 255) | middle: (0, 128, 0)
scale   (by a factor)    : (200, 100)
```

| Call | Keeps all of the picture? | Result size | Use when |
|---|---|---|---|
| `ImageOps.fit(img, size)` | **no**, cuts the sides | exactly `size` | square thumbnails where the centre matters |
| `ImageOps.contain(img, size)` | yes | **at most** `size` | previews |
| `ImageOps.pad(img, size, color=...)` | yes | exactly `size`, with bands | uniform tiles, no cropping |
| `ImageOps.scale(img, factor)` | yes | proportional | "half size" |

### 5.6 `paste`: put one image on another

`canvas.paste(image, (x, y))` copies `image` onto `canvas` with its **top-left corner at `(x, y)`**. It changes `canvas` in place. A third argument, a **mask**, says how much of the pasted image to use at each pixel: 255 = all of it, 0 = none, in between = a blend.

```python run
canvas = Image.new("L", (8, 4), 0)
stamp = Image.new("L", (3, 2), 200)

canvas.paste(stamp, (1, 1))                       # position of the stamp's top-left corner
print("paste at (1, 1):")
for row in rows(canvas):
    print("  ", row)

canvas.paste(90, (5, 0, 8, 2))                    # a single colour into a box: (left, upper, right, lower)
mask = Image.new("L", (3, 2))
mask.putdata([255, 128, 0, 255, 128, 0])
canvas.paste(Image.new("L", (3, 2), 255), (5, 2), mask)    # white through the mask, bottom-right
print("a colour in a box, and a masked paste:")
for row in rows(canvas):
    print("  ", row)
```

```text
paste at (1, 1):
   [0, 0, 0, 0, 0, 0, 0, 0]
   [0, 200, 200, 200, 0, 0, 0, 0]
   [0, 200, 200, 200, 0, 0, 0, 0]
   [0, 0, 0, 0, 0, 0, 0, 0]
a colour in a box, and a masked paste:
   [0, 0, 0, 0, 0, 90, 90, 90]
   [0, 200, 200, 200, 0, 90, 90, 90]
   [0, 200, 200, 200, 0, 255, 128, 0]
   [0, 0, 0, 0, 0, 255, 128, 0]
```

In the masked paste, the pixels with mask 255 became white, with mask 128 about half way (`0 + (255 - 0) * 128 / 255`, so 128), and with mask 0 stayed as they were. This is exactly how `flatten` (3.3) put the logo on a background, with the **alpha channel as the mask**.

To find where the content of an image is, `getbbox()` returns the box around everything that is **not zero** (not black, not fully transparent) and `None` for an empty image:

```python run
sprite = Image.new("L", (12, 8), 0)
ImageDraw.Draw(sprite).rectangle((5, 3, 8, 6), fill=255)
box = sprite.getbbox()
print("bounding box of the content:", box)
print("trimmed size:", sprite.crop(box).size)
print("an empty image:", Image.new("L", (5, 5)).getbbox())
```

```text
bounding box of the content: (5, 3, 9, 7)
trimmed size: (4, 4)
an empty image: None
```

Cutting away the empty margin of a scan or a sprite is `img.crop(img.getbbox())`.

### 5.7 The coordinate rules side by side

| Thing | Order | Ends included? |
|---|---|---|
| `img.size`, `Image.new(mode, size)`, `resize(size)`, `thumbnail(size)` | `(width, height)` | n/a |
| `getpixel`, `putpixel`, `paste(..., position)` | `(x, y)`, origin top-left, y grows downwards | n/a |
| `crop(box)`, `paste(colour, box)` | `(left, upper, right, lower)` | **right and lower excluded** |
| `ImageDraw` shapes (`rectangle`, `ellipse`, `line`, section 6) | corners `(x0, y0, x1, y1)` | **both corners included** |
| numpy `np.asarray(img).shape` | `(height, width, channels)` | n/a |

> **Predict the output.** `img.size` is `(400, 300)`. What are the size of `img.crop((100, 50, 300, 250))`, and the shape of `np.asarray(img)`? And what is wrong with `img.crop((100, 50, 200, 200))` if you meant "start at x=100, y=50, take 200 wide and 200 high"?

<details><summary>Answer</summary>

`img.crop((100, 50, 300, 250))` has size `(200, 200)` (`300 - 100` wide, `250 - 50` high). The numpy shape is `(300, 400, 3)`: height first. The second crop is wrong because the box means `(left, upper, right, lower)`, so `(100, 50, 200, 200)` is only 100 wide and 150 high. For "x, y, width, height" compute the box yourself: `(x, y, x + width, y + height)`.

</details>

## 6. Drawing: shapes and text

`ImageDraw.Draw(img)` gives you a **pen** that draws **directly on `img`** (in place). All drawing methods take coordinates, `fill` (the inside colour) and often `outline` and `width`.

### 6.1 Shapes

```python run
canvas = Image.new("L", (20, 10), 0)
pen = ImageDraw.Draw(canvas)
pen.line((0, 0, 19, 0), fill=255)                          # from (0, 0) to (19, 0)
pen.rectangle((2, 2, 5, 5), outline=255)                   # corners (2, 2) and (5, 5), BOTH included
pen.polygon([(10, 2), (17, 2), (13, 7)], fill=128)         # a triangle
pen.rounded_rectangle((14, 5, 19, 9), radius=1, fill=77)
pen.point((10, 9), fill=255)

for y in range(canvas.height):
    print("".join(" .#"[0 if v == 0 else (1 if v < 255 else 2)] for v in rows(canvas)[y]))
print("rectangle (2, 2, 5, 5) is", 5 - 2 + 1, "pixels wide: the last corner is included")
```

```text
####################
                    
  ####    ........  
  #  #     ......   
  #  #     .....    
  ####      ....... 
            ........
             .......
              ......
          #    .... 
rectangle (2, 2, 5, 5) is 4 pixels wide: the last corner is included
```

(`.` marks the grey fills, `#` the full white lines, and space an untouched pixel.) The rectangle spans columns **2 to 5**, four pixels: unlike `crop`, **drawing includes the second corner**.

| Method | Draws | Main parameters |
|---|---|---|
| `line(xy, fill, width)` | a line through two or more points | `xy` is `(x0, y0, x1, y1)` or a list of points |
| `rectangle(xy, fill, outline, width)` | a box | corners |
| `rounded_rectangle(xy, radius, ...)` | a box with round corners | `radius` |
| `ellipse(xy, fill, outline, width)` | an ellipse in the box `xy` | a square box gives a circle |
| `polygon(points, fill, outline)` | a closed shape | list of `(x, y)` |
| `arc`, `chord`, `pieslice` | parts of an ellipse | start and end angle |
| `point(xy, fill)` | single pixels | |
| `text(xy, text, fill, font, anchor, ...)` | text | next section |

### 6.2 Text and fonts

Text needs a **font**. `ImageFont.load_default(size=...)` always works (a font is bundled with Pillow). A real font file (`.ttf`) is loaded with `ImageFont.truetype(path_or_name, size)`; which fonts exist depends on the computer. **Measure** text before you place it:

```python run
font = ImageFont.load_default(size=16)
meter = ImageDraw.Draw(Image.new("RGB", (10, 10)))        # a pen used only for measuring
print("font class:", type(font).__name__)

left, top, right, bottom = meter.textbbox((0, 0), "Hi there", font=font)
print("textbbox at (0, 0):", (left, top, right, bottom), "-> width", right - left, "| height", bottom - top)
print("textlength:", meter.textlength("Hi there", font=font))
print("anchor 'ls' (left, baseline):", meter.textbbox((0, 0), "Hi there", font=font, anchor="ls"))
```

```text
font class: FreeTypeFont
textbbox at (0, 0): (0, 4, 57, 16) -> width 57 | height 12
textlength: 57.0
anchor 'ls' (left, baseline): (0, -12, 57, 0)
```

(The numbers belong to the bundled font and to this Pillow version; with another font they change, but the **ideas** hold.) Notice that the box does **not** start at `top = 0`: the position you give is the **anchor**, by default the top-left of the **line** (including space above tall letters), not of the visible ink. That is why you should not compute positions by guessing: use `textbbox` or, better, an **anchor**.

An anchor is two letters: horizontal `l` (left), `m` (middle), `r` (right) and vertical `t` (top), `m` (middle), `b` (bottom), `s` (baseline). `"mm"` centres, `"rb"` is the bottom-right corner:

```python run
card = Image.new("L", (80, 26), 30)
pen = ImageDraw.Draw(card)
pen.text((40, 13), "Hello", fill=255, font=ImageFont.load_default(size=18), anchor="mm")       # centred in the card
pen.text((78, 25), "v1", fill=180, font=ImageFont.load_default(size=8), anchor="rb")           # bottom-right corner
print(ascii_art(card, 80))
```

```text
................................................................................
................................................................................
.....................  ......  ............  ..  ...............................
.....................+=......=+............+=..+=...............................
.....................@#......#@... ..:.. ..@#..@#... ..::.. ....................
.....................@#      #@...=**+*#=..@#..@#...=#*++**-....................
.....................@%++++++%@..*@-:::+@-.@#..@#..*@-....+@-...................
.....................@#::::::#@..@%+++++*-.@#..@#..@# .....@#...................
.....................@#......#@..#@:...=#..@#..@#..*@-....+@-...................
.....................@*......*@...+#*+**-..#%=.#%=..=#*++**-....................
.................................. ..:.. ........... ..::.. .........-..-.:+....
.....................................................................:--:..+....
......................................................................--...-....
```

For several lines use `multiline_text(xy, "one\ntwo", align="center")`, and `stroke_width` with `stroke_fill` draws an **outline around the letters**, which makes text readable on any background (6.4).

If you want a specific typeface, look for it and fall back to the bundled one:

```python run
def load_font(size, names=("DejaVuSans.ttf", "Arial.ttf", "arial.ttf", "Helvetica.ttc")):
    """The first TrueType font that this computer has, or Pillow's bundled one."""
    for name in names:
        try:
            return ImageFont.truetype(name, size), name
        except OSError:
            continue
    return ImageFont.load_default(size=size), "bundled default"


chosen_font, chosen_name = load_font(20)
print("font used on this computer (machine-specific):", chosen_name)
```

```text
font used on this computer (machine-specific): DejaVuSans.ttf
```

### 6.3 Drawing changes the image: work on a copy

```python run
original = Image.new("L", (6, 3), 0)
alias = original                                          # NOT a copy: a second name for the same image
safe = original.copy()                                    # a real, independent copy

ImageDraw.Draw(alias).point((0, 0), fill=255)
print("original changed through the alias:", original.getpixel((0, 0)))
print("the copy is unaffected            :", safe.getpixel((0, 0)))
```

```text
original changed through the alias: 255
the copy is unaffected            : 0
```

`ImageDraw`, `paste`, `putpixel` and `thumbnail` all change the object they are called on. When the original must survive, `img.copy()` first (trap 9.4).

### 6.4 A watermark that can be read on any picture

A **watermark** is semi-transparent text on a picture. The reliable recipe: draw the text on a **separate transparent layer**, then **composite** the layer over the picture. First a naive version, white text only:

```python run
def watermark(img, text, opacity=140, margin=8, size=14, outline=False):
    """Return an RGB copy of `img` with `text` in its bottom-right corner."""
    base = img.convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))                # fully transparent
    pen = ImageDraw.Draw(layer)
    position = (base.width - margin, base.height - margin)
    options = dict(font=ImageFont.load_default(size=size), anchor="rb")
    if outline:
        pen.text(position, text, fill=(255, 255, 255, opacity), stroke_width=1, stroke_fill=(0, 0, 0, opacity), **options)
    else:
        pen.text(position, text, fill=(255, 255, 255, opacity), **options)
    return Image.alpha_composite(base, layer).convert("RGB")


def corner_contrast(img, size=14):
    """Spread (max - min brightness) in the bottom-right 80 x 24 corner: 0 means the text is invisible."""
    corner = img.convert("L").crop((img.width - 80, img.height - 24, img.width, img.height))
    low, high = ImageStat.Stat(corner).extrema[0]
    return high - low


dark = Image.new("RGB", (160, 60), (20, 20, 20))
bright = Image.new("RGB", (160, 60), (245, 245, 245))
print(f"{'':>24}{'dark picture':>14}{'bright picture':>16}")
print(f"{'no watermark':>24}{corner_contrast(dark):>14}{corner_contrast(bright):>16}")
print(f"{'white text':>24}{corner_contrast(watermark(dark, 'demo')):>14}{corner_contrast(watermark(bright, 'demo')):>16}")
print(f"{'white text + outline':>24}{corner_contrast(watermark(dark, 'demo', outline=True)):>14}{corner_contrast(watermark(bright, 'demo', outline=True)):>16}")
```

```text
                          dark picture  bright picture
            no watermark             0               0
              white text           129               5
    white text + outline           140             140
```

White text has a large **contrast** on the dark picture and a small one on the bright picture, where it nearly vanishes. The thin dark **outline** (`stroke_width=1`, `stroke_fill=...`) keeps the text visible on both. That is the one-line reason professional watermarks have a shadow or an outline.

Why `alpha_composite`? It blends two `RGBA` images the way real transparent sheets would: `Image.alpha_composite(background, foreground)`. A shortcut exists, which blends straight on an RGB image:

```python run
white = Image.new("RGB", (4, 1), "white")
ImageDraw.Draw(white, "RGBA").rectangle((0, 0, 1, 0), fill=(255, 0, 0, 128))     # the "RGBA" asks for blending
plain = Image.new("RGB", (4, 1), "white")
ImageDraw.Draw(plain).rectangle((0, 0, 1, 0), fill=(255, 0, 0, 128))              # no blending: alpha ignored
print("blending pen :", white.getpixel((0, 0)))
print("ordinary pen :", plain.getpixel((0, 0)))
```

```text
blending pen : (255, 127, 127)
ordinary pen : (255, 0, 0)
```

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a four-step recipe from left to right, each step a small picture. Step 1: a landscape photo ('base, RGBA'). Step 2: a fully transparent rectangle of the same size with only the white text 'demo' at the bottom-right ('layer, RGBA, drawn with ImageDraw'). Step 3: an arrow labelled 'Image.alpha_composite(base, layer)'. Step 4: the photo with the text on it. Underneath, two mini-versions of step 4 on a dark and on a bright photo: white text only (almost invisible on bright), and white text with a thin dark outline (readable on both)."

## 7. Filters, enhancement and pixel arithmetic

### 7.1 `ImageFilter`: neighbourhood filters

A filter replaces each pixel by a **function of the pixel and its neighbours**. Apply one with `img.filter(...)`. To see exactly what they do, use an image with a **sharp vertical edge** (left half black, right half white) and print its middle row:

```python run
edge = Image.new("L", (8, 8), 80)                  # dark grey on the left ...
edge.paste(180, (4, 0, 8, 8))                      # ... light grey on the right


def middle(img):
    return rows(img)[4]


print(f"{'original':<22}", middle(edge))
for label, flt in (("BoxBlur(1)", ImageFilter.BoxBlur(1)), ("GaussianBlur(1)", ImageFilter.GaussianBlur(1)),
                   ("SHARPEN", ImageFilter.SHARPEN), ("EDGE_ENHANCE", ImageFilter.EDGE_ENHANCE),
                   ("FIND_EDGES", ImageFilter.FIND_EDGES), ("MedianFilter(3)", ImageFilter.MedianFilter(3))):
    print(f"{label:<22}", middle(edge.filter(flt)))
```

```text
original               [80, 80, 80, 80, 180, 180, 180, 180]
BoxBlur(1)             [80, 80, 80, 113, 147, 180, 180, 180]
GaussianBlur(1)        [80, 80, 86, 110, 150, 174, 179, 180]
SHARPEN                [80, 80, 80, 43, 218, 180, 180, 180]
EDGE_ENHANCE           [80, 80, 80, 0, 255, 180, 180, 180]
FIND_EDGES             [80, 0, 0, 0, 255, 0, 0, 180]
MedianFilter(3)        [80, 80, 80, 80, 180, 180, 180, 180]
```

Read the rows:

- The two **blurs** spread the step over several pixels (the Gaussian blur gives a smooth S-curve; the box blur a straight ramp).
- `SHARPEN` and `EDGE_ENHANCE` **overshoot** next to the edge: the dark side gets darker than 80 and the bright side brighter than 180 (clipped at 0 and 255), which the eye reads as a sharper edge.
- `FIND_EDGES` is **zero in flat areas and large only at the edge**: it detects change. (The first and last numbers of the row keep their original values: a 3 x 3 filter cannot be computed on the outer ring of the picture, so Pillow leaves it as it is.)
- `MedianFilter` takes the **middle value** of the neighbourhood, so a clean edge stays clean. Its strength shows on noise:

```python run
speckled = Image.new("L", (5, 5), 100)
speckled.putpixel((2, 2), 255)                      # one "hot" pixel
for label, flt in (("original", None), ("BoxBlur(1)", ImageFilter.BoxBlur(1)), ("MedianFilter(3)", ImageFilter.MedianFilter(3))):
    result = speckled if flt is None else speckled.filter(flt)
    print(f"{label:<16} centre row:", rows(result)[2])
```

```text
original         centre row: [100, 100, 255, 100, 100]
BoxBlur(1)       centre row: [100, 117, 117, 117, 100]
MedianFilter(3)  centre row: [100, 100, 100, 100, 100]
```

The blur **smears** the hot pixel over its neighbours; the median **removes** it completely. Use median filters for "salt and pepper" noise from scans.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw an 8x8 grid of grey squares whose left half is dark grey (80) and right half light grey (180). Highlight a 3x3 window sliding across the middle row. Under the grid, show the same row of numbers four times: 'original', 'BoxBlur: a straight ramp 80, 113, 147, 180', 'SHARPEN: overshoot 43 and 218 beside the edge', 'FIND_EDGES: 0 everywhere except 255 next to the edge'. Draw each as a small line graph below its row of numbers."

| Filter | Use |
|---|---|
| `ImageFilter.BLUR`, `SMOOTH` | quick light blur |
| `BoxBlur(r)`, `GaussianBlur(r)` | blur by radius `r` (Gaussian is smoother) |
| `SHARPEN`, `UnsharpMask(radius, percent, threshold)` | sharpen (unsharp mask is the photographer's choice) |
| `EDGE_ENHANCE`, `FIND_EDGES`, `CONTOUR`, `EMBOSS`, `DETAIL` | edges and effects |
| `MedianFilter(size)`, `MinFilter`, `MaxFilter`, `ModeFilter` | rank filters: noise removal, thin or thicken shapes |
| `Kernel(size, weights, scale, offset)` | **your own** 3x3 or 5x5 recipe |

### 7.2 `ImageEnhance`: four dials

Each enhancer is `Enhancer(img).enhance(factor)`: **`1.0` leaves the image unchanged**, below 1 reduces the quality, above 1 increases it.

| Enhancer | `0.0` gives | `1.0` | above 1 |
|---|---|---|---|
| `Brightness` | black | original | brighter |
| `Contrast` | flat grey | original | more contrast |
| `Color` | grayscale | original | more saturated |
| `Sharpness` | blurred | original | sharper |

```python run
ramp = hramp(5)                                                # dark to bright over 5 pixels
print("ramp          :", rows(ramp)[0])
for factor in (0.5, 1.0, 1.5):
    print(f"Brightness {factor}:", rows(ImageEnhance.Brightness(ramp).enhance(factor))[0])
for factor in (0.5, 1.0, 1.5):
    print(f"Contrast   {factor}:", rows(ImageEnhance.Contrast(ramp).enhance(factor))[0])

orange = Image.new("RGB", (1, 1), (200, 120, 40))
print("Color 0.0 (no colour):", ImageEnhance.Color(orange).enhance(0.0).getpixel((0, 0)))
print("Color 1.0 (original) :", ImageEnhance.Color(orange).enhance(1.0).getpixel((0, 0)))
print("Color 2.0 (vivid)    :", ImageEnhance.Color(orange).enhance(2.0).getpixel((0, 0)))
```

```text
ramp          : [25, 76, 128, 179, 230]
Brightness 0.5: [12, 38, 64, 89, 115]
Brightness 1.0: [25, 76, 128, 179, 230]
Brightness 1.5: [37, 114, 192, 255, 255]
Contrast   0.5: [76, 102, 128, 153, 179]
Contrast   1.0: [25, 76, 128, 179, 230]
Contrast   1.5: [0, 50, 128, 204, 255]
Color 0.0 (no colour): (135, 135, 135)
Color 1.0 (original) : (200, 120, 40)
Color 2.0 (vivid)    : (255, 105, 0)
```

Brightness scales every value (and clips at 255); contrast moves the values **away from or toward the mean grey** of the picture; colour 0 makes all three channels equal, which is the grey image.

### 7.3 `ImageOps`: ready-made operations

`ImageOps` holds many small, useful operations. You already met `exif_transpose`, `fit`, `contain`, `pad` and `scale`. The tone and colour ones:

```python run
dull = Image.linear_gradient("L").point(lambda v: 100 + v // 4)     # only uses the range 100..163
print("dull picture range      :", dull.getextrema())
print("autocontrast stretches  :", ImageOps.autocontrast(dull).getextrema())
print("equalize spreads        :", ImageOps.equalize(dull).getextrema())

pixel = Image.new("RGB", (1, 1), (200, 100, 50))
print("invert    (255 - value) :", ImageOps.invert(pixel).getpixel((0, 0)))
print("grayscale               :", ImageOps.grayscale(pixel).getpixel((0, 0)))
print("posterize to 1 bit/band :", ImageOps.posterize(pixel, 1).getpixel((0, 0)))
print("solarize above 128      :", ImageOps.solarize(pixel, 128).getpixel((0, 0)))
print("expand adds a border    :", ImageOps.expand(pixel, border=3, fill="black").size)
```

```text
dull picture range      : (100, 163)
autocontrast stretches  : (0, 254)
equalize spreads        : (0, 255)
invert    (255 - value) : (55, 155, 205)
grayscale               : 124
posterize to 1 bit/band : (128, 0, 0)
solarize above 128      : (55, 100, 50)
expand adds a border    : (7, 7)
```

| Call | Does |
|---|---|
| `autocontrast(img, cutoff=0)` | stretch the used range to 0..255 (fixes flat, foggy photos) |
| `equalize(img)` | spread the values evenly (stronger, can look harsh) |
| `invert(img)` | negative (`255 - value`); not for `RGBA` |
| `grayscale(img)` | `L` version |
| `posterize(img, bits)` | keep only `bits` bits per band: poster look |
| `solarize(img, threshold)` | invert values above the threshold |
| `mirror(img)`, `flip(img)` | left-right, top-bottom |
| `expand(img, border, fill)` | add a border |
| `colorize(gray, black, white)` | colour a grey image between two colours |

### 7.4 `point`: change every value through a rule

`img.point(function_or_table)` applies a rule **to each value 0..255** of each band. Because there are only 256 possible values, Pillow computes the rule 256 times and then maps the whole image through a table, which is **very fast**. Use it for thresholds, gamma correction and masks.

```python run
ramp = hramp(6)
print("values            :", rows(ramp)[0])
print("threshold at 128  :", rows(ramp.point(lambda v: 255 if v >= 128 else 0))[0])
print("gamma 0.5 (lighter):", rows(ramp.point(lambda v: round(255 * (v / 255) ** 0.5)))[0])
table = [255 - v for v in range(256)]                                   # a table works too: 256 numbers
print("as a table (invert):", rows(ramp.point(table))[0])
```

```text
values            : [21, 64, 106, 149, 191, 234]
threshold at 128  : [0, 0, 0, 255, 255, 255]
gamma 0.5 (lighter): [73, 128, 164, 195, 221, 244]
as a table (invert): [234, 191, 149, 106, 64, 21]
```

A threshold turns a grey picture into a **mask** (white where the condition holds): the first step of "select all the bright parts".

### 7.5 Combining two images: `ImageChops`, `blend`, `composite`

`ImageChops` does arithmetic **between two images of the same size**, **pixel by pixel, clipping to 0..255**:

```python run
a = Image.new("RGB", (1, 1), (200, 100, 50))
b = Image.new("RGB", (1, 1), (100, 150, 250))
print("a =", a.getpixel((0, 0)), " b =", b.getpixel((0, 0)))
print("add         :", ImageChops.add(a, b).getpixel((0, 0)), "  (sum, capped at 255)")
print("subtract    :", ImageChops.subtract(a, b).getpixel((0, 0)), "  (a - b, floored at 0)")
print("difference  :", ImageChops.difference(a, b).getpixel((0, 0)), "  (|a - b|)")
print("multiply    :", ImageChops.multiply(a, b).getpixel((0, 0)), "  (a * b / 255: darker)")
print("blend 0.25  :", Image.blend(a, b, 0.25).getpixel((0, 0)), "  (75% a + 25% b)")

mask = Image.new("L", (1, 1), 128)
print("composite   :", Image.composite(a, b, mask).getpixel((0, 0)), "  (a where the mask is white, b where black)")
```

```text
a = (200, 100, 50)  b = (100, 150, 250)
add         : (255, 250, 255)   (sum, capped at 255)
subtract    : (100, 0, 0)   (a - b, floored at 0)
difference  : (100, 50, 200)   (|a - b|)
multiply    : (78, 58, 49)   (a * b / 255: darker)
blend 0.25  : (175, 112, 100)   (75% a + 25% b)
composite   : (150, 125, 150)   (a where the mask is white, b where black)
```

`ImageChops.difference` has a very practical use: **finding what changed between two pictures** (two screenshots, a before and after, a test of a drawing function). A zero difference is black everywhere, so `getbbox()` returns `None`; otherwise it returns the box around the changes.

```python run
before = Image.new("RGB", (100, 60), "white")
after = before.copy()
ImageDraw.Draw(after).rectangle((30, 20, 45, 30), fill=(255, 0, 0))      # someone added a red box

print("identical images:", ImageChops.difference(before, before.copy()).getbbox())
print("region that changed:", ImageChops.difference(before, after).getbbox())
```

```text
identical images: None
region that changed: (30, 20, 46, 31)
```

### 7.6 Measuring: `ImageStat`, `histogram`, `getcolors`

```python run
night = grain((60, 40), 3, 128, 10).point(lambda v: v // 4)            # dark grain
day = grain((60, 40), 4, 128, 10).point(lambda v: 128 + v // 2)        # bright grain


def describe_brightness(img):
    mean = ImageStat.Stat(img.convert("L")).mean[0]
    label = "dark" if mean < 85 else "bright" if mean > 170 else "normal"
    return round(mean), label


print("night:", describe_brightness(night))
print("day  :", describe_brightness(day))

stat = ImageStat.Stat(Image.new("RGB", (4, 4), (10, 20, 30)))
print("per band mean:", stat.mean, "| extrema:", stat.extrema)
print("histogram of an RGB image has", len(Image.new("RGB", (4, 4)).histogram()), "numbers: 256 per band")
print("getcolors of a one-colour image:", Image.new("RGB", (4, 4), "red").getcolors())
```

```text
night: (32, 'dark')
day  : (192, 'bright')
per band mean: [10.0, 20.0, 30.0] | extrema: [(10, 10), (20, 20), (30, 30)]
histogram of an RGB image has 768 numbers: 256 per band
getcolors of a one-colour image: [(16, (255, 0, 0))]
```

`ImageStat.Stat(img)` gives `mean`, `median`, `stddev`, `extrema`, `sum` per band. `histogram()` is a list of how many pixels have each value (256 numbers per band): the data behind a "levels" graph. `getcolors(maxcolors=256)` lists `(count, colour)` and returns `None` when there are **more** colours than `maxcolors`, so it is meant for images with few colours.

### 7.7 Numpy for custom maths, and the wrap-around trap

When no ready-made call does what you need, convert to numpy (2.4), calculate **in a wider type**, **clip**, and convert back:

```python run
left = np.full((1, 3), 200, dtype=np.uint8)
right = np.full((1, 3), 100, dtype=np.uint8)

print("uint8 addition wraps  :", (left + right).tolist(), "  (200 + 100 = 300, minus 256 = 44)")
safe = np.clip(left.astype(np.int32) + right, 0, 255).astype(np.uint8)
print("wide type, then clip  :", safe.tolist())
print("ImageChops.add clips  :", list(ImageChops.add(Image.fromarray(left), Image.fromarray(right)).tobytes()))

ramp = hramp(5)
brighter = np.clip(np.asarray(ramp).astype(np.float32) * 1.2 + 10, 0, 255).astype(np.uint8)
print("custom: 1.2 * v + 10  :", brighter.tolist()[0], "<- from", rows(ramp)[0])
print("back to an image      :", Image.fromarray(brighter).mode)
```

```text
uint8 addition wraps  : [[44, 44, 44]]   (200 + 100 = 300, minus 256 = 44)
wide type, then clip  : [[255, 255, 255]]
ImageChops.add clips  : [255, 255, 255]
custom: 1.2 * v + 10  : [40, 101, 163, 224, 255] <- from [25, 76, 128, 179, 230]
back to an image      : L
```

A bright pixel plus a bright pixel **wrapping around to a dark one** is the classic way to get "snow" in a picture that should only get brighter. Pillow's own operations (`ImageChops`, `ImageEnhance`) clip for you; in numpy you must.

## 8. Processing a folder safely

One picture is a toy. The real job is "do this to every picture in a folder". The loop is easy; doing it **safely** is the skill. A batch tool must follow these rules, and each one is a lesson somebody learnt by losing files:

1. **Never change the originals.** Write results to a **different folder**. Refuse to run if the output folder is the input folder.
2. **Never trust the file name.** A `.jpg` can be text, a `.txt` can be a picture. Decide by **opening**, inside `try`.
3. **One bad file must not stop the batch.** Catch the errors per file, record them, go on.
4. **Open, work, close, one image at a time** (`with`): memory use stays small (1.3).
5. **Do not overwrite results by accident**: skip files that exist unless the user says `overwrite`.
6. **Report what happened**: how many made, skipped, failed, and why.
7. **Test with a sample folder** that contains the bad cases on purpose.

### 8.1 A sample folder with the bad cases built in

```python run
def make_samples(folder):
    """Create a small folder of test images, including the awkward cases."""
    folder = Path(folder)
    (folder / "old").mkdir(parents=True, exist_ok=True)

    beach = grain((640, 480), 11, 140, 35).convert("RGB")                  # a "photo": big, grainy, landscape
    ImageDraw.Draw(beach).ellipse((220, 120, 420, 360), fill=(210, 70, 60))
    beach.save(folder / "beach.jpg", quality=90)

    logo = Image.new("RGBA", (300, 300), (0, 0, 0, 0))                     # transparent logo
    ImageDraw.Draw(logo).ellipse((20, 20, 280, 280), fill=(30, 120, 220, 200))
    logo.save(folder / "logo.png")

    sensor = grain((320, 180), 12, 120, 30).convert("RGB")                 # a phone photo, stored sideways
    ImageDraw.Draw(sensor).rectangle((0, 0, 59, 59), fill=(250, 200, 0))
    note = Image.Exif()
    note[0x0112] = 6
    sensor.save(folder / "phone.jpg", exif=note, quality=90)

    portrait = grain((300, 500), 13, 100, 30).convert("RGB")               # a tall portrait
    ImageDraw.Draw(portrait).rectangle((100, 150, 200, 350), fill=(40, 160, 90))
    portrait.save(folder / "portrait.jpg", quality=90)

    Image.new("RGB", (40, 30), (120, 0, 160)).save(folder / "icon.png")    # smaller than any thumbnail box

    whole = io.BytesIO()
    grain((200, 200), 14, 128, 50).convert("RGB").save(whole, "PNG")
    (folder / "broken.png").write_bytes(whole.getvalue()[:len(whole.getvalue()) // 2])   # an interrupted download

    (folder / "notes.txt").write_text("not a picture\n", encoding="utf-8")
    (folder / "fake.jpg").write_text("a text file with a picture name\n", encoding="utf-8")
    Image.new("RGB", (50, 50), "orange").save(folder / "old" / "ancient.png")             # inside a subfolder
    return folder


SAMPLES = make_samples(LAB / "photos")
for entry in sorted(SAMPLES.iterdir()):
    print(f"{entry.name:<12}", "folder" if entry.is_dir() else f"{entry.stat().st_size:>7,} bytes")
```

```text
beach.jpg    165,250 bytes
broken.png    50,736 bytes
fake.jpg          32 bytes
icon.png         100 bytes
logo.png       2,021 bytes
notes.txt         14 bytes
old          folder
phone.jpg     32,485 bytes
portrait.jpg  77,609 bytes
```

(The byte counts belong to this machine's JPEG and PNG libraries.) This is a small zoo of the cases a real folder has: a landscape photo, a transparent logo, a sideways phone photo, a portrait, an icon smaller than the thumbnail box, a **truncated** download, a text file, a text file **pretending** to be a JPEG, and a subfolder.

### 8.2 One file, then the whole folder

```python run
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}


def process_one(src, out_dir, box=(120, 120), quality=85, overwrite=False):
    """Make a JPEG thumbnail of one file. Returns (status, detail); it never raises for a bad image."""
    src = Path(src)
    target = Path(out_dir) / (src.stem + "_thumb.jpg")
    if target.exists() and not overwrite:
        return "skipped", "output exists"
    try:
        with Image.open(src) as opened:
            upright = ImageOps.exif_transpose(opened)          # a loaded COPY with the rotation applied
        upright.thumbnail(box, Image.Resampling.LANCZOS)
        flatten(upright, "white").save(target, "JPEG", quality=quality)
    except (OSError, ValueError) as error:                      # not an image, damaged, or unwritable
        return "failed", f"{type(error).__name__}: {str(error).replace(str(src), src.name)}"
    return "made", f"{upright.width} x {upright.height}"


def process_folder(src_dir, out_dir, **options):
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    if out_dir.resolve() == src_dir.resolve():
        raise ValueError("the output folder must be a different folder from the input folder")
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for path in sorted(src_dir.iterdir()):
        if path.is_dir():
            continue                                            # subfolders are not entered
        if path.suffix.lower() not in IMAGE_SUFFIXES:
            results.append((path.name, "ignored", "not an image file name"))
            continue
        results.append((path.name, *process_one(path, out_dir, **options)))
    return results


def print_report(results):
    for name, status, detail in results:
        print(f"{name:<12} {status:<8} {detail}")
    counts = {}
    for _, status, _ in results:
        counts[status] = counts.get(status, 0) + 1
    print("summary:", ", ".join(f"{count} {status}" for status, count in sorted(counts.items())))


THUMBS = LAB / "thumbs"
print_report(process_folder(SAMPLES, THUMBS))
```

```text
beach.jpg    made     120 x 90
broken.png   failed   OSError: image file is truncated
fake.jpg     failed   UnidentifiedImageError: cannot identify image file 'fake.jpg'
icon.png     made     40 x 30
logo.png     made     120 x 120
notes.txt    ignored  not an image file name
phone.jpg    made     67 x 120
portrait.jpg made     72 x 120
summary: 2 failed, 1 ignored, 5 made
```

Each rule at work:

- `notes.txt` is **ignored** by name, while `fake.jpg` passes the name check and is then caught by **opening** it: `failed`, with the reason.
- `broken.png` opens but fails when the pixels are read (`thumbnail` loads them), and **the batch continued**.
- `phone.jpg` was stored as 320 x 180; the thumbnail is `67 x 120`, a **portrait**: the sideways photo was turned upright **before** shrinking.
- `icon.png` was 40 x 30 and **stays 40 x 30**: `thumbnail` never enlarges.
- `logo.png` (transparent) became a JPEG without an error, because `flatten` put it on white first.
- The subfolder `old/` was not entered.

Run it again, then once more with `overwrite=True`:

```python run
print("second run:")
print_report(process_folder(SAMPLES, THUMBS))
print("\nwith overwrite=True:")
print_report(process_folder(SAMPLES, THUMBS, overwrite=True))

try:
    process_folder(SAMPLES, SAMPLES)
except ValueError as error:
    print("\nsame folder:", error)
```

```text
second run:
beach.jpg    skipped  output exists
broken.png   failed   OSError: image file is truncated
fake.jpg     failed   UnidentifiedImageError: cannot identify image file 'fake.jpg'
icon.png     skipped  output exists
logo.png     skipped  output exists
notes.txt    ignored  not an image file name
phone.jpg    skipped  output exists
portrait.jpg skipped  output exists
summary: 2 failed, 1 ignored, 5 skipped

with overwrite=True:
beach.jpg    made     120 x 90
broken.png   failed   OSError: image file is truncated
fake.jpg     failed   UnidentifiedImageError: cannot identify image file 'fake.jpg'
icon.png     made     40 x 30
logo.png     made     120 x 120
notes.txt    ignored  not an image file name
phone.jpg    made     67 x 120
portrait.jpg made     72 x 120
summary: 2 failed, 1 ignored, 5 made

same folder: the output folder must be a different folder from the input folder
```

The second run **skips** what exists (so an interrupted batch can simply be started again), `overwrite=True` redoes it, and the dangerous call, input equals output, is refused before it touches a file.

### 8.3 Proof that the originals were not touched

Do not hope; **check**. A fingerprint (`sha256`) of every input file before and after:

```python run
def fingerprints(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in sorted(Path(folder).iterdir()) if p.is_file()}


before = fingerprints(SAMPLES)
process_folder(SAMPLES, LAB / "thumbs2")
after = fingerprints(SAMPLES)
print("originals identical after the batch:", before == after, f"({len(before)} files compared)")
print("made in the output folder:", sorted(p.name for p in (LAB / "thumbs2").iterdir()))
```

```text
originals identical after the batch: True (8 files compared)
made in the output folder: ['beach_thumb.jpg', 'icon_thumb.jpg', 'logo_thumb.jpg', 'phone_thumb.jpg', 'portrait_thumb.jpg']
```

For very large folders you can process files **in parallel** with `concurrent.futures.ProcessPoolExecutor` (core.21), since each image is independent. Keep one image per task and return only the small result tuple; do not send images between processes.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a flow chart of a batch tool. Left: a folder 'photos/' (read-only, with a padlock) containing ten file icons, three of them marked red: 'notes.txt', 'fake.jpg', 'broken.png'. Centre: a loop box 'for each file' with a decision diamond 'open and load succeeds?'; the 'no' branch goes to a red box 'failed: reason' and BACK to the loop, the 'yes' branch goes through 'exif_transpose', 'thumbnail', 'flatten', 'save'. Right: a separate folder 'thumbs/' receiving the results. Bottom: a report card listing '6 made, 1 skipped, 2 failed, 1 ignored'."

## 9. Common traps

Nine surprises, each with a short demonstration. Most come from the same root: Pillow is fast and flexible, and several of its calls **change objects in place**, **return `None`**, or **use a different convention** from the one next to it.

### 9.1 `img = img.thumbnail(...)`

```python run
img = Image.new("RGB", (400, 300), "white")
img = img.thumbnail((100, 100))               # the mistake: thumbnail changes the image and returns None
print("img is now:", img)
try:
    img.save(LAB / "never.jpg")
except AttributeError as error:
    print("AttributeError:", error)
```

```text
img is now: None
AttributeError: 'NoneType' object has no attribute 'save'
```

`thumbnail` (like `paste`, `putpixel`, `putalpha` and `ImageDraw` drawing) works **in place** and returns `None`. Methods that return a **new** image are `resize`, `crop`, `rotate`, `transpose`, `convert`, `filter`, `copy`. Rule: **if the call is named like a result (`resize`, `crop`) assign it; if it is named like an action (`paste`, `put...`, `thumbnail`) do not.**

### 9.2 Two orders: `(w, h)` and a box that is not `(x, y, w, h)`

```python run
img = Image.new("RGB", (400, 300))
print("size              :", img.size, " numpy shape:", np.asarray(img).shape)
print("crop((100, 50, 200, 200)) is", img.crop((100, 50, 200, 200)).size, "<- NOT 200 x 200")
x, y, w, h = 100, 50, 200, 200
print("crop((x, y, x+w, y+h)) is ", img.crop((x, y, x + w, y + h)).size)
```

```text
size              : (400, 300)  numpy shape: (300, 400, 3)
crop((100, 50, 200, 200)) is (100, 150) <- NOT 200 x 200
crop((x, y, x+w, y+h)) is  (200, 200)
```

See 5.7: size is `(width, height)`, numpy is `(height, width, ...)`, and the crop box is two **corners**.

### 9.3 `convert("RGB")` does not mean "put on white"

```python run
logo_rgba = Image.new("RGBA", (4, 4), (0, 0, 0, 0))                    # transparent everywhere
ImageDraw.Draw(logo_rgba).ellipse((1, 1, 2, 2), fill=(255, 0, 0, 255))
print("convert drops the alpha  :", logo_rgba.convert("RGB").getpixel((0, 0)), "<- a black corner on a white page")
print("flatten onto white       :", flatten(logo_rgba, "white").getpixel((0, 0)))
```

```text
convert drops the alpha  : (0, 0, 0) <- a black corner on a white page
flatten onto white       : (255, 255, 255)
```

Every transparent logo that came out with a black box around it was this trap. Use `flatten` (3.3) whenever transparent images go to JPEG, to a screen that is not white, or to `convert("RGB")`.

### 9.4 Two names, one image

```python run
def add_corner_mark(picture):
    ImageDraw.Draw(picture).point((0, 0), fill=255)             # draws on the object it was given
    return picture


mine = Image.new("L", (3, 3), 0)
marked = add_corner_mark(mine)
print("my original was changed too:", mine.getpixel((0, 0)))

mine2 = Image.new("L", (3, 3), 0)
marked2 = add_corner_mark(mine2.copy())                          # work on a copy
print("with .copy() the original is safe:", mine2.getpixel((0, 0)))
```

```text
my original was changed too: 255
with .copy() the original is safe: 0
```

A function that draws, pastes or thumbnails an argument **changes the caller's image**. Either document it, or make the first line `picture = picture.copy()`.

### 9.5 Using an image after its file was closed

```python run
with Image.open(SAMPLES / "beach.jpg") as picture:
    pass                                                         # the block ended: the file is closed

print("size still known:", picture.size)
try:
    picture.getpixel((0, 0))
except Exception as error:
    print("pixels:", type(error).__name__, f"({error!r})  <- Pillow {version('pillow')}; the error type differs between versions")
```

```text
size still known: (640, 480)
pixels: AssertionError (AssertionError())  <- Pillow 13.0.0; the error type differs between versions
```

The header (size, mode, format) is remembered; the **pixels** were never read, and now the file is gone, so the failure comes with a poor message. The fix is in 3.4: **make a result inside the `with`** (`picture.convert(...)`, `picture.copy()` or `picture.load()`) and use only that outside.

### 9.6 The sideways photo

```python run
with Image.open(SAMPLES / "phone.jpg") as phone:
    raw_size = phone.size
    upright_size = ImageOps.exif_transpose(phone).size

naive = Image.open(SAMPLES / "phone.jpg")
naive.thumbnail((120, 120))
print("stored size:", raw_size, "| upright size:", upright_size)
print("a tool that forgets exif_transpose makes a thumbnail of size:", naive.size, "(landscape: the photo lies on its side)")
```

```text
stored size: (320, 180) | upright size: (180, 320)
a tool that forgets exif_transpose makes a thumbnail of size: (120, 68) (landscape: the photo lies on its side)
```

`exif_transpose` first, **then** everything else (3.6). The bug is invisible on your own test pictures (taken with the camera flat) and appears with the first real phone photo.

### 9.7 JPEG forgets a little more every time you edit and save

```python run
original = Image.open(SAMPLES / "beach.jpg").convert("RGB")          # itself a JPEG, saved once at quality 90


def jpeg_round_trip(img, quality):
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def average_error(first, second):
    return sum(ImageStat.Stat(ImageChops.difference(first, second)).mean) / 3


print("A. open and save again with no edit in between (quality 75):")
current = original
for generation in range(1, 11):
    current = jpeg_round_trip(current, 75)
    if generation in (1, 2, 5, 10):
        print(f"   after {generation:>2} save(s): average error per band = {average_error(original, current):.2f}")

print("B. shift the picture by one pixel before every save (a stand-in for any edit):")
ideal = current = original
for generation in range(1, 11):
    ideal = ImageChops.offset(ideal, 1, 1)                           # the same edits, done without any JPEG
    current = jpeg_round_trip(ImageChops.offset(current, 1, 1), 75)
    if generation in (1, 2, 5, 10):
        print(f"   after {generation:>2} save(s): average error per band = {average_error(ideal, current):.2f}")

png_copy = io.BytesIO()
original.save(png_copy, "PNG")
png_copy.seek(0)
print("PNG round trip identical:", ImageChops.difference(original, Image.open(png_copy).convert("RGB")).getbbox() is None)
```

```text
A. open and save again with no edit in between (quality 75):
   after  1 save(s): average error per band = 6.80
   after  2 save(s): average error per band = 6.81
   after  5 save(s): average error per band = 6.81
   after 10 save(s): average error per band = 6.81
B. shift the picture by one pixel before every save (a stand-in for any edit):
   after  1 save(s): average error per band = 6.89
   after  2 save(s): average error per band = 9.77
   after  5 save(s): average error per band = 15.49
   after 10 save(s): average error per band = 21.93
PNG round trip identical: True
```

(Values measured here; yours will differ in detail.) The first save at a lower quality costs a fixed amount. Saving again **without any change** costs almost nothing more, because the second save finds the same blocks as the first. But JPEG works in small **8 x 8 blocks**, and every real edit (a crop, a resize, a rotation by an odd angle, a brightness change) moves or changes the blocks, so the old compression damage is compressed **again** on top: the error in B keeps growing. Rule: for **editing**, keep the original (or a PNG) and make the JPEG once, at the very end. A PNG round trip is always exact.

### 9.8 Calculations on a palette image are calculations on indexes

```python run
palette_img = Image.new("RGB", (2, 1))
palette_img.putpixel((0, 0), (200, 0, 0))
palette_img.putpixel((1, 0), (0, 0, 200))
indexed = palette_img.quantize(2)

print("index values :", list(indexed.tobytes()))
doubled = indexed.point(lambda v: v * 2)                         # "make it brighter"?
print("doubled index:", list(doubled.tobytes()), "-> colours:", [doubled.convert("RGB").getpixel((x, 0)) for x in range(2)])
```

```text
index values : [0, 1]
doubled index: [0, 2] -> colours: [(200, 0, 0), (0, 0, 0)]
```

`point` doubled the **index numbers**, so each pixel now points to a different (here: missing, so black) palette entry; the colours were not brightened. Convert to `RGB` (or `L`) **before** doing any arithmetic, and quantize at the very end if you want a palette (4.3).

### 9.9 The decompression-bomb guard

A tiny file can claim to be a picture of billions of pixels and exhaust memory when opened. Pillow protects you: above `Image.MAX_IMAGE_PIXELS` pixels it **warns**, and above **twice** that limit it **refuses**. We lower the limit for a moment to watch it work:

```python run
print("default limit:", f"{Image.MAX_IMAGE_PIXELS:,}", "pixels")
data = io.BytesIO()
Image.new("RGB", (100, 100)).save(data, "PNG")                   # 10,000 pixels

original_limit = Image.MAX_IMAGE_PIXELS
try:
    for limit in (20000, 6000, 4000):
        Image.MAX_IMAGE_PIXELS = limit
        data.seek(0)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                Image.open(data)
                outcome = "opened" + (f" with a {caught[0].category.__name__}" if caught else " quietly")
            except Image.DecompressionBombError:
                outcome = "REFUSED: DecompressionBombError"
        print(f"limit {limit:>6}: {outcome}")
finally:
    Image.MAX_IMAGE_PIXELS = original_limit                       # always restore
```

```text
default limit: 89,478,485 pixels
limit  20000: opened quietly
limit   6000: opened with a DecompressionBombWarning
limit   4000: REFUSED: DecompressionBombError
```

A program that opens files **from users or the internet** must keep this guard and catch `Image.DecompressionBombError` (it is not an `OSError`, so add it to your `except`). Setting `Image.MAX_IMAGE_PIXELS = None` removes the protection: do it only for files you trust, such as your own scans.

## 10. The controls on one page

Every call of this chapter, grouped by the question you are asking. `img` is an `Image`.

### 10.1 Make, open, save

| Call | Returns | Notes |
|---|---|---|
| `Image.new(mode, (w, h), color)` | new image | colour: name, `#hex`, tuple, or a number for `L` |
| `Image.open(path_or_file, formats=None)` | image (lazy) | `UnidentifiedImageError` (an `OSError`) if not an image; use `with` |
| `img.load()`, `img.verify()` | pixels read / file checked | truncated files fail here, not in `open`; reopen after `verify` |
| `img.save(path_or_file, format=None, **options)` | `None` | format from the extension; `quality=`, `optimize=`, `exif=`, `dpi=` |
| `img.copy()` | independent copy | |
| `Image.frombytes(mode, size, data)`, `img.tobytes()` | image / `bytes` | rows from the top-left |
| `Image.fromarray(array)`, `np.asarray(img)` | image / array | array shape is `(h, w)` or `(h, w, c)`, dtype `uint8` |
| `Image.linear_gradient("L")`, `Image.effect_noise(size, sigma)` | test images | |
| `img.size`, `.width`, `.height`, `.mode`, `.format`, `.info`, `.getbands()` | attributes | `size` is `(w, h)` |
| `img.getpixel((x, y))`, `putpixel((x, y), value)`, `putdata(seq)` | value / `None` | for a few pixels only |

### 10.2 Modes and channels

| Call | Notes |
|---|---|
| `img.convert(mode, dither=...)` | new image; `RGBA`->`RGB` drops alpha: use `flatten` |
| `img.quantize(colors)` | palette image with that many colours |
| `img.getpalette()` | flat `[r, g, b, ...]` list of a `P` image |
| `img.split()`, `Image.merge(mode, bands)` | into `L` images and back |
| `img.getchannel("A")`, `img.putalpha(value_or_L)` | read / write transparency |
| `ImageColor.getrgb(text)` | colour text to a tuple |

### 10.3 Geometry

| Call | Returns | Coordinates |
|---|---|---|
| `img.resize((w, h), resample)` | new | `(width, height)` |
| `img.thumbnail((w, h), resample)` | **`None`**, in place | fits inside, keeps ratio, never enlarges |
| `img.crop((l, u, r, d))` | new | right and lower **excluded** |
| `img.rotate(angle, expand=, fillcolor=)` | new | counter-clockwise degrees |
| `img.transpose(Image.Transpose.ROTATE_90 ...)` | new | exact: `ROTATE_90/180/270`, `FLIP_LEFT_RIGHT`, `FLIP_TOP_BOTTOM`, `TRANSPOSE` |
| `img.paste(other_or_colour, position_or_box, mask)` | **`None`**, in place | `(x, y)` or `(l, u, r, d)` |
| `img.getbbox()` | box or `None` | box of the non-zero content |
| `ImageOps.fit / contain / pad / scale` | new | cut to size / fit inside / fit with bands / by factor |
| `ImageOps.exif_transpose(img)` | new | applies the EXIF rotation; call first |
| `Image.Resampling.NEAREST / BOX / BILINEAR / HAMMING / BICUBIC / LANCZOS` | | `LANCZOS` for shrinking photos |

### 10.4 Drawing

| Call | Notes |
|---|---|
| `pen = ImageDraw.Draw(img)` or `Draw(img, "RGBA")` | draws **in place**; the `"RGBA"` form blends |
| `pen.line / rectangle / rounded_rectangle / ellipse / polygon / arc / chord / pieslice / point` | `fill`, `outline`, `width`; **both corners included** |
| `pen.text(xy, text, fill, font, anchor, stroke_width, stroke_fill)` | anchor such as `"mm"`, `"rb"`, `"ls"` |
| `pen.multiline_text(...)`, `pen.textbbox(xy, text, font=)`, `pen.textlength(text, font=)` | measuring |
| `ImageFont.load_default(size=)`, `ImageFont.truetype(name, size)` | `OSError` if the font file is missing |
| `Image.alpha_composite(background_rgba, foreground_rgba)` | blend two `RGBA` images |

### 10.5 Filters, tone and arithmetic

| Call | Notes |
|---|---|
| `img.filter(ImageFilter.X)` | `BLUR`, `SHARPEN`, `FIND_EDGES`, `BoxBlur(r)`, `GaussianBlur(r)`, `UnsharpMask(...)`, `MedianFilter(n)`, `Kernel(...)` |
| `ImageEnhance.Brightness / Contrast / Color / Sharpness (img).enhance(f)` | `1.0` = unchanged |
| `ImageOps.autocontrast / equalize / invert / grayscale / posterize / solarize / mirror / flip / expand / colorize` | tone and colour |
| `img.point(function_or_table)` | a rule for each value 0..255, per band |
| `ImageChops.add / subtract / difference / multiply / screen / lighter / darker` | pixel arithmetic, clipped |
| `Image.blend(a, b, alpha)`, `Image.composite(a, b, mask)` | weighted mix / mix through a mask |
| `ImageStat.Stat(img)` | `.mean`, `.median`, `.stddev`, `.extrema`, `.sum` |
| `img.histogram()`, `img.getextrema()`, `img.getcolors(maxcolors)` | counts per value / min and max / colour counts |

### 10.6 What you can catch

| What happens | You see |
|---|---|
| file does not exist | `FileNotFoundError` |
| file is not an image | `PIL.UnidentifiedImageError` (an `OSError`) |
| image damaged or cut off | `OSError` from `load()`, `verify()` or `save()` |
| JPEG asked to store alpha | `OSError: cannot write mode RGBA as JPEG` |
| unknown extension in `save` | `ValueError: unknown file extension` |
| pixel outside the image | `IndexError` |
| an enormous image | `Image.DecompressionBombWarning`, then `Image.DecompressionBombError` |

## 11. Three projects

Each project is built from the controls above. They are written as functions that **return data**, with one place that prints, so you can reuse and test them (core.19).

### 11.1 Project: a batch tool that makes thumbnails and adds a watermark

**The goal.** A command-line tool `thumbmaker` that takes a folder of pictures and writes watermarked thumbnails to another folder: safe (originals untouched), tolerant (bad files reported, not fatal), repeatable (skips what exists), and with a `--dry-run` that shows what it would do. Exit code `0` when everything worked, `1` when some file failed.

**The plan.**

1. `make_thumbnail`: open, `exif_transpose`, shrink with `LANCZOS`, flatten, watermark, save as JPEG.
2. `run`: the loop of section 8, with the same rules.
3. `main`: `argparse` for `src`, `--out`, `--size`, `--text`, `--quality`, `--overwrite`, `--dry-run`.

The tool is a **separate script**, written into the scratch folder and run as a user would run it:

```python run
TOOL = LAB / "tool"
write("thumbmaker.py", r'''
    """thumbmaker: make watermarked JPEG thumbnails of every picture in a folder."""
    import argparse
    import sys
    from pathlib import Path

    from PIL import Image, ImageDraw, ImageFont, ImageOps

    SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}


    def flatten(img, background="white"):
        rgba = img.convert("RGBA")
        base = Image.new("RGB", rgba.size, background)
        base.paste(rgba, mask=rgba.getchannel("A"))
        return base


    def add_watermark(img, text, opacity=170):
        """White text with a dark outline in the bottom-right corner, sized to the picture."""
        base = img.convert("RGBA")
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        size = max(8, base.width // 12)
        margin = max(3, size // 3)
        ImageDraw.Draw(layer).text(
            (base.width - margin, base.height - margin), text, anchor="rb",
            font=ImageFont.load_default(size=size), fill=(255, 255, 255, opacity),
            stroke_width=1, stroke_fill=(0, 0, 0, opacity))
        return Image.alpha_composite(base, layer).convert("RGB")


    def make_thumbnail(src, target, box, text, quality):
        with Image.open(src) as opened:
            img = ImageOps.exif_transpose(opened)                # a loaded copy
        img.thumbnail(box, Image.Resampling.LANCZOS)
        img = flatten(img)
        if text:
            img = add_watermark(img, text)
        img.save(target, "JPEG", quality=quality)
        return img.size


    def run(src_dir, out_dir, size, text, quality, overwrite, dry_run):
        src_dir, out_dir = Path(src_dir), Path(out_dir)
        if out_dir.resolve() == src_dir.resolve():
            raise SystemExit("error: the output folder must differ from the input folder")
        if not dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for path in sorted(src_dir.iterdir()):
            if path.is_dir():
                continue
            if path.suffix.lower() not in SUFFIXES:
                results.append((path.name, "ignored", "not an image file name"))
                continue
            target = out_dir / (path.stem + "_thumb.jpg")
            if target.exists() and not overwrite:
                results.append((path.name, "skipped", "output exists"))
            elif dry_run:
                results.append((path.name, "would-make", target.name))
            else:
                try:
                    w, h = make_thumbnail(path, target, (size, size), text, quality)
                    results.append((path.name, "made", f"{w} x {h}"))
                except (OSError, ValueError) as error:
                    results.append((path.name, "failed", f"{type(error).__name__}: {str(error).replace(str(path), path.name)}"))
        return results


    def main(argv=None):
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("src", help="folder with the original pictures (never changed)")
        parser.add_argument("--out", required=True, help="folder for the thumbnails")
        parser.add_argument("--size", type=int, default=160, help="longest side in pixels (default 160)")
        parser.add_argument("--text", default="", help="watermark text (default: none)")
        parser.add_argument("--quality", type=int, default=85, help="JPEG quality 1-95 (default 85)")
        parser.add_argument("--overwrite", action="store_true", help="replace thumbnails that exist")
        parser.add_argument("--dry-run", action="store_true", help="show what would happen, write nothing")
        args = parser.parse_args(argv)
        results = run(args.src, args.out, args.size, args.text, args.quality, args.overwrite, args.dry_run)
        for name, status, detail in results:
            print(f"{name:<12} {status:<10} {detail}")
        failed = sum(1 for _, status, _ in results if status == "failed")
        print(f"{len(results)} files: {failed} failed")
        return 1 if failed else 0


    if __name__ == "__main__":
        sys.exit(main())
''', TOOL)


def thumbmaker(*args):
    done = subprocess.run([sys.executable, str(TOOL / "thumbmaker.py"), *args], cwd=LAB,
                          capture_output=True, encoding="utf-8")
    print((done.stdout + done.stderr).rstrip())
    print(f"[exit code {done.returncode}]")


OUT = LAB / "marked"
thumbmaker(str(SAMPLES), "--out", str(OUT), "--dry-run")
print("output folder created by the dry run:", OUT.exists())
```

```text
beach.jpg    would-make beach_thumb.jpg
broken.png   would-make broken_thumb.jpg
fake.jpg     would-make fake_thumb.jpg
icon.png     would-make icon_thumb.jpg
logo.png     would-make logo_thumb.jpg
notes.txt    ignored    not an image file name
phone.jpg    would-make phone_thumb.jpg
portrait.jpg would-make portrait_thumb.jpg
8 files: 0 failed
[exit code 0]
output folder created by the dry run: False
```

The dry run listed the plan and **wrote nothing** (the folder does not even exist). Now the real run, with a watermark:

```python run
thumbmaker(str(SAMPLES), "--out", str(OUT), "--text", "(c) demo")
```

```text
beach.jpg    made       160 x 120
broken.png   failed     OSError: image file is truncated
fake.jpg     failed     UnidentifiedImageError: cannot identify image file 'fake.jpg'
icon.png     made       40 x 30
logo.png     made       160 x 160
notes.txt    ignored    not an image file name
phone.jpg    made       90 x 160
portrait.jpg made       96 x 160
8 files: 2 failed
[exit code 1]
```

The tool made the files, reported the bad inputs without stopping, and returned exit code `1` because something failed (a script that calls it can react to that). Now the proof that the **watermark is really there** and that the sizes are right. We make the same thumbnails **without** text in another folder and look at the **difference**:

```python run
thumbmaker(str(SAMPLES), "--out", str(LAB / "plain"))
print()
for name in ("beach_thumb.jpg", "phone_thumb.jpg", "icon_thumb.jpg"):
    with Image.open(OUT / name) as marked, Image.open(LAB / "plain" / name) as plain:
        box = ImageChops.difference(marked.convert("RGB"), plain.convert("RGB")).getbbox()
        print(f"{name:<16} size {marked.size} | where the watermark changed pixels: {box}")
```

```text
beach.jpg    made       160 x 120
broken.png   failed     OSError: image file is truncated
fake.jpg     failed     UnidentifiedImageError: cannot identify image file 'fake.jpg'
icon.png     made       40 x 30
logo.png     made       160 x 160
notes.txt    ignored    not an image file name
phone.jpg    made       90 x 160
portrait.jpg made       96 x 160
8 files: 2 failed
[exit code 1]

beach_thumb.jpg  size (160, 120) | where the watermark changed pixels: (96, 104, 160, 120)
phone_thumb.jpg  size (90, 160) | where the watermark changed pixels: (56, 144, 88, 160)
icon_thumb.jpg   size (40, 30) | where the watermark changed pixels: (0, 15, 40, 30)
```

The changed region is always in the **bottom-right corner**, and nowhere else, which is where `anchor="rb"` put the text. The longest side never exceeds 160, the icon stayed small, and the phone photo is the right way up. Running the tool once more with the same arguments would report every file as `skipped`.

**Try it.**

1. A real folder can contain `a.jpg` **and** `a.png`. What does this tool do with the second one, and how would you fix it?
2. Add `--recursive`, so that subfolders are entered and the folder structure is copied to the output. What must you be careful about?

<details><summary>Answer</summary>

1. Both would write `a_thumb.jpg`; the second is reported as `skipped: output exists`, which is **misleading** because it is a different picture. Fix: put the original suffix in the output name (`a_jpg_thumb.jpg`), or keep a set of target names used in this run and add a counter on a clash, or keep the original extension and write the thumbnail in the same format.
2. Use `src_dir.rglob("*")` instead of `iterdir`, and compute `target = out_dir / path.relative_to(src_dir)` so that the structure is mirrored (create the parent folders with `target.parent.mkdir(parents=True, exist_ok=True)`). Careful: if the output folder is **inside** the input folder, the next run would find the thumbnails and make thumbnails of thumbnails: skip any path under `out_dir`.

</details>

### 11.2 Project: a contact sheet

**The goal.** One picture that shows many pictures: a grid of thumbnails, each with its file name. Bad files appear as a grey "cannot open" tile instead of stopping everything.

**The plan.** `tile` makes one cell (shrink, centre, label); `contact_sheet` lays the cells out in a grid with `paste`.

```python run
def tile(path, cell=(120, 110), label_height=16):
    """One cell: the picture shrunk to fit, centred, with the file name under it."""
    width, height = cell
    tile_img = Image.new("RGB", (width, height + label_height), (235, 235, 235))
    try:
        with Image.open(path) as opened:
            picture = flatten(ImageOps.exif_transpose(opened), "white")
        picture.thumbnail(cell, Image.Resampling.LANCZOS)
        tile_img.paste(picture, ((width - picture.width) // 2, (height - picture.height) // 2))
        name_colour = (20, 20, 20)
    except (OSError, ValueError):
        ImageDraw.Draw(tile_img).text((width // 2, height // 2), "cannot open", fill=(160, 0, 0),
                                      font=ImageFont.load_default(size=12), anchor="mm")
        name_colour = (160, 0, 0)
    label = Path(path).name if len(Path(path).name) <= 16 else Path(path).name[:15] + "~"
    ImageDraw.Draw(tile_img).text((width // 2, height + label_height // 2), label, fill=name_colour,
                                  font=ImageFont.load_default(size=11), anchor="mm")
    return tile_img


def contact_sheet(paths, columns=4, cell=(120, 110), gap=8):
    tiles = [tile(p, cell) for p in paths]
    rows_needed = -(-len(tiles) // columns)                       # ceiling division
    tile_w, tile_h = tiles[0].size
    sheet = Image.new("RGB", (columns * tile_w + (columns + 1) * gap, rows_needed * tile_h + (rows_needed + 1) * gap), "white")
    for number, one in enumerate(tiles):
        row, column = divmod(number, columns)
        sheet.paste(one, (gap + column * (tile_w + gap), gap + row * (tile_h + gap)))
    return sheet


files = [p for p in sorted(SAMPLES.iterdir()) if p.is_file() and p.suffix != ".txt"]
sheet = contact_sheet(files)
print("pictures:", [p.name for p in files])
print("sheet size:", sheet.size, "for", len(files), "tiles in 4 columns")
sheet.save(LAB / "sheet.png")
print(ascii_art(sheet, 64))
```

```text
pictures: ['beach.jpg', 'broken.png', 'fake.jpg', 'icon.png', 'logo.png', 'phone.jpg', 'portrait.jpg']
sheet size: (520, 276) for 7 tiles in 4 columns
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@*************+#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@++++++==++++++*@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%%%%%@@@@@@
@+++++=====++++*@@@@%%%%%%%%%@@@@@@%%%%%%%%%@@@@@@@@@-::::%@@@@@
@+++++====+++++*@@@@%%%%%%%%%@@@@@@%%%%%%%%%@@@@@@@@@=----%@@@@@
@++++++++++++++*@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@#*************#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@%%%%%%%@@@@@@@@%%%%%%%%@@@@@@@@@%%%%%%@@@@@@@@@%%%%%%%@@@@@
@@@@@@@@@@@@@@@@@@@@%%%%%%%%@@@@@@@@%######%@@@@@@@@@@@@@@@@@@@@
@@@@@%#***#%@@@@@@@@*====*##@@@@@@@%-------=%@@@@@@@@@@@@@@@@@@@
@@@#+++++++++%@@@@@@*======+%@@@@@@%---==--=%@@@@@@@@@@@@@@@@@@@
@@%+++++++++++@@@@@@*======+%@@@@@@%--====-=%@@@@@@@@@@@@@@@@@@@
@@#+++++++++++%@@@@@*======+%@@@@@@%--====-=%@@@@@@@@@@@@@@@@@@@
@@@*+++++++++#@@@@@@*======+%@@@@@@%--===--=%@@@@@@@@@@@@@@@@@@@
@@@@%*++++*#%@@@@@@@+======+%@@@@@@%-------=%@@@@@@@@@@@@@@@@@@@
@@@@@@%%%%%@@@@@@@@@#*******@@@@@@@%+++++++*@@@@@@@@@@@@@@@@@@@@
@@@@@%%%%%%%@@@@@@@@@%@%@%%@@@@@@@@@%%%%%%%@@@@@@@@@@@@@@@@@@@@@
```

The text art is only a rough shadow of the real sheet (open `sheet.png` in your own session to see it), but the **grid is visible**: seven tiles in two rows, with the empty last cells white. The two damaged files (`broken.png`, `fake.jpg`) got an error tile and did not stop the sheet.

**Try it.** The sheet is always 4 columns. How would you choose the number of columns so that the whole sheet is about as wide as it is high?

<details><summary>Answer</summary>

For `n` tiles of the same size, the nearest-to-square grid has `columns = ceil(sqrt(n))`: `columns = math.ceil(math.sqrt(len(tiles)))`. For 9 tiles that is 3 by 3; for 7 tiles it is 3 columns and 3 rows (the last row part empty). If the tiles are wider than high, use a few more rows than columns.

</details>

### 11.3 Project: a picture doctor

**The goal.** For every picture in a folder, one line of facts and warnings, so that you know **before** a batch run what you are dealing with: size, mode, format, megapixels, file size, brightness, transparency, rotation note, the dominant colour, and a verdict.

**The plan.**

1. `inspect_image(path)` returns a dictionary, never raises: a damaged file gives a record with a `problem` key.
2. `dominant_colour(img)` shrinks the picture, quantizes it to three colours and takes the most common one.
3. `verdict(info)` turns the facts into short warnings.

```python run
def dominant_colour(img):
    """The most common of three representative colours, as '#rrggbb'."""
    small = img.convert("RGB").resize((48, 48))
    counts = small.quantize(3).convert("RGB").getcolors()
    count, (r, g, b) = max(counts)
    return f"#{r:02x}{g:02x}{b:02x}"


def inspect_image(path):
    path = Path(path)
    info = {"name": path.name, "kb": round(path.stat().st_size / 1024, 1)}
    try:
        with Image.open(path) as img:
            info.update(format=img.format, mode=img.mode, size=img.size)
            info["orientation"] = img.getexif().get(0x0112, 1)
            info["transparent"] = img.mode in ("RGBA", "LA") or "transparency" in img.info
            rgb = img.convert("RGB")                         # also loads every pixel: damaged files fail here
        mean = ImageStat.Stat(rgb.convert("L")).mean[0]
        info["brightness"] = "dark" if mean < 85 else "bright" if mean > 170 else "normal"
        info["colour"] = dominant_colour(rgb)
    except (OSError, ValueError) as error:
        info["problem"] = type(error).__name__
    return info


def verdict(info):
    if "problem" in info:
        return f"CANNOT OPEN ({info['problem']})"
    notes = []
    if info["orientation"] != 1:
        notes.append("needs exif_transpose")
    if info["transparent"]:
        notes.append("transparent: flatten before JPEG")
    if info["size"][0] * info["size"][1] < 100 * 100:
        notes.append("small")
    if info["brightness"] != "normal":
        notes.append(info["brightness"])
    return "; ".join(notes) or "ok"


print(f"{'file':<13}{'format':<7}{'mode':<6}{'size':<11}{'MP':>5}{'KB':>8}  {'colour':<8} verdict")
for entry in sorted(SAMPLES.iterdir()):
    if not entry.is_file():
        continue
    info = inspect_image(entry)
    if "problem" in info:
        print(f"{info['name']:<13}{'-':<7}{'-':<6}{'-':<11}{'-':>5}{info['kb']:>8}  {'-':<8} {verdict(info)}")
    else:
        megapixels = info["size"][0] * info["size"][1] / 1_000_000
        print(f"{info['name']:<13}{info['format']:<7}{info['mode']:<6}{info['size'][0]}x{info['size'][1]:<7}{megapixels:>5.2f}{info['kb']:>8}  {info['colour']:<8} {verdict(info)}")
```

```text
file         format mode  size          MP      KB  colour   verdict
beach.jpg    JPEG   RGB   640x480     0.31   161.4  #8c8c8c  ok
broken.png   -      -     -              -    49.5  -        CANNOT OPEN (OSError)
fake.jpg     -      -     -              -     0.0  -        CANNOT OPEN (UnidentifiedImageError)
icon.png     PNG    RGB   40x30      0.00     0.1  #7800a0  small; dark
logo.png     PNG    RGBA  300x300     0.09     2.0  #1e78dc  transparent: flatten before JPEG; dark
notes.txt    -      -     -              -     0.0  -        CANNOT OPEN (UnidentifiedImageError)
phone.jpg    JPEG   RGB   320x180     0.06    31.7  #7a7a7a  needs exif_transpose
portrait.jpg JPEG   RGB   300x500     0.15    75.8  #656565  ok
```

(File sizes belong to this machine's libraries.) Read the table like a report: `phone.jpg` is flagged as needing `exif_transpose`, `logo.png` as transparent, `icon.png` as small, and the three non-images (`broken.png`, `fake.jpg`, `notes.txt`) as unopenable **before** any batch is started. The doctor works on the pixels only through `convert("RGB")` and `ImageStat`, so it handles every mode of section 4.

**Try it.** Add a warning for pictures whose longest side is more than `4000` pixels ("huge: shrink before upload"). Then say what else the doctor could check cheaply **without loading the pixels**.

<details><summary>Answer</summary>

Inside `verdict`: `if max(info["size"]) > 4000: notes.append("huge: shrink before upload")`. Without loading any pixels you can still check, from the header alone: **format** and **mode** (`img.format`, `img.mode`), **size**, **EXIF tags** (camera, date, GPS: `img.getexif()`), the number of **frames** (`getattr(img, "n_frames", 1)` for animations), and whether the **file extension matches the real format** (`.jpg` that is really a PNG). Opening is cheap because `Image.open` is lazy; only `convert`, `load` and `getpixel` read the pixels.

</details>

## Summary

- An image is a **grid of pixels**, each a few numbers: the **mode** says how many and what they mean (`L`, `RGB`, `RGBA`, `P`, `1`). Memory use is `width * height * bytes per pixel`, regardless of the file size.
- **Coordinates:** `size` is `(width, height)`; a pixel is `(x, y)` from the top-left; a crop box is `(left, upper, right, lower)` with the **far edge excluded**; drawing includes **both** corners; numpy shapes are `(height, width, channels)`.
- **Files:** `Image.open` is **lazy**; use `with`; damaged files fail at `load()`. **PNG** is lossless and has alpha; **JPEG** is lossy and has **no alpha channel**, so transparent images must be **flattened** onto a background first. Photographs belong in JPEG or WebP, everything with sharp edges or transparency in PNG.
- **Photos from phones** carry an EXIF rotation note: call `ImageOps.exif_transpose` first. Saving without `exif=` strips location and camera data.
- **Geometry:** `resize` (any size, `LANCZOS` to shrink), `thumbnail` (in place, fits, never enlarges, returns `None`), `crop`, `rotate` and `transpose`, `ImageOps.fit/contain/pad`, `paste` with a mask.
- **Drawing and text:** `ImageDraw`, anchors for placing text, an **outline** for readability, an RGBA **layer plus `alpha_composite`** for watermarks.
- **Filters and maths:** `ImageFilter`, `ImageEnhance`, `ImageOps`, `point`, `ImageChops` (clipped arithmetic, `difference().getbbox()` finds changes), `ImageStat`. In numpy, widen the type and **clip** before going back to `uint8`.
- **Batches:** never touch the originals, decide by opening, catch per file, skip what exists, report, and **prove** with fingerprints. Keep the **decompression-bomb guard** for untrusted files.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say what the mode of an image means and compute its memory size from width, height and mode.
- [ ] I can open, convert and save an image, and say why `Image.open` is lazy and why I use `with`.
- [ ] I can explain why a PNG keeps transparency and a JPEG does not, and I can flatten a transparent image onto a background.
- [ ] I can choose between PNG, JPEG and WebP for a given kind of picture.
- [ ] I can rotate a phone photo upright with `exif_transpose` and say why it must come first.
- [ ] I can state the order of `size`, a pixel position, a crop box and a numpy shape.
- [ ] I can say what `thumbnail` does differently from `resize`, and why `img = img.thumbnail(...)` fails.
- [ ] I can fit a picture into a fixed box in the three ways (`fit`, `contain`, `pad`) and say what each gives up.
- [ ] I can draw shapes and text at a computed position with an anchor, and add a watermark that is readable on dark and bright pictures.
- [ ] I can blur, sharpen, find edges and adjust brightness and contrast, and find where two pictures differ.
- [ ] I can write a batch function that never modifies originals, survives bad files and reports what it did.
- [ ] I can name the guard that protects against huge images and say when I may turn it off.

## Further reading

- The Pillow documentation (pillow.readthedocs.io): the **Handbook** explains every module (`Image`, `ImageDraw`, `ImageFilter`, ...) with its parameters, and the **Tutorial** covers sections 1 to 5 in another order. The release notes list **deprecations**, like `getdata`, so read them when you upgrade.
- OpenCV and scikit-image: when you need to **analyse** pictures (find shapes, track motion) rather than change them. Both work on numpy arrays, the format of section 2.4.
- da.* and ds.* (numpy and pandas): the same `(rows, columns)` thinking; ml.* for how pictures become training data.
- core.21 (concurrency): `ProcessPoolExecutor` for batches of thousands of images; core.20 (profiling): measure before you optimise; core.12 (`pathlib`): the file handling used throughout.
- lib.02 (settings and secrets) for reading the paths and quality settings of a batch tool from `.env`.
- The next module of this track, lib.04, adds another library; each library chapter works alone.
