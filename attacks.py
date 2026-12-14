import io
import numpy as np
from PIL import Image, ImageFilter


def apply_attack(image: Image.Image, method: str, value: float) -> Image.Image:
    image = image.convert('RGB')
    w, h = image.size
    if method == 'JPEG':
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=int(value))
        buffer.seek(0)
        return Image.open(buffer).convert('RGB')
    if method == 'Blur':
        return image.filter(ImageFilter.GaussianBlur(radius=float(value)))
    if method == 'Noise':
        rng = np.random.default_rng(42)
        array = np.asarray(image, dtype=np.float64)
        array = np.clip(array + rng.normal(0, value, array.shape), 0, 255).astype(np.uint8)
        return Image.fromarray(array)
    if method == 'Resize':
        scale = float(value) / 100
        small = image.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.Resampling.LANCZOS)
        return small.resize((w, h), Image.Resampling.LANCZOS)
    if method == 'Crop':
        fraction = float(value) / 100
        dx, dy = round(w * fraction / 2), round(h * fraction / 2)
        cropped = image.crop((dx, dy, w - dx, h - dy))
        canvas = Image.new('RGB', (w, h))
        canvas.paste(cropped, (dx, dy))
        return canvas
    raise ValueError('Jenis serangan tidak dikenal.')


ATTACKS = {
    'JPEG': [90, 70, 50, 30],
    'Blur': [0.5, 1.0, 2.0],
    'Noise': [2, 5, 10],
    'Resize': [75, 50, 25],
    'Crop': [5, 10, 20],
}
