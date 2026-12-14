import argparse
from pathlib import Path
import pandas as pd
from PIL import Image
from attacks import ATTACKS, apply_attack
from evaluation import evaluate
from watermark import embed


def main():
    parser = argparse.ArgumentParser(description='RIVET Sprint 2 batch evaluation')
    parser.add_argument('--input', required=True, help='Folder citra PNG/JPEG/WebP')
    parser.add_argument('--output', default='results/sprint2_results.csv')
    parser.add_argument('--asset-id', default='RIVET-01')
    parser.add_argument('--key', required=True)
    parser.add_argument('--strength', type=int, default=40)
    args = parser.parse_args()
    paths = sorted(p for p in Path(args.input).iterdir() if p.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'})
    if not paths:
        raise SystemExit('Folder tidak memiliki citra yang didukung.')
    rows = []
    for path in paths:
        try:
            original = Image.open(path).convert('RGB')
            marked, _ = embed(original, args.asset_id, args.key, args.strength)
            for method, params in [('None', [0]), *ATTACKS.items()]:
                for value in params:
                    candidate = marked if method == 'None' else apply_attack(marked, method, value)
                    result = evaluate(original, candidate, args.asset_id, args.key)
                    rows.append({'Image': path.name, 'Attack': method, 'Parameter': value, 'Strength': args.strength, **result})
        except Exception as error:
            rows.append({'Image': path.name, 'Attack': 'ERROR', 'Error': str(error)})
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(target, index=False)
    print(f'Saved {len(rows)} rows to {target}')


if __name__ == '__main__':
    main()
