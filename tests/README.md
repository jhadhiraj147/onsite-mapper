# For maintainers: tests, design notes, open decisions

Staff who run the tool never need this folder. Their instructions are `../README.md` and
`../normalized input template/README.md`.

## Running the tests

```
python tests/run_full_test.py          # 33 checks, about 3 minutes; writes tests/TEST_RESULTS.md
python -m pytest tests                 # the same ground in 63 tests (needs: pip install pytest)
```

Both run from the `mapper tool` folder. No test reads or writes the tool's own `raw input/`,
`normalized input/` or `output/`. Those belong to whoever runs the tool.

The real-data checks use a sample of real registrations (`tests/sample/`, `tests/expected/`,
`tests/provenance/`). That sample is not in the public repository and is shared privately. Without
it, those checks are reported as skipped, and everything else runs: mock, dummy, damaged and random
data, plus the column trace. With it, the tests run `python run.py` on the sample in a throwaway copy
of the tool.

| # | What is checked |
|---|---|
| 1 | The sample's raw input is exactly the extraction tools' format. The normalized input is raw input plus the yellow columns and the Locations sheet only, with every exported cell unchanged. |
| 2 | **Real data (61 BMR 2025 forms, 20 SFC forms).** `python run.py` gives exactly what was submitted to On Site, as one file and stage by stage: 65,237 rows, 214,527 filled cells, value types included (`expected/`). Then checks and balances worked out from the input with rules of the test's own (`real_data_checks.py`): copied answers 732, entry counts 738, nothing lost 9,983, people's Yes/No decisions 235. |
| 3 | Mock data (`mock/`): forms 901–912 and SFC-only 950, 93 values |
| 4 | Damaged inputs are refused with the exact cell, or built with a warning: 8 damaged copies of the sample, the team's old copies, and 32 more (`refusals.py`) |
| 5–8 | `prepare` works from raw input and refuses to overwrite people's work. ABSL-2 data is refused, not dropped. 300 forms build in about 6 s. A second build is identical. |
| 9 | Dummy data (`dummy/`): 57 invented forms, one mechanism each, 552 values written down by hand (`dummy/SCENARIOS.md`). Making any one value wrong makes the test fail. |
| 10 | Every input column traced (`column_map.py` → `COLUMN_MAP.md`): what each of the 430 columns fills or decides, or why it is not sent. Every column the team's mapping sends must reach the import. 62 of the 65 yellow columns must change the import; the other 3 are listed as unused. |
| 11 | Random data (`fuzz.py`), 200 batches per run. The mapper must never refuse a valid input or crash, must keep On Site's layout, and must not invent words. The result must be the same twice and from files. Shuffled rows, renumbered forms, split batches, empty rows, cells of spaces, redundant normalized answers, upper-cased names and a missing SFC file must change nothing that they shouldn't. A one-off run of 1,500 batches (9,032 forms) passed. |

| In `tests/` | What it is |
|---|---|
| `sample/` | The tests' fixed input: the 61 forms already sent, as raw input and normalized input (shared privately, not in the repository) |
| `expected/` | What was submitted to On Site for those 61 forms: `stage1.xlsx`, `stage2.xlsx`, `stage3.xlsx` and the combined `onsite_import.xlsx` |
| `mock/`, `dummy/` | Invented forms: the builders, the inputs they write, the expected values, and `outputs/` from the last run |
| `refusals.py`, `column_map.py`, `fuzz.py`, `real_data_checks.py` | Damaged inputs, the column trace, random data, checks and balances on the real data |
| `COLUMN_MAP.md`, `TEST_RESULTS.md` | Written by the tests |
| `provenance/` | What the sample was made from: the team's old working copies and logs of the original stage 1 and stage 3 decisions |
| `make_sample_inputs.py` | Remakes `sample/` and `expected/` from `provenance/` and the files submitted in Sep–Nov 2026. It needs the parent repository (the extractor's writer and the stage files). |
| `run_full_test.py`, `test_*.py`, `helpers.py` | The test runners and shared helpers |

`python run.py template` rebuilds the two empty workbooks in `normalized input template/` after a
change to the input layout (`code/onsite_mapper/spec.py`).

## How the code is laid out

`code/onsite_mapper/` needs only openpyxl:
- `spec.py`: the fixed input (export layout + yellow columns + Locations) and the output header;
- `workbook.py`: reads and checks the two input workbooks;
- `prepare.py`: export → blank normalized input;
- `stage1.py`: sections 1–2E;
- `stage2.py`: sections 2F, 2G and 3, from the SFC;
- `stage3.py`: sections 4A, 4B, 5A and Location Combined;
- `build.py`: runs the three stages and writes the import and the report;
- `refdata.py` and `data/`: On Site's template, question coding and location questions, the
  column-to-question plan, the building codes, and the extractor's frozen layout.

Each stage is a port of the stage that On Site accepted (Sep–Nov 2026), with the same rules. The
mapper reproduces all three cell for cell on the 61 BMR 2025 forms:

| Stage | On Site sections | Rows | Result |
|---|---|---|---|
| 1 | 1 to 2E, plus the empty 5B and 6 | 50,679 | identical |
| 2 | 2F, 2G, 3 | 22,997 | identical |
| 3 | 4A, 4B, 5A | 16,811 | identical |
| all | one import file | 65,237 | identical, including value types |

## Why the input has these columns

The team's working copies (`provenance/`) added columns for six reasons. Every column they added is
accounted for below.

| Why the team added columns | In this input |
|---|---|
| 1. The normalized value next to the original (Yes/No, spellings) | The yellow columns. Left out are the team's twins that no stage read: 1 Q5, 2A Q10 and 2B Q7 Yes/No (no On Site question is sent for them); 2A Q5 species abbreviations and 2B Q2 host range (the lab's words were sent); 2C Q2 toxin plan; 2E Q2 column 4; S2 Q3.a; and the S3 cell table's column 5. |
| 2. The same agent name in every table, so rows can be merged | The yellow agent columns on 2B Q2, Q4.a, Q7.a, Q8 and 2C Q2, Q4.a. The team's empty 2E key is not needed: 2E rows cannot be joined. |
| 3. A classification On Site asks for but the form does not | Device type (S3 Q2) and space option (S3 Q1). Left out: material categories per room and device (On Site's questions there, 822 and 834, are free text and get the lab's words). Also left out: the vertebrate flag, because species words decide, and they agree with the team's flag on all 11 forms that have both. And "device shared?" (no On Site question is sent). |
| 4. Several rooms in one cell | The Locations sheet |
| 5. Answers On Site needs that the form never asks (the 8 SFC gates) | Worked out from which SFC forms are filled: identical to the team's gates on all 46 forms |
| 6. Context copied onto rows, and working leftovers | Not needed: the mapper copies per-form answers itself |

There are no lookup tables: no agent word list, no fuzzy matching, no location table, no room parser.
Agent rows line up only on the yellow names, and rooms come only from the Locations sheet. The
building-code list is used only to refuse a mistyped code.

When a yellow cell is blank, the original is read by a few fixed rules:
- a plain Yes/No, or a leading Yes/No word;
- "Assigned … PI" / "Shared" for the space question;
- "Not planned" as No for shipping;
- litres for the over-10-litres question (368);
- species words (`stage2.INVERTEBRATE`) for the Vert/Invert tables.

## What the tests found and fixed (1 Dec 2026)

None of these fixes changes the 61 submitted forms.

- **Crashes:**
  - a 2A Q4 answer containing ". l" (e.g. "Max vol. less than…") crashed the build (stage 1's litres
    rule);
  - merged cells crashed the input check instead of being refused.
- **Lost data:**
  - S3 Q5.a → 332 and S3 Q3.a → 840 were never sent, though the team's mapping names them. 840 now
    goes on every room, like 367.
  - a 2B Q4.a, Q7.a or Q8 row was lost when 2B Q2 listed no agent;
  - in a Locations cell naming several places, one place without a building code made the others
    lose theirs, and a place name was not listed for the team. Each place is now judged on its own.
  - a device type other than the four names (e.g. "Freezer") silently dropped the device from every
    storage gate. It is now refused.
- **Order and blanks:**
  - SFC entries followed the sheet order instead of `row_index`;
  - a row holding only its form number and `row_index` created empty SFC, room or storage entries;
  - a cell of spaces in a yellow column hid the original. The extractor writes over 1,200 such
    cells; spaces-only cells now count as empty.
- **Messages:** the raw export and swapped files now each give one plain message instead of dozens
  of header errors.

## Open decisions

Each of these would change cells that were already submitted, so they are left as submitted until
someone decides. With the real sample present, `TEST_RESULTS.md` lists them with examples.

1. **45 room rows:** the lab wrote the techniques in column 2 and Assigned/Shared in column 3. The
   techniques are not sent to 831. This is a slip in stage 3: its own comment says column 2 holds
   the techniques.
2. **One form, code 182:** the normalized No was sent as Y. Stage 1 opens a gated question (182,
   677, 199, 566, 176, 178) when the lab wrote more than Yes/No, even over a normalized No. This is
   the only case in the 61 forms: 218 other normalized Nos were kept.
3. **Code 69 and the 2G gates follow the team's per-form rules:**
   - 69 = Y only for the forms on the team's list (`stage1.TG_NONRODENT`);
   - 2G = Y whenever a Transgenic Non-Rodent form exists.

   The data disagrees with both. A form that registers transgenic zebrafish got 69 = N and the
   invertebrate 2G gates = Y. A form with no non-rodent registration got 69 = Y. Every new form gets
   69 = N.
4. **3 yellow columns are read by nothing:** `s2b_q3 c2` and `s2c_q6 c2` (they feed section 6,
   which is sent empty), and `s2_q13 c1`. They could be dropped from the template.
5. **Known losses, as submitted:**
   - 20 agent descriptions with strain/ATCC details are replaced by the normalized name;
   - 28 space answers lose their details (e.g. "Shared with … groups" → Shared);
   - 9 forms answered 2A Q8/Q9 with an empty 2.7 table, so those answers are not sent (all 9 say
     N/A).

ABSL-2 SFC data (form S7) is refused rather than dropped, because no On Site mapping exists for it
yet. S8 (MDM SOP) has no On Site mapping either; it is not sent, as agreed on 1 Dec 2026.
