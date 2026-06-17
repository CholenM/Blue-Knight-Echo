import os
import textwrap
from PIL import Image, ImageTk
from app_config import script_dir, image_dir

def load_image(filename, default_size=(50, 50)):
    if image_dir and os.path.isdir(image_dir):
        try:
            path = os.path.join(image_dir, filename)
            if not os.path.exists(path):
                 path_alt = os.path.join(script_dir, filename)
                 if os.path.exists(path_alt):
                     print(f"Note: Loaded image {filename} from script directory, not Images/.")
                     return Image.open(path_alt)
                 print(f"Warning: Could not load image {filename} from {path} or {path_alt}")
                 return Image.new('RGB', default_size, color='grey')
            return Image.open(path)
        except Exception as e:
            print(f"Warning: Could not load image {filename}: {e}")
            return Image.new('RGB', default_size, color='grey')
    else:
        print(f"Warning: Image directory '{image_dir}' not found or not a directory. Cannot load {filename}.")
        return Image.new('RGB', default_size, color='grey')

def fit_image_to_size(path, target_size, fallback_color=(200,200,200)):
    """Resize image while keeping aspect ratio, fit inside target size"""
    tw, th = target_size
    try:
        img = Image.open(path).convert("RGBA")
    except Exception:
        return ImageTk.PhotoImage(Image.new("RGBA", target_size, fallback_color))

    img.thumbnail((tw, th), Image.LANCZOS)
    bg = Image.new("RGBA", target_size, (255,255,255,0))
    x = (tw - img.width) // 2
    y = (th - img.height) // 2
    bg.paste(img, (x, y), img)
    return ImageTk.PhotoImage(bg)

def wrap_to_lines(text, max_chars=20, max_lines=3):
    """Wrap text into multiple lines for buttons/labels"""
    lines = textwrap.wrap(text, width=max_chars)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] += "..."
    return "\n".join(lines)