# UCS Satellite Database Data Audit

## Source and row count

- Workbook: `data/ucs_satellites.xlsx`
- Data sheet: `Sheet1`
- Satellite rows: **7,560**
- Row-count method: count rows with a non-empty `Name of Satellite, Alternate Names` cell. All 7,560 counted rows have a satellite name; there are no rows with another populated data cell but a missing satellite name.
- `Sheet2` and `Sheet3` contain no satellite records.

The audit used pandas with the openpyxl Excel engine. Missing counts below use pandas null values, and are calculated across the 7,560 satellite rows. Samples are the first five non-missing values in workbook order; dates are shown as `YYYY-MM-DD`.

## Required field names

| Requirement field | Exact raw workbook column name |
|---|---|
| Launch Mass (kg) | `Launch Mass (kg.)` |
| Class of Orbit | `Class of Orbit` |
| Type of Orbit | `Type of Orbit` |
| Users | `Users` |
| Purpose | `Purpose` |
| Launch Vehicle | `Launch Vehicle` |
| Launch Site | `Launch Site` |
| Operator/Owner | `Operator/Owner` |
| Country of Operator/Owner | `Country of Operator/Owner` |
| Date of Launch | `Date of Launch` |
| Satellite Name | `Name of Satellite, Alternate Names` |
| NORAD Number | `NORAD Number` |

In particular, the raw mass header includes a period after `kg` and does not exactly match the `Launch Mass (kg)` label in the requirements.

## Samples and missing values

| Exact raw column name | Sample values (first five non-missing) | Missing |
|---|---|---:|
| `Launch Mass (kg.)` | 22, 4, 4.5, 1, 6330 | 245 |
| `Class of Orbit` | LEO, LEO, LEO, LEO, GEO | 0 |
| `Type of Orbit` | Non-Polar Inclined, Sun-Synchronous, Sun-Synchronous, Sun-Synchronous, Sun-Synchronous | 651 |
| `Users` | Commercial, Commercial, Civil, Civil, Commercial | 0 |
| `Purpose` | Earth Observation, Earth Observation, Technology Development, Earth Observation, Communications | 0 |
| `Launch Vehicle` | PSLV, Falcon 9, PSLV, Soyuz-2.1a, Ariane 5 ECA | 0 |
| `Launch Site` | Satish Dhawan Space Centre, Cape Canaveral, Satish Dhawan Space Centre, Guiana Space Center, Guiana Space Center | 0 |
| `Operator/Owner` | Hera Systems, AAC Clyde Space, Aalto University, University of Aalborg, Asia Broadcast Satellite Ltd. | 0 |
| `Country of Operator/Owner` | USA, United Kingdom, Finland, Denmark, Multinational | 0 |
| `Date of Launch` | 2019-12-11, 2023-01-03, 2017-06-23, 2016-04-25, 2014-02-06 | 1 |
