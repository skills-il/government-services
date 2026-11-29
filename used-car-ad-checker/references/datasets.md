# Ministry of Transport datasets used by this skill

All are published by the Ministry of Transport on data.gov.il and queried with CKAN
`datastore_search`:

```
https://data.gov.il/api/3/action/datastore_search?resource_id=RESOURCE_ID&filters={"PLATE_FIELD":PLATE}
```

`PLATE` is the plate as a number, digits only, EXCEPT in datasets 6 and 7, where the plate field is
TEXT padded to 8 digits: send both forms as a list, for example `{"mispar_rechev":["03602428","3602428"]}`.
A number sent to those two files matches nothing and returns no error. Query one dataset at a time,
in the order below, with a pause between calls. An empty `result.records` list means "no record in this dataset".

| # | Dataset (data.gov.il name) | Resource id | Plate field | What this skill reads |
|---|---|---|---|---|
| 1 | Registry: private and commercial vehicles (`private-and-commercial-vehicles`) | `053cea08-09bc-40ec-8f7a-156f0677aff3` | `mispar_rechev` | make, model, year, on road, last test, licence validity, ownership type, chassis, colour, fuel, tyres |
| 2 | Private vehicle history, file 1 (`shinui_mivne`) | `56063a99-8a3e-4ff4-912e-5966c0279bad` | `mispar_rechev` | km at last test, engine number, change flags, origin |
| 3 | Private vehicle history, file 2 (`shinui_mivne`) | `bb2355dc-9ec7-4f06-9c3f-3344672171da` | `mispar_rechev` | ownership timeline |
| 4 | Vehicles that did not perform a recall (`hagbalat_recall`) | `36bf1404-0be4-49d2-82dc-2f1ead4a8b93` | `MISPAR_RECHEV` | open recalls |
| 5 | Off the road, final cancellation (`reshev_bitul_sofi`), current file | `851ecab1-0622-4dbe-a6c7-f950cf82abf9` | `mispar_rechev` | cancellation date |
| 6 | Same, 2010-2016 file | `4e6b9724-4c1e-43f0-909a-154d4cc4e046` | `mispar_rechev` (text, 8 digits) | cancellation date |
| 7 | Same, 2000-2009 file | `ec8cbc34-72e1-4b69-9c48-22821ba0bd6c` | `mispar_rechev` (text, 8 digits) | cancellation date |
| 8 | Personal import vehicles (`personal_import_vehicles`) | `03adc637-b6fe-402b-9937-7c3d3afc9140` | `mispar_rechev` | import type, technical fields |
| 9 | Inactive vehicles with model code (`rechev_le_pail_with_degem`) | `f6efe89a-fb3d-43a4-bb61-9bf12a9b9099` | `mispar_rechev` | inactive status |
| 10 | Inactive vehicles without model code (`rechev_le_pail_without-degem`) | `6f6acd03-f351-4a8f-8ecf-df792f4f573a` | `mispar_rechev` | inactive status |
| 11 | Two-wheeled vehicles (`motorcycle`) | `bf9df4e2-d90d-4c0a-a400-19e15af8e95f` | `mispar_rechev` | profile for motorcycles |

The registry has a second resource (`0866573c-40cd-4ca8-91d2-9dd2d7a492e5`, "continuation") that
adds only codes such as tyre load and speed codes. This skill does not need it.

## What each dataset is, in the publisher's words

- **Registry.** Active private vehicles from manufacture year 1996 and active commercial vehicles up
  to 3,500 kg from manufacture year 1998. Updated daily by 09:00.
- **History (both files).** Active private vehicles from 2017. File 1: plate, engine number, km at
  the last test, and the change indicators for LPG, colour and tyre. File 2: plates, ownership dates
  and ownership type; vehicles that had a previous plate number are not in it.
- **Recalls.** Every vehicle for which more than half a year has passed since the importer's recall
  letter without the repair being done. The dataset remark: such vehicles cannot renew the licence
  or transfer ownership.
- **Final cancellation.** Vehicles that went off the road from 2010 in final-cancellation status
  (plus a separate 2000-2009 file).
- **Inactive.** Vehicles with no valid licence for 13 months back, not stolen and not finally
  cancelled. Updated daily.
- **Personal import.** Active vehicles in personal import, with import type (used or new).
- **Two-wheelers.** Active two-wheeled vehicles (motorcycles).

## Field meanings this skill relies on

| Field | Dataset | Meaning | Source of the meaning |
|---|---|---|---|
| `shnat_yitzur` | registry | manufacture year | field name; publisher's notes ("שנת יצור") |
| `moed_aliya_lakvish` | registry | on-road date, published as `YYYY-M` | field name; personal-import notes list "מועד עליה לכביש" |
| `mivchan_acharon_dt` | registry | date of last annual test | field name; personal-import notes list "תאריך טסט אחרון" |
| `tokef_dt` | registry | licence valid until | field name; personal-import notes list "תוקף רישוי" |
| `baalut` | registry, file 2 | ownership type: values seen include `פרטי`, `חברה`, `סוחר`, `החכר` | observed values |
| `misgeret` | registry | chassis number | field name; scrapped notes list "מספר שילדה" |
| `kilometer_test_aharon` | file 1 | km recorded at the last test; 0 means no reading | publisher's notes ("נסועה במועד טסט אחרון") |
| `shinui_mivne_ind`, `gapam_ind`, `shnui_zeva_ind`, `shinui_zmig_ind` | file 1 | 0 = no change; 1 = a change in colour or tyre size, or LPG added | gov.il page for file 1 |
| `mkoriut_nm` | file 1 | origin; values seen include `החכר`, `השכרה`, `ביס לנהיגה"` (driving school, published with the quote misplaced), `יבוא אישי-משומש`; blank for most | observed values |
| `sug_delek_nm` | registry | fuel; besides single fuels it has a combined value `חשמל/בנזין` | observed values |
| `baalut_dt` | file 2 | ownership date, published as `YYYYMM`; the gov.il page describes it by quarter | gov.il page for file 2 |
| `SUG_RECALL`, `SUG_TAKALA`, `TEUR_TAKALA`, `TAARICH_PTICHA` | recalls | recall type, system, description, opening date | field names and values |
| `bitul_dt` | final cancellation | cancellation date | publisher's notes ("תאריך ביטול") |

Where a meaning comes from observed values only, report the raw value and do not add an
interpretation the publisher did not make.
