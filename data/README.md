# Data (not committed)

Download `CICIDS2017_improved.zip` (about 328 MB) into this folder and unzip it here:

https://intrusion-detection.distrinet-research.be/CNS2022/Dataset_Download.html

- SHA-256 of the zip downloaded 2026-12-28: `97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883`
- Error notes: https://intrusion-detection.distrinet-research.be/CNS2022/CICIDS2017.html
- The authors say "Attempted" flows must not be treated as a separate label.
- No licence was found on the download pages. Do not redistribute; cite the authors.

## CSE-CIC-IDS2018 (second dataset)

`CSECICIDS2018_improved.zip` (9.7 GB, 36 GB unzipped, 63,195,145 flows in 10 day files) from the same download page. Keep it zipped in `data/cicids2018/`.

- SHA-256 of the zip downloaded 2026-12-29: `7f7b6f8065a88527bcb6e1579f088e1d0480a49903c5fd7e4e907ab238344f6e`
- Same columns as the 2017 files.
- `python src/sample2018.py` writes the sample next to the zip; `IDS_DATASET=2018` runs any script on it.
