# On Site mapper

This tool turns the Excel exports of the two extraction tools (BMR 2025 and SFC) into the file that
is imported into On Site. You correct the exports in a few marked places. The tool does the rest
and writes a report for you to review.

```
raw input/  →  you correct  →  normalized input/  →  python run.py  →  output/
```

It handles BMR 2025 forms and their SFC forms.

## What is in this folder

| Folder or file | What it holds | Do you change it? |
|---|---|---|
| `raw input/` | The two exports, exactly as the extraction tools wrote them: `bmr_v2025.xlsx` and `sfc.xlsx` | Put each new export here |
| `normalized input/` | The same two files with your corrections: `bmr_v2025_work.xlsx` and `sfc_work.xlsx`. The tool reads only these. | Yes, but only the yellow columns and the Locations sheet |
| `output/` | What the tool writes: `onsite_import.xlsx` (send this to On Site) and `onsite_import_report.xlsx` (for you to check) | No |
| `normalized input template/` | `README.md`: how to make the corrections. Two empty workbooks showing the exact layout. | No, read the guide |
| `run.py`, `code/`, `requirements.txt` | The tool | No |
| `tests/` | Checks for whoever maintains the tool | No |

Each batch stays in these three working folders on your computer only. If they hold an earlier
batch, step 2 tells you what to do with it.

## Set up (once per computer)

1. Install Python 3.9 or newer from [python.org](https://www.python.org/downloads/).
2. Open a terminal in this folder:
   - **Mac:** open *Terminal*, type `cd ` (with a space after it), drag the `mapper tool` folder into
     the window, and press Enter.
   - **Windows:** open the folder in File Explorer, type `cmd` in the address bar, and press Enter.
3. Run:
   ```
   pip install -r requirements.txt
   ```

If `python` or `pip` is not found, type `python3` and `pip3` instead (Mac), or `py` and `py -m pip`
(Windows).

## Steps for each new batch

Open a terminal in this folder (setup step 2), then:

1. **Export.** In the BMR 2025 tool and in the SFC tool, use *Download Excel*. Put the two files in
   `raw input/`, replacing the old ones. They must be called `bmr_v2025.xlsx` and `sfc.xlsx`.
   Export both at the same time, so that every SFC form comes with its BMR.
2. **Prepare.** Move the previous batch out of `normalized input/` and `output/` (keep it: see step
   8). Then run:
   ```
   python run.py prepare
   ```
   This writes `normalized input/bmr_v2025_work.xlsx` and `sfc_work.xlsx`: your exports with empty
   yellow columns added, and a Locations sheet that lists every location the lab wrote.
3. **Correct.** Open the two files in Excel. Fill in the yellow columns and the Locations sheet as the
   guide explains (`normalized input template/README.md`). Change nothing else. Save and close the
   files.
4. **Check.** Run:
   ```
   python run.py check
   ```
   It lists every problem with its sheet and cell. Fix them, save, and run it again until the last
   line says `0 blocking`. Warnings do not stop the tool, but read them.
5. **Build.** Run:
   ```
   python run.py
   ```
   This writes `output/onsite_import.xlsx` and `output/onsite_import_report.xlsx`.
6. **Review.** Read the report (next section) and go through *Check by hand before sending*.
7. **Send** `output/onsite_import.xlsx` to On Site. Don't change its layout: it is already in On
   Site's import format.
8. **Keep** this batch's `normalized input/` and `output/` files, for example in a folder named with
   the date. A new export never contains your corrections.

If a batch has no SFC forms, leave `sfc.xlsx` out. The tool builds every form from the BMR alone.

## The report

`output/onsite_import_report.xlsx` has four sheets:

| Sheet | What it tells you |
|---|---|
| Summary | Whether the import was built, and how many forms and rows it holds |
| Problems | What stopped the build (blocking) and what you should know (warnings), each with its sheet and cell |
| Notes | Things the tool decided that you should know about. For example: an SFC form left out because its BMR is not in the batch, or an answer it could not read. |
| Locations for the team | Locations sent without a building code and room number. Check that each one is acceptable. |

## Check by hand before sending

In these cases the tool follows fixed rules that may not fit a new form:

- **A form with a Transgenic Animal (Non-Rodent) registration, e.g. zebrafish.** Check code 69
  ("breeding and maintenance of recombinant non-rodent vertebrates") and the 2G answers (codes 572,
  424 and 425). The tool sends 69 = N for every new form, and 2G = Y whenever such a registration
  exists. If they are wrong, correct the `yes_no` cell of those rows in `output/onsite_import.xlsx`.
- **An invertebrate the tool does not know.** These species go to On Site's invertebrate tables:
  fruit flies, worms (C. elegans, nematodes, planaria), bees, mosquitoes, Daphnia, sea urchins, Ciona,
  Hydra, Aplysia, squid, octopus, crayfish, shrimp, and anything called an insect or an invertebrate.
  Any other species goes to the vertebrate tables.
- **A room (S3 Q1) where the lab wrote "Assigned" or "Shared" in the third column.** The tool takes
  the answer from there, but the techniques the lab wrote in the second column are not sent.
- **Details that are not sent:**
  - strain or ATCC details next to an agent name (only the name in the yellow column is sent);
  - extra words in a space answer, such as "Shared with the Smith lab" (only "Shared" is sent).

The tool stops by itself in these cases:

- **An ABSL-2 Study Activity Summary (SFC form S7).** On Site has no place for it yet, so the tool
  refuses to build rather than leave it out. Ask whoever maintains the tool.
- **A building code that is not in the guide's list.** Leave the code blank (the lab's words are sent
  and listed under *Locations for the team*), or ask for the code to be added.

## If the check or the build stops

| The message says | What to do |
|---|---|
| `missing normalized input/bmr_v2025_work.xlsx` | Run `python run.py prepare` first |
| `normalized input/ already has files` | Move the previous batch out of `normalized input/` first. (`python run.py prepare --overwrite` replaces the files and loses the corrections in them.) |
| `this is the extraction tool's export, not the normalized input` | Run `python run.py prepare`, and make your corrections in the files it writes |
| `this is the SFC workbook, but the BMR workbook was expected here` | The two files are swapped |
| `header is …, expected …`, `sheet missing`, `sheet not part of the input` | A column or sheet was added, renamed, moved or deleted: undo it. The empty workbooks in `normalized input template/` show the right layout. |
| `formula`, `merged cells`, `value outside the input columns` | Type the value instead of a formula, unmerge the cells, or clear the stray cell |
| `… normalized holds '…'` | That yellow column accepts only certain values: see the guide |
| `building code '…' is not in the building table` | Use a code from the guide's list, or leave it blank |
| `form '…' is not in master`, `appears twice in master`, `row_index …` | A form number or row number was changed: put back what the export had |
| `unknown containment row` | A row label in an SFC containment table was changed: put it back |
| `ABSL-2 (SFC S7) data present` | See *Check by hand before sending* |
