# Drive-test Log Analysis and Plot — Rajshahi

LTE **IDLE Mode scanner** and **Active Mode UE** logs from **Rajshahi** (Robi). The report follows the Drive Test rules in `AGENTS.md`. Counts, maps, and call findings come from the Rajshahi logs only.

## Download the published report

- [Rajshahi_DriveTest_Report_v1.01.xlsx](https://github.com/miles4482/Drive-test-Log-Analysis-and-Plot_Rajshahi/raw/cursor/rajshahi-drive-test-report/output/Rajshahi_DriveTest_Report_v1.01.xlsx)
- [Rajshahi_DriveTest_Summary_v1.01.pptx](https://github.com/miles4482/Drive-test-Log-Analysis-and-Plot_Rajshahi/raw/cursor/rajshahi-drive-test-report/output/Rajshahi_DriveTest_Summary_v1.01.pptx)
- [Rajshahi_DriveTest_Web_v1.01.zip](https://github.com/miles4482/Drive-test-Log-Analysis-and-Plot_Rajshahi/raw/cursor/rajshahi-drive-test-report/output/Rajshahi_DriveTest_Web_v1.01.zip)

Rajshahi Idle is `Rajshahi_Idle.xlsx`, 2026-07-19 to 2026-10-09. Active files `1.xlsx` and `2.xlsx` cover the same Rajshahi window.

Published counts from the Rajshahi logs: Idle RSRP poor segments 64, Active RSRP poor segments 68, Robi Drop/Fail 66, VoLTE/SRVCC CST of 5 s or more 58, CSFB CST over 8 s 3. Idle feeder findings: 43 two-sector swaps and 3 three-sector rotations.

## What these files are

| File(s) | Role | After extract |
| --- | --- | --- |
| `Rajshahi_Idle.part1.rar` + `Rajshahi_Idle.part2.rar` | IDLE Mode scanner export | `extracted/Rajshahi_Idle/Rajshahi_Idle.xlsx` |
| `Data_active_session ID_Rajshahi.part1.rar` + `.part2.rar` | Active Mode UE export | `extracted/Data_active_session ID_Rajshahi/1.xlsx` and `2.xlsx` → `output/Rajshahi_active_merged.csv.gz` |
| `System DUMP.xlsb` | Cell-level site dump | Sector name on the individual poor-segment maps |
| `Call Dropped and Failed_Rajshahi.xlsx` | Voice call list | Robi Dropped and Failed rows on **Call Drop_Fail RCA** |
| `volte dropped calls_layer3.rar` and `volte failed calls_layer3.rar` | Voice Layer 3 | Present for the uploaded dropped and failed sessions |
| `Call Setup Time_CST dial to alert_Rajshahi.xlsx` | Call setup time | **VoLTE CST ANALYSIS** and **CSFB CST Analysis** |

The Rajshahi Idle export has RSRP. It has no RSRQ or SINR columns. Idle RSRP is drawn. Idle RSRQ and SINR maps state that those columns are not in the Idle log.

The Rajshahi Active export has no Raw Session Id.

Data Layer 3 for the L3 parameter benchmark was not in this upload. The L3 parameter sheet and the matching PowerPoint slides say that.

## How to rebuild

Needs 7-Zip and the Python packages in `requirements.txt`.

```bash
pip install -r requirements.txt
python merge_and_analyze.py
python generate_excel_report.py
python analyze_volte_rca.py
python build_cst_rca.py
python build_csfb_rca.py
python publish_drop_fail.py
python publish_l3_volte.py
python publish_cst_analysis.py
python publish_csfb.py
python validate_xlsx_package.py output/Rajshahi_DriveTest_Report_v1.01.xlsx
python build_feeder.py
python build_web_map.py
python build_summary_ppt.py
```

Set `REUSE_PLOTS=1` to rebuild the workbook from the maps already in `output/plots`.

The report draws **Robi** only. Active Mode keeps rows whose operator is exactly **Robi** and whose Type is exactly **M-PCell**.

Poor is RSRP below −120 dBm, RSRQ at or below −20 dB, and SINR at or below 0 dB. Poor-segment counts are locked in `LOGIC_LOCK` after they are measured from the Rajshahi logs.
