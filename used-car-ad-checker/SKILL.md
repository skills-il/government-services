---
name: used-car-ad-checker
description: "Not a vehicle appraisal. Checks a used-car ad against Ministry of Transport open data by licence plate, then writes a mismatch report: each seller claim (year, km, yad / hand, colour, fuel, accident-free, private, test validity) next to the registry record and what the gap means for a buyer, plus open safety recalls, scrapped, inactive or personal-import status, questions for the seller and a checklist for the inspection garage (machon bdika). Use when the user pastes a Yad2, Facebook or WhatsApp car ad with a plate number and asks whether the ad matches the record, or says \"bdikat rechev lifnei kniya\" or \"check this car ad\". Catches km below the last test reading and company or lease history in a private ad. Gives no price, value or verdict on the car. Do NOT use for tests, renewals, ownership transfer or liens (use israeli-vehicle-manager) or for writing a listing to sell an item (use yad2-second-hand-trader)."
license: MIT
compatibility: "Route A runs scripts/check_car.py (Python 3 standard library, network to data.gov.il). Route B needs only a web-fetch tool. Route C needs no network: the user pastes what the gov.il lookup pages show."
---

# Used Car Ad Checker

## Legal notice

This is a free information tool operated by an AI model. It reads the licence plate the user gives, retrieves the records the Ministry of Transport publishes as open data on data.gov.il, and sets them next to the claims in a seller's ad. All of its output is produced automatically, with no involvement, review or approval by a vehicle appraiser, a licensed inspection garage or a lawyer. The output is not a vehicle appraisal and not a professional opinion on the vehicle, its condition or its value; it is a comparison of published registry fields with the text of an ad, and nothing more. It does not inspect the vehicle, does not see accident, insurance-claim or service history, does not search for liens or pledges, and relies on public data that can be incomplete or out of date. An AI model may err, omit data, or present a wrong conclusion. Do not rely on the output as evidence and do not submit it to an authority or a court. This tool is not a substitute for advice that takes into account the particular data and needs of each person; before paying, signing or transferring ownership, have the vehicle inspected and consult the appropriate licensed professional. Any use of the output is the user's sole responsibility.

## Problem

A used-car ad is the seller's own description, and the claims that move the price (year, km, "hand", "private, not lease", "no accidents") are rarely checked against the Ministry of Transport records that are free and public. Buyers find out at the inspection garage, or after the transfer, that the car had more owners on record than the ad said, came out of a company fleet, or shows fewer km than were recorded at its last test. This skill pulls the records for the plate and writes the gaps down before the buyer travels to see the car.

## What you need from the user

1. **The licence plate** (digits; dashes are fine). If the ad has no plate, ask the seller for it before anything else. Without a plate there is nothing to check.
2. **The ad text**, pasted as is (Yad2, Facebook Marketplace, a WhatsApp message). Screenshots: transcribe the text first.
3. Optional: the date the ad was published (test-validity claims like "test for a year" are relative to it).

Never ask for the seller's name or ID number. The open data holds no personal details and the skill does not need them.

## Instructions

### Step 1: Pick the route

| The agent can... | Route |
|---|---|
| run Python with network access (Claude Code, Cursor, Codex, Gemini CLI and similar) | **A**: run the script |
| fetch web pages but not run code (Claude.ai, ChatGPT with browsing) | **B**: fetch the API URLs one at a time |
| neither, or run scripts with no network (Gemini), or the fetch fails | **C**: the user pastes the lookup results; with Python available, run `compare` offline on them |

All three routes end in the same report (Step 5). The script implements the rules in Step 4 exactly; Routes B and C apply the same table by hand.

**Route A:**
```bash
python3 scripts/check_car.py check PLATE --ad ad.txt --save-profile profile.json
# or in two steps, so the profile can be reused:
python3 scripts/check_car.py fetch PLATE --out profile.json
python3 scripts/check_car.py compare --profile profile.json --ad ad.txt
```
Replace PLATE with the digits from the ad. The script makes one call per dataset, serially, with a pause between calls. Never loop it over many plates.

**Route B:** for each dataset in `references/datasets.md`, fetch this URL one at a time, in the order listed:
```
https://data.gov.il/api/3/action/datastore_search?resource_id=RESOURCE_ID&filters={"PLATE_FIELD":PLATE}
```
The plate field is `mispar_rechev` everywhere except the recall dataset, where it is uppercase `MISPAR_RECHEV`. In the two older final-cancellation files (2010-2016 and 2000-2009) the plate is stored as TEXT padded to 8 digits, so send both forms there, for example `{"mispar_rechev":["03602428","3602428"]}`; a number silently matches nothing. Read `result.records`; an empty list means "no record in that dataset", not an error.

**Route C:** ask the user to search the plate on the Ministry's gov.il lookup pages listed in `references/paste-route.md` and paste what each shows. Build the profile from what they paste. Any page they could not open is "not checked", never "clean".

### Step 2: Build one vehicle profile

Merge the records into one profile (field meanings in `references/datasets.md`):

- **Registry** (`053cea08...`): make, model, trim, manufacture year (`shnat_yitzur`), on-road month (`moed_aliya_lakvish`), last test (`mivchan_acharon_dt`), licence valid until (`tokef_dt`), current ownership type (`baalut`), chassis number (`misgeret`), colour, fuel, tyre sizes. It covers active private vehicles from manufacture year 1996 and active commercial vehicles up to 3,500 kg from 1998. A plate outside that scope may still be in the personal-import or two-wheeler dataset.
- **History file 1** (`56063a99...`): km at the last test (`kilometer_test_aharon`), engine number, and four change flags. The Ministry defines them: 0 = no change, 1 = a change in colour or tyre size, or LPG added. `shinui_mivne_ind` is the umbrella flag; `gapam_ind` (LPG), `shnui_zeva_ind` (colour) and `shinui_zmig_ind` (tyre size) say which. Also the origin field `mkoriut_nm`, blank for most cars. Values include `החכר` (lease), `השכרה` (rental), a driving-school value published as `ביס לנהיגה"`, and `יבוא אישי-משומש` (personal import). Report a non-blank origin in the Status block whatever the ad says. Lease, rental and driving school are fleet use; personal import is not. A km value of 0 means "no reading", not zero km.
- **History file 2** (`bb2355dc...`): the ownership timeline, one row per ownership with a date (`baalut_dt`, published as YYYYMM) and type (`baalut`: `פרטי` private, `סוחר` dealer, `חברה` company, `החכר` lease). Some rows repeat exactly (same date, same type): count them once. The Ministry titles it "number of previous ownerships and ownership type". The first row is the on-road date. It excludes vehicles that had a previous plate number.
- Both history files cover **active private vehicles from 2017**. An older car has no history rows, and that is expected, not suspicious.
- **Status datasets:** recalls not performed, scrapped in final cancellation (three resources, by period), inactive (no valid licence for 13 months back, not stolen, not finally cancelled), personal import, two-wheelers.

**Check before moving on:** if the plate appears in **no** dataset, the report says "not found in the datasets checked" and asks for a photo of the vehicle licence. It NEVER says the car is clean. If any dataset could not be read, list it as "not checked".

### Step 3: Read the ad's claims

Extract only what the ad actually states. Common forms:

| Claim | How ads say it |
|---|---|
| Year | "2019", "שנת 2019", "מודל 2019". A year next to "טסט עד" is a test date, not the car's year |
| Km | "85,000 ק"מ", "85 אלף ק"מ", "קילומטראז' 85000" |
| Hand | "יד 2", "יד שנייה", "יד ראשונה" |
| Colour | "לבנה", "כסופה", "שחור" |
| Fuel | בנזין, דיזל/סולר, היברידי, חשמלי, גז |
| Accident-free | "ללא תאונות", "לא עבר תאונה", "בלי תאונות" |
| Private | "פרטי", "מפרטי", "לא ליסינג", "לא השכרה" |
| Test | "טסט עד 3/2027", "טסט לשנה", "טסט ל-8 חודשים" |

If a claim is ambiguous (the year could be the on-road year), say so in the report instead of guessing. Traps in real ads: "ביד2" is the site, not a hand; "16 ק"מ לליטר", "200 קמ"ש", an EV's range, a warranty limit ("אחריות עד 150,000 ק"מ") and a yearly average are not the odometer; "מילוי גז למזגן" is not LPG; "חניה פרטית" is not a private-owner claim; "בלם יד חשמלי" or "מושב חשמלי" is equipment, not the fuel; "ריפוד שחור" is the interior, not the colour; "רכב פרטי" is the vehicle class, not a claim about previous owners; a service or purchase year is not the car's year.

### Step 4: Compare, claim by claim

| Claim | Rule | Result |
|---|---|---|
| Year | Equal to `shnat_yitzur` | MATCH |
| | Equal to the on-road year only | CHECK: the ad uses the on-road year; ask which one the price assumes |
| | "מודל" one year above the manufacture year | CHECK: ask whether it is a model year |
| | Neither | MISMATCH |
| Km | Ad km **lower** than `kilometer_test_aharon` | MISMATCH: fewer km than at the last annual test. Ask why (a typo in the ad, a recording error at the test, a replaced instrument cluster, or a rolled-back odometer). Never state which one it is |
| | Ad km at or above it | MATCH (consistent, not proof) |
| | Reading is 0 or missing | NOT IN DATA |
| Hand | Count ownership rows (exact duplicates once), and rows that are not dealer (`סוחר`) | Report both numbers and the first row's date |
| | Non-dealer rows more than the ad's hand | MISMATCH: ask the seller to explain |
| | Otherwise | CHECK: "not contradicted"; it is never an official hand count |
| | No timeline (car older than 2017, or not found) | NOT IN DATA: unverifiable from open data |
| Colour | Ad colour inside the registered colour | MATCH, or CHECK when the colour-change flag is 1 |
| | Different | MISMATCH, and note the colour-change flag |
| Fuel | Petrol, diesel, LPG: compare to `sug_delek_nm` | MATCH / MISMATCH; CHECK when the registry has a combined value such as `חשמל/בנזין` |
| | Hybrid or plug-in | MATCH against a combined value (it cannot tell a plug-in from a hybrid); CHECK against a single fuel |
| | Fully electric | MATCH only against `חשמל`; MISMATCH against a combined value |
| LPG | `gapam_ind` = 1 | CHECK: ask for the installation papers |
| Accident-free | Always | NOT IN DATA: open data holds no accident or insurance-claim history |
| Private | Any ownership row of type company (`חברה`) or lease (`החכר`), or a fleet origin (lease, rental, driving school) | MISMATCH |
| | Current owner is a dealer (`סוחר`) | MISMATCH: ask whether the buyer is dealing with a dealer |
| | Current owner is another non-private type (for example `חברה`) | MISMATCH: ask who owns the car today |
| | No history and no timeline (car older than 2017) | NOT IN DATA: past fleet use cannot be checked |
| | Current ownership `פרטי` and no fleet rows | MATCH |
| | The seller disclosed ex-lease or ex-rental | Compare with the records; never flag an honest disclosure |
| Test | Ad date later than `tokef_dt` | MISMATCH: ask for the current licence (the registry updates daily by 09:00, so a test from the last day or two may be missing) |
| | Otherwise | MATCH |
| Licence | `tokef_dt` before today (compare the full date) | MISMATCH: the licence has expired; driving without a valid licence is an offence, so no test drive until it is renewed |

**Status findings outrank every claim.** Put them first:

- **Open recall:** list each one (type, system, description, opening date). Per the Ministry, a recall not done within 6 months of the importer's notice can block the annual test, licence renewal and ownership transfer (Traffic Regulations 266(b)(c) and 277(10)); the repair is free at the importer's authorised garage, and the importer removes the restriction. Tell the buyer to make completion of the recall a condition of the sale.
- **No recall listed:** say "no unperformed recall older than six months". The dataset only lists recalls more than half a year past the importer's letter, so a newer one is invisible here. Point the buyer to the Ministry's recall search, which works by make and model, or to the importer with the chassis number.
- **Origin** (non-blank `mkoriut_nm`) and **dealer as current owner**: always listed, whatever the ad claims.
- **No vehicle record:** the plate appears only in the recall list (or nowhere). Make, year, test and ownership cannot be compared; ask for the vehicle licence.
- **Scrapped (final cancellation):** the plate is listed as off the road. Ask whether this is the same car before anything else.
- **Inactive:** no valid licence for 13 months back.
- **Personal import:** ask for the import documents; the registry fields are thinner.

### Step 5: Write the report

Use this order, in the user's language:

1. One line: what was checked (plate, datasets, date) and the reminder that this is a comparison of records with an ad, not an appraisal.
2. **Status** (Step 4 status findings). With nothing found, say "no scrapped, inactive or personal-import record, and no unperformed recall older than six months, in the datasets checked", never a bare "no recall".
3. **Ad claim vs record** table: Topic | Ad says | Record says | What it means for a buyer | Result (MATCH / MISMATCH / CHECK / NOT IN DATA).
4. **Ownership timeline** when there is one, with its coverage caveat.
5. **Questions to ask the seller**, driven by the MISMATCH and CHECK rows and the Status block, plus the ones that always apply: private seller or dealer; total loss (אובדן להלכה), safety damage (נזק בטיחותי) or any other accident or insurance claim; liens or pledges; the original vehicle licence, service invoices and last test report; permission to take the car to an inspection garage of the buyer's choice.
6. **Before you pay**:
   - Check the plate in the Israel Police service that shows whether a vehicle was reported stolen (by plate). It only reflects reports to the police.
   - In person, check that the owner on the vehicle licence is the person selling, and that the plate and chassis number on it match the car. Do not pay a deposit before that.
   - **Buying from a dealer** (עוסק ברכב): under the Used Vehicle Sales Law (Right to Information and Fair Disclosure), 2008, the dealer may not complete the sale without a written contract and a separate disclosure form, signed and handed over no later than the signing and separately from the contract, that lists among other things the number of previous owners (and a leasing company among them, if known), damage known to the dealer, and the km. For a dealer sale, that form is where the number of previous owners is stated in writing. A seller who is not the registered owner is treated as a dealer for these duties unless they prove otherwise; selling a first-degree relative's car is the exception. The Consumer Protection Authority's 2023 guidance adds that a dealer must disclose already in the AD that a car is a total loss or suffered safety damage. State these duties as general information only: do not decide whether this seller is legally a dealer, whether a contract or form they show complies, or what rights or remedies the buyer has; for that, refer the buyer to a lawyer or the Consumer Protection Authority.
7. **Bring to the inspection garage**: chassis number and engine number to match, tyre sizes from the registry, the km at the last test, the paint if the colour flag is 1, the LPG system if flagged, the high-voltage battery for a hybrid or electric car, a computer diagnostic, the chassis and structure for signs of a major repair, each open recall.
8. **Not in open data**: accidents and insurance claims, total-loss or safety-damage status, liens and pledges, stolen status, recalls opened in the last six months, service history, value.

**Never** give a price, a value, a "worth buying" opinion, or a verdict on the car's condition. If the user asks, say that this needs a licensed vehicle appraiser (certified by the Ministry of Transport) or the inspection garage, and keep the report to records against claims.

## Output

```
# Ad vs registry: plate XX-XXX-XX
Checked: registry, history 1-2, recalls, scrapped, inactive, personal import, two-wheelers | 2026-11-30
Not a vehicle appraisal: records against the ad's claims only.

## Status
- No scrapped, inactive or personal-import record. No unperformed recall older than six months (newer ones: check the make and model in the Ministry recall search).

## Ad claim vs record
| Topic | Ad says | Record says | What it means for a buyer | Result |
|---|---|---|---|---|
| Km | 95,000 | 118,400 at last test (2025-12) | fewer km than at the last annual test | MISMATCH |
| Hand | 2 | 6 ownership records (5 not dealer), first 2018-03, company | more owners on record than the ad says | MISMATCH |
| Private | private | first owner: company | company ownership in a "private" ad | MISMATCH |
| Accident-free | no accidents | not in open data | only the garage and insurer can speak to it | NOT IN DATA |

## Questions to ask the seller
## Bring to the inspection garage
## Not in open data
```

## Examples

### Example 1: Private ad with a company first owner and low km (illustrative figures)
User says: "מצאתי ביד2 מאזדה 3 שנת 2018, יד 2 מפרטי, 95 אלף ק"מ, ללא תאונות. מספר רישוי XX-XXX-XX. תבדוק לי."
Actions:
1. Route A: `check` with the plate and the pasted ad.
2. Km at the last test is above 95,000: MISMATCH. The timeline shows a company first owner and five non-dealer records: two MISMATCH rows.
3. Report with the three mismatches first, the accident-free claim as NOT IN DATA, and questions about the odometer and the fleet history.
Result: the buyer calls the seller with three specific questions before driving out.

### Example 2: Plate not found
User says: "Check this ad, plate XX-XXX-XX, 2008 Mazda, hand 1."
Actions: all datasets return no record. The report says "not found in the datasets checked", lists possible reasons (typo, a vehicle outside the registry's scope) and asks for a photo of the vehicle licence. It does not say the car is fine.

### Example 3: Open recall
The plate has an unperformed airbag recall. The report opens with it, explains that it blocks licence renewal and ownership transfer until done, and adds "complete the recall at the importer before the transfer" to the questions.

## Recommended MCP Servers

| MCP Server | What it adds | Link |
|---|---|---|
| israel-vehicles | Plate lookups and test status on the same Ministry of Transport registry, from an MCP-capable agent | https://agentskills.co.il/he/mcp/israel-vehicles |

The MCP covers the registry only. The history, ownership, recall and status datasets in this skill still need Route A, B or C.

## Reference Links

| Source | URL | What to Check |
|---|---|---|
| Registry dataset (gov.il) | https://www.gov.il/he/Departments/DynamicCollectors/private-and-commercial-vehicles | Scope of the main registry |
| History 1: km and change flags | https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_1 | Meaning of the 0/1 flags |
| History 2: ownerships | https://www.gov.il/he/departments/dynamiccollectors/private_vehicle_history_2 | Ownership timeline and coverage |
| Safety recall service | https://www.gov.il/he/service/recall-vehicle | What an open recall blocks |
| data.gov.il datastore API | https://data.gov.il/api/3/action/package_show?id=hagbalat_recall | Dataset descriptions and remarks |
| Vehicle appraiser certification | https://www.gov.il/he/service/car-appraiser-request | Who may appraise a vehicle |
| Stolen-vehicle check (Israel Police) | https://www.gov.il/he/service/licence_plate_stolen_vehicle_identification | Check by plate |
| Used Vehicle Sales Law, 2008 (Reshumot) | https://fs.knesset.gov.il/17/law/17_lsr_300688.pdf | Dealer's written contract and disclosure form |
| Consumer Protection Authority guidance, 2023 | https://www.gov.il/BlobFolder/dynamiccollectorresultitem/cfta_giluidaat/he/%D7%92%D7%99%D7%9C%D7%95%D7%99%20%D7%93%D7%A2%D7%AA%20-%20%D7%90%D7%95%D7%91%D7%93%D7%9F%20%D7%9C%D7%94%D7%9C%D7%9B%D7%94%20%D7%95%D7%A0%D7%96%D7%A7%20%D7%91%D7%98%D7%99%D7%97%D7%95%D7%AA%D7%99%20-%20%D7%9C%D7%94%D7%A2%D7%9C%D7%90%D7%94%20%D7%9E%D7%A2%D7%95%D7%93%D7%9B%D7%9F.pdf | Total loss and safety damage must be disclosed in a dealer's ad |

## Bundled Resources

- `scripts/check_car.py`: fetch, compare and check commands (standard library only).
- `references/datasets.md`: every resource id, its plate field and the fields this skill reads.
- `references/paste-route.md`: Route C, what to ask the user to paste.
- `references/domain-checklist.md`: coverage checklist for future updates.

## Gotchas

- **Two history files, not one.** Km and change flags are in file 1; the ownership timeline is in file 2. Agents that query only the registry miss both.
- **Not found is not clean.** An empty result across all datasets usually means a typo or a vehicle outside the registry's scope. Never report it as a car with no problems.
- **The ownership count is not the "yad".** Dealer rows, a timeline that begins in 2017, and cars with a previous plate number all make the count differ from what sellers call "hand". Report the records and ask; never certify a hand.
- **A colour-change flag does not mean an accident.** The flags record a colour change, a tyre-size change or LPG. Say what the flag says and send the paint to the garage; do not infer a crash.
- **Km at the last test is a floor, not a reading.** Higher km in the ad is expected. Only lower km is a finding.
- **"No recall" is only "no recall older than six months".** The plate-level recall list starts six months after the importer's letter.
- **The origin field speaks even when the ad is silent.** A driving-school or rental car whose ad never says "private" still gets its origin in the Status block.
- **No price, ever.** Even when the user insists. Value is a vehicle appraiser's job.

## Troubleshooting

### `CERTIFICATE_VERIFY_FAILED` when running the script
Cause: some Python installs ship without a CA bundle. The script then tries the operating system's own CA bundle. If that also fails, run Python's own certificate installer or use Route B. Verified on a macOS python.org install; on other systems the cause is inferred.

### Every dataset returns zero records
Cause: usually a mistyped plate, or a vehicle outside the datasets this skill checks (for example a taxi, a heavy vehicle, or a commercial vehicle over 3,500 kg). Re-read the plate from the vehicle licence. It is not the API: the same call with a known plate returns records.

### One dataset errors, the rest work
Cause: a transient error from data.gov.il on that resource. The report lists it as "not checked". Re-run later; do not report the car as absent from that dataset.
