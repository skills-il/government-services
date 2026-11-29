# Domain Coverage Checklist: used-car-ad-checker

Generated: 2026-11-30 from the Ministry of Transport datasets on data.gov.il (package and
datastore APIs) and the Ministry's gov.il pages for the history datasets and the recall service.
Written by the author during creation; the Expert review re-reads it.

## Must cover (core)
- [x] Registry lookup by plate (make, model, year, on road, test, licence validity, ownership type, chassis, colour, fuel, tyres): source data.gov.il `private-and-commercial-vehicles`. Why core: every comparison starts here.
- [x] Registry scope (private from 1996, commercial up to 3,500 kg from 1998), so "not found" is explained, not read as clean.
- [x] Km at last test against the ad's km (history file 1). Why core: the one odometer check open data allows.
- [x] Change flags (colour, tyre size, LPG) with the Ministry's own 0/1 definition (gov.il history 1 page).
- [x] Ownership timeline (history file 2) with its limits: from 2017, first row is the on-road date, previous-plate vehicles excluded, dealer rows.
- [x] Company, lease and rental history against a "private" claim (ownership type and origin field).
- [x] Open safety recalls and what they block (test, licence renewal, ownership transfer; Traffic Regulations 266(b)(c), 277(10); free repair at the importer).
- [x] Final cancellation (scrapped) in all three period files.
- [x] Inactive vehicles (no valid licence for 13 months back), both model-code files.
- [x] Personal import status.
- [x] Two-wheelers (motorcycle ads).
- [x] Licence validity against the ad's test claim, and an already expired licence.
- [x] Not found = not clean; a failed dataset = not checked.
- [x] No price, value, condition verdict or "worth buying" (vehicle appraisal is a certified profession).
- [x] Origin field (lease, rental, driving school, personal import) reported in Status whatever the ad says (added r2, expert C2).
- [x] Recall coverage limit: the plate list holds only recalls older than six months; newer ones via the make/model recall search or the importer (added r2, expert C1).
- [x] Dealer channel: private or dealer question; dealer's written contract and disclosure form under the Used Vehicle Sales Law 2008; non-owner seller treated as a dealer; total loss / safety damage disclosure in a dealer's ad per the 2023 CPA guidance; dealer as current owner against a "private" ad (added r2, expert C3).
- [x] Police stolen-vehicle check by plate; seller identity against the vehicle licence; no deposit before (added r2, expert M1, M2).
- [x] Text plate field in the two older final-cancellation files (added r2, judge).

## Should cover (advanced / edge cases)
- [x] Year claim that is the on-road year rather than the manufacture year.
- [x] Hybrid and plug-in claims the fuel field cannot settle.
- [x] Registry updates daily by 09:00, so a test from the last day or two may be missing.
- [x] Route without network (user pastes the lookups).

## Out of scope (explicit, with rationale)
- Liens and pledges: not in these datasets; `israeli-vehicle-manager` covers where to check them. The report always lists it as a question.
- Accident and insurance-claim history: not published as open data. The report says so on every accident-free claim.
- Stolen-vehicle status: not in these datasets; the report points to the police check by plate.
- Price, value, depreciation: vehicle appraiser's work. Refused.
- Test booking, licence renewal, ownership transfer procedure: `israeli-vehicle-manager`.
- Writing a sale listing: `yad2-second-hand-trader`.
- Heavy commercial and public vehicles (taxis): outside the datasets checked; the not-found message says so.

## Authoritative sources
- https://data.gov.il/api/3/action/package_show?id=private-and-commercial-vehicles
- https://data.gov.il/api/3/action/package_show?id=shinui_mivne
- https://data.gov.il/api/3/action/package_show?id=hagbalat_recall
- https://data.gov.il/api/3/action/package_show?id=reshev_bitul_sofi
- https://data.gov.il/api/3/action/package_show?id=personal_import_vehicles
- https://data.gov.il/api/3/action/package_show?id=rechev_le_pail_with_degem
- https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_1
- https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_2
- https://www.gov.il/he/service/recall-vehicle
