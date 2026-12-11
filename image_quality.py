import argparse
import csv
import glob
import os

import cv2
import numpy as np
from PIL import Image

EXIF_IFD = 34665
EXPOSURE_TIME = 33434
ISO = 34855


def central_region(gray, keep=0.70):
    h, w = gray.shape
    m = (1.0 - keep) / 2.0
    return gray[int(m * h):int((1.0 - m) * h), int(m * w):int((1.0 - m) * w)]


def pixel_metrics(path, black=5, white=250):
    gray = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_4)
    if gray is None:
        return None
    g = central_region(gray)
    return {
        'laplacian_variance': round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1),
        'mean_grey': round(float(g.mean()), 1),
        'near_black_pct': round(float((g <= black).mean() * 100), 2),
        'near_white_pct': round(float((g >= white).mean() * 100), 2),
    }


def exposure(path):
    try:
        sub = Image.open(path).getexif().get_ifd(EXIF_IFD)
    except Exception:
        return '', ''
    t = sub.get(EXPOSURE_TIME)
    return (float(t) if t is not None else ''), sub.get(ISO, '')


def summarise(rows, key):
    cols = ['laplacian_variance', 'mean_grey', 'near_black_pct', 'near_white_pct', 'exposure_s']
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r)
    out = []
    for g, rs in sorted(groups.items()):
        rec = {key: g, 'n': len(rs)}
        for c in cols:
            v = np.array([float(r[c]) for r in rs if r[c] != ''])
            rec[c + '_median'] = round(float(np.median(v)), 4) if v.size else ''
            rec[c + '_p90'] = round(float(np.percentile(v, 90)), 4) if v.size else ''
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description='Per-image quality metrics for JPEG field images.')
    ap.add_argument('folder', help='folder searched recursively for .jpg files')
    ap.add_argument('out_csv', help='per-image output CSV')
    ap.add_argument('--group-by', default='folder', choices=['folder', 'none'],
                    help='write a summary CSV grouped by sub-folder')
    ap.add_argument('--black', type=int, default=5, help='near-black threshold (grey level <= value)')
    ap.add_argument('--white', type=int, default=250, help='near-white threshold (grey level >= value)')
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.folder, '**', '*.jp*g'), recursive=True))
    rows = []
    for p in files:
        m = pixel_metrics(p, a.black, a.white)
        if m is None:
            continue
        t, iso = exposure(p)
        rows.append({'file': os.path.relpath(p, a.folder),
                     'folder': os.path.dirname(os.path.relpath(p, a.folder)) or '.',
                     **m, 'exposure_s': t, 'iso': iso})

    fields = ['file', 'folder', 'laplacian_variance', 'mean_grey', 'near_black_pct',
              'near_white_pct', 'exposure_s', 'iso']
    with open(a.out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    if a.group_by != 'none' and rows:
        summary = summarise(rows, a.group_by)
        base, ext = os.path.splitext(a.out_csv)
        with open(base + '_summary' + (ext or '.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
            w.writeheader()
            w.writerows(summary)
    print(len(rows), 'images processed')


if __name__ == '__main__':
    main()
