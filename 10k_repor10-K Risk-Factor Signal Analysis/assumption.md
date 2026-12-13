# Assumption

- The filename regex expects NOAA's creation-date part after `_c` to contain exactly eight digits (`\d{8}`). It checks the digit count only; it does not validate the digits' order or whether they form a real calendar date.
- NOAA's annual Storm Events details files will keep the current naming format: `StormEvents_details-ftp_v1.0_d<year>_c<date>.csv.gz`.
- The details files will remain gzip-compressed CSV files. If NOAA changes the file naming or format, update the download and loading logic before continuing the analysis.
- Damage values without a K/M/B suffix are already in dollars; K, M, and B mean thousands, millions, and billions of dollars, respectively.
- Blank or missing damage values remain null rather than being treated as zero; explicit zero values (such as `0.00K`) become numeric `0`.
- Unexpected nonnumeric damage values raise an error instead of being silently discarded.
