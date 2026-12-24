# L3 REPORT FOR RAJSHAHI — v1

Robi vs Grameenphone parameter comparison from the Rajshahi Layer 3 messages.
Call setup time is the caller's SIP INVITE to 180 Ringing. Power stays first on the Comparison sheet.

## Versions

| Version | File | Contents |
| --- | --- | --- |
| v1 | `output/L3_REPORT_FOR_RAJSHAHI.xlsx` | Same Comparison / Differences / section sheets as Bogura L3 v11. |

238 parameters were audited. 238 are not the same dominant value.
The Summary sheet has the parameter-audit count and where Robi has scope.
Each band line repeats the value, then the bands and shares seen with that value.

## Where Robi has scope

- Grameenphone Layer 3 is not in the Rajshahi upload (13,059 Robi messages, 0 GP). Every comparison row is Robi only until GP Data Layer 3 is added.
- Robi s_NonIntraSearch: 7 → 14 dB (189 samples). GP not seen.
- Robi t300: ms1000 (189 samples). GP not seen.
- Robi antennaPortsCount: an2 (83 samples). GP not seen.
- Robi specialSubframePatterns: ssp7 (7 samples). GP not seen.
- Robi a3_Offset: 2 → 1 dB (355 samples). GP not seen.

## Sections

| Section | Parameters | Different | Robi only | GP only | Same |
| --- | ---: | ---: | ---: | ---: | ---: |
| Power | 28 | 0 | 28 | 0 | 0 |
| Mobility | 65 | 0 | 65 | 0 | 0 |
| Idle mode | 73 | 0 | 73 | 0 | 0 |
| Frame structure | 8 | 0 | 8 | 0 | 0 |
| Connected DRX | 6 | 0 | 6 | 0 | 0 |
| MAC | 5 | 0 | 5 | 0 | 0 |
| Scheduling request | 2 | 0 | 2 | 0 | 0 |
| Logical channel | 4 | 0 | 4 | 0 | 0 |
| RLC and PDCP | 11 | 0 | 11 | 0 | 0 |
| CQI and MIMO | 9 | 0 | 9 | 0 | 0 |
| Carrier Aggregation | 4 | 0 | 4 | 0 | 0 |
| RACH and PRACH | 3 | 0 | 3 | 0 | 0 |
| SRS | 10 | 0 | 10 | 0 | 0 |
| Security | 5 | 0 | 5 | 0 | 0 |
| RRC release | 3 | 0 | 3 | 0 | 0 |
| Others | 2 | 0 | 2 | 0 | 0 |

Open Comparison for the full list. Open VoLTE CST for setup time and VoLTE actions for what to change on Robi. Open Differences for every row that is not the same dominant value.
