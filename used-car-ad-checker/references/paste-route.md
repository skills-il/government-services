# Route C: the user looks up the plate and pastes the result

Use this when the agent can neither run the script nor fetch web pages. The user does the
lookups in their own browser and pastes what they see. No account or login is needed.

## Option 1: two gov.il lookup pages (friendliest)

Ask the user to open each page, type the plate into the search box, and paste the result row(s):

| Page | What it gives |
|---|---|
| https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_1 | km at the last test and the change flags (0 = no change, 1 = colour, tyre size or LPG) |
| https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_2 | the ownership timeline (date and ownership type per row) |

These pages do not cover the registry record itself, recalls, or the scrapped, inactive and
personal-import lists. For those, use Option 2 (datasets 1 and 4 to 11).

## Option 2: the raw API links (complete)

Give the user one link per dataset, with their plate already filled in, and ask them to open each
link and paste the whole page. The format is:

```
https://data.gov.il/api/3/action/datastore_search?resource_id=RESOURCE_ID&filters={"PLATE_FIELD":PLATE}
```

Resource ids and plate fields are in `datasets.md`. For datasets 6 and 7 the plate goes in as text in both forms, for example `{"mispar_rechev":["03602428","3602428"]}`. The page is plain JSON; the part that matters
is `"records": [...]`. `"records": []` means no record in that dataset.

## Building the profile from what was pasted

Map the pasted fields onto the profile in SKILL.md Step 2 and apply Step 4 unchanged. Any dataset
the user did not check goes into the report as "not checked", never as "no record".

For an agent that can run Python but has no network, write the pasted values into a JSON file with
the same keys the script's `fetch` command produces (`vehicle`, `history`, `ownership_timeline`,
`recalls`, `status`, `found_in`) and run `python3 scripts/check_car.py compare --profile FILE --ad AD_FILE`.
