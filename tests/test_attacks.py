import unittest
import numpy as np
from PIL import Image
from attacks import ATTACKS, apply_attack
from evaluation import evaluate
from watermark import embed


class TestAttacks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(321)
        cls.original = Image.fromarray(rng.integers(0, 256, (512, 512, 3), dtype=np.uint8))
        cls.marked, _ = embed(cls.original, 'RIVET-01', 'test-key', 60)

    def test_all_attacks(self):
        for method, params in ATTACKS.items():
            with self.subTest(method=method):
                image = apply_attack(self.marked, method, params[0])
                self.assertEqual(image.size, self.marked.size)
                result = evaluate(self.original, image, 'RIVET-01', 'test-key')
                self.assertGreaterEqual(result['BER'], 0)
                self.assertLessEqual(result['BER'], 1)
                self.assertGreaterEqual(result['SSIM'], -1)
                self.assertLessEqual(result['SSIM'], 1)

    def test_no_attack(self):
        result = evaluate(self.original, self.marked, 'RIVET-01', 'test-key')
        self.assertEqual(result['BER'], 0)
        self.assertTrue(result['Verified'])

if __name__ == '__main__':
    unittest.main()
