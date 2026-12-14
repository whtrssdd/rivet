import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from watermark import extract, extract_raw_bits, packet_bits


def evaluate(original: Image.Image, candidate: Image.Image, asset_id: str, key: str) -> dict:
    a = np.asarray(original.convert('RGB'))
    b = np.asarray(candidate.convert('RGB'))
    if a.shape != b.shape:
        raise ValueError('Resolusi citra tidak sama.')
    expected = packet_bits(asset_id)
    observed = extract_raw_bits(candidate, key, len(expected))
    ber = float(np.mean(expected != observed))
    recovered = extract(candidate, key)
    return {
        'PSNR (dB)': round(float(peak_signal_noise_ratio(a, b, data_range=255)), 3),
        'SSIM': round(float(structural_similarity(a, b, data_range=255, channel_axis=2)), 5),
        'BER': round(ber, 5),
        'Bit Accuracy (%)': round((1 - ber) * 100, 2),
        'Verified': recovered == asset_id,
        'Extracted': recovered or '',
    }
