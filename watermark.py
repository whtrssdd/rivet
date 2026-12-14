"""RIVET Sprint 2: blind DWT-DCT watermarking baseline, CPU-only."""
import hashlib
import io
import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

MAGIC = b'RV'
REPEAT = 3
BLOCK = 8


def _dwt(a):
    h, w = a.shape
    p = np.pad(a.astype(float), ((0, h % 2), (0, w % 2)), mode='edge')
    lo = (p[::2] + p[1::2]) / np.sqrt(2)
    hi = (p[::2] - p[1::2]) / np.sqrt(2)
    return ((lo[:, ::2] + lo[:, 1::2]) / np.sqrt(2),
            ((lo[:, ::2] - lo[:, 1::2]) / np.sqrt(2),
             (hi[:, ::2] + hi[:, 1::2]) / np.sqrt(2),
             (hi[:, ::2] - hi[:, 1::2]) / np.sqrt(2)), (h, w))


def _idwt(ll, details, shape):
    lh, hl, hh = details
    low = np.empty((ll.shape[0], ll.shape[1] * 2))
    high = np.empty_like(low)
    low[:, ::2], low[:, 1::2] = (ll + lh) / np.sqrt(2), (ll - lh) / np.sqrt(2)
    high[:, ::2], high[:, 1::2] = (hl + hh) / np.sqrt(2), (hl - hh) / np.sqrt(2)
    a = np.empty((ll.shape[0] * 2, ll.shape[1] * 2))
    a[::2], a[1::2] = (low + high) / np.sqrt(2), (low - high) / np.sqrt(2)
    return a[:shape[0], :shape[1]]


def _seed(key):
    if not key:
        raise ValueError('Kunci rahasia tidak boleh kosong.')
    return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:8], 'big')


def _packet(message):
    data = message.encode('utf-8')
    if not data or len(data) > 16:
        raise ValueError('Asset ID harus 1 sampai 16 byte UTF-8.')
    body = MAGIC + bytes([len(data)]) + data
    return body + hashlib.sha256(body).digest()[:4]


def _bits(data):
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))


def _positions(shape):
    return [(r, c) for r in range(0, shape[0] - 7, BLOCK)
            for c in range(0, shape[1] - 7, BLOCK)]


def _ycc(rgb):
    return np.asarray(Image.fromarray(rgb.astype(np.uint8), 'RGB').convert('YCbCr'), dtype=float)


def _rgb(ycc):
    return np.asarray(Image.fromarray(np.clip(np.rint(ycc), 0, 255).astype(np.uint8), 'YCbCr').convert('RGB'))


def _read_bits(ll, key, n):
    pos = _positions(ll.shape)
    count = n * REPEAT
    if count > len(pos):
        raise ValueError('Kapasitas citra tidak mencukupi.')
    indices = np.random.default_rng(_seed(key)).permutation(len(pos))[:count]
    result = []
    for index in indices:
        r, c = pos[int(index)]
        f = dctn(ll[r:r+8, c:c+8], norm='ortho')
        result.append(int(f[2, 3] > f[3, 2]))
    return (np.array(result).reshape(n, REPEAT).sum(axis=1) >= 2).astype(np.uint8)


def embed(image, message, key, strength=40):
    if not 8 <= strength <= 80:
        raise ValueError('Strength harus 8 sampai 80.')
    rgb = np.asarray(image.convert('RGB'))
    ycc = _ycc(rgb)
    ll, details, shape = _dwt(ycc[:, :, 0])
    stream = np.repeat(_bits(_packet(message)), REPEAT)
    pos = _positions(ll.shape)
    if len(stream) > len(pos):
        raise ValueError(f'Citra terlalu kecil: butuh {len(stream)} blok, tersedia {len(pos)}.')
    indices = np.random.default_rng(_seed(key)).permutation(len(pos))[:len(stream)]
    changed = ll.copy()
    for bit, index in zip(stream, indices):
        r, c = pos[int(index)]
        f = dctn(changed[r:r+8, c:c+8], norm='ortho')
        mean = (f[2, 3] + f[3, 2]) / 2
        delta = strength / 2
        f[2, 3], f[3, 2] = ((mean + delta, mean - delta) if bit else
                              (mean - delta, mean + delta))
        changed[r:r+8, c:c+8] = idctn(f, norm='ortho')
    ycc[:, :, 0] = _idwt(changed, details, shape)
    result = _rgb(ycc)
    return Image.fromarray(result), {
        'psnr': float(peak_signal_noise_ratio(rgb, result, data_range=255)),
        'ssim': float(structural_similarity(rgb, result, data_range=255, channel_axis=2)),
        'payload_bits': len(_bits(_packet(message)))
    }


def extract(image, key):
    ll, _, _ = _dwt(_ycc(np.asarray(image.convert('RGB')))[:, :, 0])
    header = np.packbits(_read_bits(ll, key, 24)).tobytes()
    if header[:2] != MAGIC or header[2] > 16:
        return None
    n = header[2]
    packet = np.packbits(_read_bits(ll, key, (7+n)*8)).tobytes()
    body, checksum = packet[:3+n], packet[3+n:7+n]
    if checksum != hashlib.sha256(body).digest()[:4]:
        return None
    try:
        return body[3:].decode('utf-8')
    except UnicodeDecodeError:
        return None


def png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return buffer.getvalue()


def packet_bits(message):
    return _bits(_packet(message))


def extract_raw_bits(image, key, count):
    ll, _, _ = _dwt(_ycc(np.asarray(image.convert('RGB')))[:, :, 0])
    return _read_bits(ll, key, count)
