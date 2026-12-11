# VertiScope image quality

Per-image quality metrics used in the VertiScope manuscript (Smart Agricultural Technology).

The field images are not included.

## Metrics

Each JPEG is decoded at one quarter resolution in greyscale. The pixel metrics use the central 70% x 70% region.

| Column | Metric |
|---|---|
| `laplacian_variance` | Variance of the Laplacian (focus measure Q) |
| `mean_grey` | Mean grey level (0-255) |
| `near_black_pct` | Percentage of pixels with grey level <= 5 |
| `near_white_pct` | Percentage of pixels with grey level >= 250 |
| `exposure_s` | Exposure time from EXIF (s) |
| `iso` | ISO from EXIF |

## Usage

```
pip install -r requirements.txt
python image_quality.py <image_folder> metrics.csv
```

The folder is searched recursively. A second file, `metrics_summary.csv`, gives the median and 90th percentile of each metric per sub-folder. Use `--group-by none` to skip it. The thresholds can be changed with `--black` and `--white`.

## Licence

MIT. See `LICENSE`.
