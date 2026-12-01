# How to make the corrections (the normalized input)

This guide covers step 3 of the steps in `mapper tool/README.md`.

`python run.py prepare` copies your two exports into `normalized input/` and adds two things:
- **yellow columns**, whose header ends in `normalized`, each right after the column it corrects
  (35 in the BMR workbook, 30 in the SFC workbook);
- a **Locations** sheet in the BMR workbook.

You make your corrections there and nowhere else. The two empty workbooks in this folder
(`bmr_v2025_work_template.xlsx`, `sfc_work_template.xlsx`) show the exact layout. Hovering over a
yellow header shows what to write in that column.

## The rules

- **Change only the yellow columns and the Locations sheet.** Leave the lab's original answers as
  they are, unless you are correcting an extraction mistake.
- **Never add, rename, move or delete a column or a sheet, and never type a formula.** The tool
  refuses the file and names the cell.
- **A blank yellow cell means "the original is fine".** You don't need to retype good answers.
- **Rows:** to split one entry into two, copy its row, keep the form number, and give the copy the
  next free `row_index`. Sorting a sheet is harmless.
- **Some yellow columns accept only certain values** (the tables below say which). Anything else is
  refused with its cell.

## What to write

- **Yes/No columns:** fill them when the lab's answer is not a plain Yes or No. For example, "No, all
  cultures are inactivated first" → `No`. Write `Yes`, `No` or `N/A`. The tool reads a plain Yes, No,
  Y, N or N/A in the original by itself.
- **Agent names (BMR 2B and 2C tables):** the tool matches the rows of the 2B tables (Q2, Q4.a, Q7.a,
  Q8), and of the 2C tables (Q2, Q4.a), by agent name. Write the same name for the same agent in
  every table where it appears. For example, `Escherichia coli` for "E. coli K-12 strain MG1655 (lab
  stock)". Two different agents of one form must not share a name. The
  2B Q2 name is the agent name sent to On Site.
- **Species, routes, facilities and toxin names (SFC):** write On Site's wording, e.g. `Mouse`,
  `Intravenous injection`, `VGER`, `Tetrodotoxin (TTX)`.
- **Device type (BMR S3 Q2):** one or more of `Freezers`, `Refrigerators`, `Cold Rooms`, `Dewars`,
  separated by commas. Leave it blank for any other device: it is sent as "Other", with the lab's
  description.
- **Space assignment (BMR S3 Q1):** `Assigned to PI Only` or `Shared`, when the lab's wording is not
  clear.
- **Sharps boxes (SFC):** `X` when the box is ticked.
- **BSC answers (SFC containment tables):** on the "Will you be using a BSC?" row only, `Yes` or `No`.
  An answer that differs by room may stay as the lab wrote it (e.g. "Yes for 7144A; No for 7100B").
- **Protocol numbers (SFC):** the number only, e.g. `M2000052`. Separate several with commas.

Leave these three yellow columns blank, because nothing reads them:
- `s2b_q3 c2 normalized` and `s2c_q6 c2 normalized` (section 6 is always sent empty);
- `s2_q13 c1 normalized` (On Site has no question for it).

## All yellow columns

### BMR 2025 workbook (`bmr_v2025_work.xlsx`)

| Sheet | Column to fill | Printed question | Write |
|---|---|---|---|
| `master` | `s1_q15 normalized` | §1 Q3: Based on this definition, do your research activities involve th… | Yes or No |
| `master` | `s1_q16 normalized` | §1 Q4: Based on this definition, do your research activities involve th… | Yes or No |
| `master` | `s2a1_q2 normalized` | §2A1 Q2: Is your only use of recombinant and synthetic nucleic acids rest… | Yes or No |
| `master` | `s2a1_q15 normalized` | §2A1 Q14: Aside from live animal research related activities on an IACUC p… | Yes or No |
| `master` | `s2b_q4 normalized` | §2B Q4: Will your lab be generating liquid cultures of any agents listed… | Yes or No |
| `master` | `s2c_q4 normalized` | §2C Q4: Will any biological toxins requiring a toxin safety plan be subm… | Yes or No |
| `master` | `s2d_q2 normalized` | §2D Q2: Is your use of the human-derived materials described in #1 limit… | Yes or No |
| `master` | `s2d_q3 normalized` | §2D Q3: Are any of the human-derived materials described in #1 obtained … | Yes or No |
| `master` | `s2d_q4 normalized` | §2D Q4: Are you using viable/unfixed human-derived materials (other than… | Yes or No |
| `master` | `s2d_q6 normalized` | §2D Q5: Are you using sharp devices (i.e., needles, blades) for any proc… | Yes or No |
| `master` | `s2d_q8 normalized` | §2D Q6: Are you using human cells for activities that do NOT involve int… | Yes or No |
| `master` | `s2d_q10 normalized` | §2D Q7: Will any viable human-derived materials be submitted or taken to… | Yes or No |
| `master` | `s2e_q3 normalized` | §2E Q3: Will any sharp devices (i.e., needles, blades) be required for b… | Yes or No |
| `master` | `s2e_q5 normalized` | §2E Q4: Will any viable macaque-derived materials be submitted or taken … | Yes or No |
| `master` | `s3_q3 normalized` | §3 Q3: Do you have any biological materials in long term storage that a… | Yes or No |
| `master` | `s3_q6 normalized` | §3 Q5: Will your lab be shipping any biological materials? (YES/NO) | Yes or No |
| `s2a1_q5` | `c2 normalized` | §2A1 Q5 table, column 2: Representative of gene family or group? (Y/N) | Yes or No |
| `s2a1_q14` | `c2 normalized` | §2A1 Q13 table, column 2: YES/NO | Yes or No |
| `s2b_q2` | `c1 normalized` | §2B Q2 table, column 1: Genus/species and strain if applicable | the agent's name, identical in every table it appears in |
| `s2b_q3` | `c2 normalized` | §2B Q3 table, column 2: YES or NO | leave blank (not read) |
| `s2b_q5` | `c1 normalized` | §2B Q4.a table, column 1: Agent to be cultured | the agent's name, identical in every table it appears in |
| `s2b_q5` | `c4 normalized` | §2B Q4.a table, column 4: Will glass vessels be used for culturing steps? | Yes or No |
| `s2b_q6` | `c2 normalized` | §2B Q5 table, column 2: Yes/No | Yes or No |
| `s2b_q9` | `c1 normalized` | §2B Q7.a table, column 1: Agent/Biomaterial Format | the agent's name, identical in every table it appears in |
| `s2b_q10` | `c1 normalized` | §2B Q8 table, column 1: Agent | the agent's name, identical in every table it appears in |
| `s2c_q2` | `c1 normalized` | §2C Q2 table, column 1: Toxin Name and source organism | the toxin's name, identical in both 2C tables |
| `s2c_q5` | `c1 normalized` | §2C Q4.a table, column 1: Biotoxin & concentration | the toxin's name, identical in both 2C tables |
| `s2c_q6` | `c2 normalized` | §2C Q5 table, column 2: YES or NO | leave blank (not read) |
| `s2d_q7` | `c4 normalized` | §2D Q5.a table, column 4: Is this a safety engineered sharp? (YES/NO) If NO, see note belo… | Yes or No |
| `s2d_q9` | `c3 normalized` | §2D Q6.a table, column 3: Are the cells genetically modified? (Y/N) | Yes or No |
| `s2d_q9` | `c6 normalized` | §2D Q6.a table, column 6: Administered on an IACUC protocol? (Y/N) | Yes or No |
| `s3_q1` | `c2 normalized` | §3 Q1 table, column 2: Space Assignment(assigned to PI only, departmental resource, sha… | Assigned to PI Only / Shared |
| `s3_q2` | `c1 normalized` | §3 Q2 table, column 1: Storage Device Description | Freezers / Refrigerators / Cold Rooms / Dewars (blank = Other) |
| `s3_q2` | `c3 normalized` | §3 Q2 table, column 3: Is storage device, lab or room where device is located locked? (… | Yes or No |
| `s3_q2` | `c6 normalized` | §3 Q2 table, column 6: Inventory of materials available? (Y/N) | Yes or No |

### SFC workbook (`sfc_work.xlsx`)

| Sheet | Column to fill | Printed question | Write |
|---|---|---|---|
| `master` | `s1_q2 normalized` | form S1 : Species: | On Site species (Mouse, Zebrafish, ...) |
| `master` | `s1_q8 normalized` | form S1 Q1: Does your model employ the use of animals that would require mod… | Yes or No |
| `master` | `s1_q10 normalized` | form S1 Q2: Is there any potential for shedding of the viral vectors through… | Yes or No |
| `master` | `s2_q2 normalized` | form S2 : Species: | On Site species (Mouse, Zebrafish, ...) |
| `master` | `s2_q9 normalized` | form S2 Q2: Does your model employ the use of transgenic mice that contain h… | Yes or No |
| `master` | `s3_q6 normalized` | form S3 : Species: | On Site species (Mouse, Zebrafish, ...) |
| `master` | `s4_q4 normalized` | form S4 : Name Biological Toxin/Venom: | On Site toxin name |
| `s1_q12` | `c1 normalized` | form S1 Q3 table, column 1: Protocol # | protocol number(s) only |
| `s1_q12` | `c5 normalized` | form S1 Q3 table, column 5: Is backbone replication deficient? (Y/N) | Yes or No |
| `s1_q12` | `c6 normalized` | form S1 Q3 table, column 6: Was the vector made in your lab? (Y/N) | Yes or No |
| `s1_q14` | `c3 normalized` | form S1 Q5 table, column 3: Self-shielding | X or blank |
| `s1_q14` | `c4 normalized` | form S1 Q5 table, column 4: Luer-lock | X or blank |
| `s1_q14` | `c5 normalized` | form S1 Q5 table, column 5: Fixed needle | X or blank |
| `s1_q14` | `c6 normalized` | form S1 Q5 table, column 6: Fixed blade | X or blank |
| `s1_q14` | `c7 normalized` | form S1 Q5 table, column 7: Other | X or blank |
| `s1_q15` | `c2 normalized` | form S1 Q6 table, column 2: Vector Administration | BSC row only: Yes / No (an answer that differs by room may stay as written) |
| `s1_q15` | `c3 normalized` | form S1 Q6 table, column 3: Cell/tissue Harvest | BSC row only: Yes / No (an answer that differs by room may stay as written) |
| `s2_q13` | `c1 normalized` | form S2 Q4 table, column 1: Protocol # | leave blank (not read) |
| `s2_q13` | `c3 normalized` | form S2 Q4 table, column 3: Route of administration | On Site route wording |
| `s2_q15` | `c3 normalized` | form S2 Q6 table, column 3: Self-shielding | X or blank |
| `s2_q15` | `c4 normalized` | form S2 Q6 table, column 4: Luer-lock | X or blank |
| `s2_q15` | `c5 normalized` | form S2 Q6 table, column 5: Fixed needle | X or blank |
| `s2_q15` | `c6 normalized` | form S2 Q6 table, column 6: Fixed blade | X or blank |
| `s2_q15` | `c7 normalized` | form S2 Q6 table, column 7: Slip-Tip | X or blank |
| `s2_q16` | `c2 normalized` | form S2 Q7 table, column 2: In vivo cell administration | BSC row only: Yes / No (an answer that differs by room may stay as written) |
| `s2_q16` | `c3 normalized` | form S2 Q7 table, column 3: Cell/tissue Harvest (Terminal Procedures) | BSC row only: Yes / No (an answer that differs by room may stay as written) |
| `s3_q9` | `c7 normalized` | form S3 Q1 table, column 7: Method of administration (See list below table) | On Site route wording |
| `s5_q5` | `c2 normalized` | form S5 Q1 table, column 2: Species of Transgenic Rodent Line | On Site species (Mouse, Zebrafish, ...) |
| `s5_q5` | `c5 normalized` | form S5 Q1 table, column 5: Facility used to make Transgenic Rodent | On Site facility name (e.g. VGER) |
| `s6_q5` | `c2 normalized` | form S6 Q1 table, column 2: Species of Transgenic Animal Line | On Site species (Mouse, Zebrafish, ...) |

## The Locations sheet

The sheet has one row for every location the lab wrote, in two places: S3 Q1 (lab rooms) and S3 Q2
(where each storage device is). The tool fills `bmr_number`, `sheet`, `row_index`, `column` and
`original_entry`. You fill:

- **`building_code`**: the On Site building code (table below).
- **`room`**: the room as On Site writes it. Some examples:
  - `9415`;
  - `V3275` (MRB III rooms carry a V, as in On Site's own example);
  - `5614` (Stevenson Center rooms carry the building digit);
  - the name of a corridor or floor, e.g. `4th floor corridor`.
- **A cell that names several rooms** (`MRBIII 8264 / 8263`): copy the row once per room.
- **A building without an On Site code, or a location nobody can work out** (e.g. Wilson Hall,
  Innovation Park): leave `building_code` blank. The lab's entry is sent exactly as written and
  listed in the report under *Locations for the team*.

What On Site receives for each row:
- a code and a room number: `Code:Room`, e.g. `269:9415`;
- a code and a name (corridor, floor): `Code:<name>`, also listed in the report;
- no code: the lab's whole entry, as written, also listed in the report.

The same room in S3 Q1 and S3 Q2 becomes one entry, so its storage devices land in that room. Write
it the same way in both places; capital letters don't matter (`V3275` = `v3275`).

| Building | Code |
|---|---|
| MRB 3 | `23C` |
| MRB IV | `269` |
| PRB | `215` |
| RRB | `200` |
| Light Hall | `123` |
| Learned Lab | `23A` |
| MCN | `23` |
| MCN II | `23D` |
| SC Chemistry | `SC7` |
| SC Molec Biology | `SC2` |
| SC Physics & Astronomy | `SC6` |
| SC Science & Engineering | `SC5` |
| FEL | `186` |
| Featheringill | `27` |
| Studio Arts | `268` |
| ESB | `299` |
| Olin | `54` |

## What the tool does for you

You don't need to:
- match rows across tables (agents are matched by name, rooms by building and room);
- copy per-form answers onto every entry, e.g. the BSC answers, long- or short-term storage, the
  equipment;
- work out which SFC forms the lab filled in;
- write On Site's format: Y/N, option names, numbered entries, section order.
