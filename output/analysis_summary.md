# Rajshahi Drive-Test Analysis Summary

## What the source files are

- `Rajshahi_Idle.part1.rar` and `Rajshahi_Idle.part2.rar` unpack to `Rajshahi_Idle.xlsx`.
- Columns include Time, Longitude, Latitude, Cell Id, DL EARFCN, and scanner KPI `NB RSRP` (renamed to RSRP). This Idle export has no RSRQ or SINR.
- The Idle workbook produces the **final log**: `output/Rajshahi_merged.csv.gz`.
- `Data_active_session ID_Rajshahi.part1.rar` and `.part2.rar` unpack to Active Mode files `1.xlsx` and `2.xlsx`.
- The Active files produce `output/Rajshahi_active_merged.csv.gz`.

## Idle row counts

- Idle source files: 1
- Merged scanner detections: 285,966 samples

## Idle time and area

- Rajshahi_Idle.xlsx: 2026-07-19 14:30:37.604000 → 2026-10-09 10:58:07.103000; lon 88.16045–89.33070, lat 24.14428–25.15198

## Idle radio KPIs (merged)

- RSRP: n=285,937  min=-154.8  p5=-126.5  mean=-98.3  median=-98.5  p95=-69.6  max=-44.6
- RSRQ: n=0
- SINR: n=0 (blank SINR samples are skipped)

## Idle RSRP ranges (dBm)

- -95 to 0: 121,822 (42.6%)
- -110 to -95: 89,673 (31.4%)
- -115 to -110: 24,403 (8.5%)
- -120 to -115: 19,260 (6.7%)
- -150 to -120: 30,779 (10.8%)

## Idle bands (from DL EARFCN)

- B8 900 MHz (8): 84,472 (29.5%)
- B1 2100 MHz (1): 82,054 (28.7%)
- B3 1800 MHz (3): 76,940 (26.9%)
- B41 2500 MHz (41): 42,500 (14.9%)

- Unique Idle Cell Ids: 1,710

## Active Mode

- Active CSV files: 2
- Active samples: 372,174
- Time: 2026-07-19 14:30:34.623000 → 2026-10-09 11:01:08.101000
- Area: lon 88.14267–89.33070, lat 24.14418–25.15198
- Operator: Robi
- RSRP: n=372,174  min=-140.0  p5=-115.6  mean=-97.8  median=-98.4  p95=-77.4  max=-57.8
- RSRQ: n=372,174  min=-30.0  p5=-15.9  mean=-10.6  median=-10.0  p95=-6.6  max=9.2
- SINR: n=355,136  min=-20.0  p5=-3.2  mean=8.4  median=7.9  p95=21.3  max=31.1 (blank SINR samples are skipped)
- Unique Active Cell Ids: 1,669

## Active RSRP ranges (dBm)

- -95 to 0: 150,751 (40.5%)
- -110 to -95: 157,274 (42.3%)
- -115 to -110: 41,970 (11.3%)
- -120 to -115: 16,927 (4.5%)
- -150 to -120: 5,252 (1.4%)

## Active bands (from DL EARFCN)

- B3 1800 MHz (3): 233,683 (62.8%)
- B1 2100 MHz (1): 122,552 (32.9%)
- B41 2500 MHz (41): 8,435 (2.3%)
- B8 900 MHz (8): 7,504 (2.0%)

- Active layers present: L1800, L2100, L2600, L900

## Notes

- Idle campaign is **Scanner** (`NB RSRP`). This Rajshahi Idle export has no RSRQ or SINR. Coverage maps use the strongest RSRP per scanner sweep (~4 s / 40 m) so every band measured at a location competes for best server.
- Rajshahi Idle (`Rajshahi_Idle.xlsx`) runs 2026-07-19 14:30:37.604000 → 2026-10-09 10:58:07.103000.
- Active files `1.xlsx` and `2.xlsx` cover 2026-07-19 14:30:34.623000 → 2026-10-09 11:01:08.101000. Operator is Robi. Layers come from DL EARFCN: L900, L1800, L2100, and L2600 when those EARFCNs are present.

Plots are written to `output/plots/`.
