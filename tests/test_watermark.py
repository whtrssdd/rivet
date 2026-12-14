import unittest
import numpy as np
from PIL import Image
from watermark import embed, extract

class TestWatermark(unittest.TestCase):
    def test_round_trip(self):
        rng = np.random.default_rng(123)
        image = Image.fromarray(rng.integers(0, 256, (512, 512, 3), dtype=np.uint8))
        marked, metrics = embed(image, 'RIVET-01', 'test-key', 60)
        self.assertEqual(extract(marked, 'test-key'), 'RIVET-01')
        self.assertGreater(metrics['psnr'], 20)
        self.assertGreater(metrics['ssim'], 0.5)
        self.assertIsNone(extract(marked, 'wrong-key'))

if __name__ == '__main__':
    unittest.main()
