# Logo Preparation

The header band is dark (`#1A1108`), so the logo needs to render in white. Here's how to prep one.

## If user provides a white-on-transparent PNG

You're done. Use the path directly as `logo_path`.

## If user provides a dark logo on a colored background (most common)

Use PIL to:
1. Make the background transparent
2. Convert the dark text/marks to white
3. Crop tightly

```python
from PIL import Image
import numpy as np

INPUT  = "/home/claude/uploaded_logo.png"   # whatever the user gave you
OUTPUT = "/home/claude/<company>_logo_white.png"

img = Image.open(INPUT).convert("RGBA")
data = np.array(img)
r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]

# Detect background color from the corner pixel and threshold around it.
# Adjust if the corner isn't representative of the background.
bg_r, bg_g, bg_b = data[0,0,0], data[0,0,1], data[0,0,2]
bg_mask = (
    (np.abs(r.astype(int) - bg_r) < 40) &
    (np.abs(g.astype(int) - bg_g) < 40) &
    (np.abs(b.astype(int) - bg_b) < 40)
)

# Background -> transparent
data[:,:,3] = np.where(bg_mask, 0, 255)

# Foreground -> white
fg = ~bg_mask
data[:,:,0][fg] = 255
data[:,:,1][fg] = 255
data[:,:,2][fg] = 255

result = Image.fromarray(data)
# Crop to content
bbox = result.getbbox()
result = result.crop(bbox)
result.save(OUTPUT)
print(f"Saved white logo to {OUTPUT}, size: {result.size}")
```

## If user provides only a logo URL

Use `web_fetch` to download it first, then run the prep above. Save the original to `/home/claude/uploaded_logo.png` before processing.

## If no logo is available

Set `logo_path = None` in the CONFIG. The header will render with just the company name in the headline — that's fine.

## Sizing notes

The script renders the logo at 9pt height, scaled proportionally. So:
- Wide wordmarks (e.g. "ANTHROPIC") render fine
- Tall logos with a stacked icon + text may look small. In that case, prefer the horizontal lockup if the company has one.
