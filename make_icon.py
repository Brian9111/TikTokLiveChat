"""Converts chat.png into a multi-size chat.ico (padded to a square, keeps transparency)."""
from PIL import Image

src = Image.open("chat.png").convert("RGBA")
side = max(src.size)
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
canvas.paste(src, ((side - src.width) // 2, (side - src.height) // 2))
canvas = canvas.resize((256, 256), Image.LANCZOS)
canvas.save("chat.ico", format="ICO",
            sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("chat.ico created")
