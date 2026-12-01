# Dummy data: what each invented form tests

Made by `build_dummy.py`. Every value below was written down by hand from the mapping rules before the mapper was run; `run_full_test.py` (section 9) and `pytest` check that the mapper produces exactly these. Column names are the On Site import's.

57 forms, 552 checks, plus the layout rules every form must follow (all sections in On Site's ask order, entries numbered 1..n, Yes/No only Y or N, sections 5B and 6 empty, checklist answers from On Site's options).

## Yes/No answers

**101**: plain answers are read: Yes/No/Y/N/N/A, a leading Yes or No word; extra words kept

| Code | Column | Expected | Why |
|---|---|---|---|
| 29 | yes_no | Y | 'Yes' |
| 29 | Text | (empty) | a bare Yes adds no text |
| 270 | yes_no | N | 'no' |
| 161 | yes_no | Y | 'Y' |
| 163 | yes_no | N | 'N/A' reads as No |
| 163 | Text | (empty) | 'N/A' adds no text |
| 287 | yes_no | N | 'No.' |
| 256 | yes_no | Y | leading YES |
| 256 | Text | YES - we use plasmids | the lab's extra words are kept as text |
| 294 | yes_no | N | leading No |
| 294 | Text | No, we never do that | extra words kept |

**102**: the normalized column decides; the lab's own words still go along as text

| Code | Column | Expected | Why |
|---|---|---|---|
| 29 | yes_no | N | normalized No beats the written Yes |
| 29 | Text | Yes (only plasmids) | what the lab wrote is still sent as text |
| 270 | yes_no | Y | normalized Yes decides an unclear answer |
| 270 | Text | We might |  |
| 161 | yes_no | N | normalized No beats 'Y' |
| 161 | Text | (empty) | a bare 'Y' adds no text |
| 163 | yes_no | Y | a normalized answer alone (original blank) is enough |
| 287 | yes_no | N | normalized 'n/a' = No |
| 287 | Text | unsure |  |
| 256 | yes_no | Y | normalized 'YES' (any case) |

**103**: answers that are neither Yes nor No: Yes/No left blank, the words sent as text; numbers

| Code | Column | Expected | Why |
|---|---|---|---|
| 29 | yes_no | (empty) | unclear: no Yes/No |
| 29 | Text | Not sure, ask the PI | the words are kept |
| 270 | yes_no | (empty) | both Yes and No: unclear |
| 270 | Text | Yes and no |  |
| 161 | yes_no | (empty) | 'Nope' is not one of the words read (Yes/No/Y/N/N/A) |
| 161 | Text | Nope |  |
| 163 | yes_no | Y | a number above 0 = Yes (a count of things) |
| 287 | yes_no | N | 0 = No |
| 256 | yes_no | Y | '<p>Yes</p>': the tags are ignored when reading |
| 256 | Text | (empty) | nothing beyond the Yes |
| 294 | yes_no | Y | spaces around 'yes' do not matter |

**104**: a gated question where the lab wrote more than Yes/No: the gate opens (Y) so the words reach On Site

| Code | Column | Expected | Why |
|---|---|---|---|
| 162.1 | yes_no | N | 2D Q3 'No, but ...' read as No (162 has no follow-up gate) |
| 162.1 | Text | No, but we receive fixed tissue |  |
| 291.1 | Text | No, but we receive fixed tissue | 291 is the 2D Q3 text, copied onto the 2D.4 entry |
| 566.1 | yes_no | Y | 566 is a gated question: the lab's explanation opens it |
| 566.1 | Text | No, but we receive fixed tissue |  |
| 176.1 | yes_no | Y | 2D Q6 col 3 'No' + an explanation in col 4: gate opened |
| 176.1 | Text_Short | Fixed with formalin first | the explanation (176's follow-up is short text) |
| 178.1 | yes_no | Y | col 6 'Yes' |
| 177.1 | Text | Biopsy | col 5 as written |

**105**: the normalized No of a gated question is opened again when the lab wrote an explanation

| Code | Column | Expected | Why |
|---|---|---|---|
| 176.1 | yes_no | Y | stage 1's rule: the explanation is informative, so the gate is opened |
| 176.1 | Text_Short | Yes but only for some samples | the lab's words |

## One-table groups

**201**: 2.5 species table: rows in row order (not sheet order); blank and N/A-only rows are no entry

| Code | Column | Expected | Why |
|---|---|---|---|
| section 5 | entries | 3 | rows 1, 3, 4; row 2 empty, row 5 only 'N/A' |
| 34.1 | Text_Short | Mouse | row 1 first although written second |
| 35.1 | yes_no | Y |  |
| 36.1 | Text_Short | M. musculus |  |
| 37.1 | Text_Short | BSL-1 |  |
| 38.1 | Text_Short | Cre lines |  |
| 34.2 | Text_Short | Rat | row 3 -> entry 2 |
| 35.2 | yes_no | Y | normalized Yes beats 'no' |
| 34.3 | Text_Short | Zebrafish | row 4 -> entry 3 |
| 35.3 | yes_no | (empty) | 'maybe': no Yes/No ... |
| 35.3 | Text | maybe | ... the word is kept |

**202**: 2.6, 2.7, 2.11, 2.14 tables; 2A Q8/Q9 (master) copied onto every 2.7 entry

| Code | Column | Expected | Why |
|---|---|---|---|
| section 6 | entries | 2 | two 2.6 rows |
| 40.2 | Text_Short | pLKO.1 |  |
| 41.2 | Text_Short | HEK293 |  |
| 43.2 | Text | Puro |  |
| 44.2 | Text | Knockdown |  |
| section 7 | entries | 2 | two 2.7 rows |
| 46.1 | Text_Short | Lentivirus |  |
| 47.1 | Text_Short | 3rd gen |  |
| 48.1 | Text_Short | HEK293T |  |
| 50.1 | Text | shRNA |  |
| 51.1 | Text | BSL-2 |  |
| 369.1 | Text | Autoclave | 2A Q8 on entry 1 ... |
| 369.2 | Text | Autoclave | ... and on entry 2 |
| 370.2 | Text | N/A | 2A Q9 as written |
| 604.1 | yes_no | Y | 604 'not applicable?' = Y because 2A Q9 says N/A |
| 56.1 | Text_Short | CRISPR | 2.11 |
| 57.1 | Text | Cas9 knockout |  |
| 58.1 | Text | Cell lines |  |
| 71.1 | Text_Short | Synthetic DNA | 2.14 |
| 73.1 | Text_Short | Gene fragments |  |

**203**: 2A Q8/Q9 answered but the 2.7 table empty: nothing to copy them onto (stage 1 rule)

| Code | Column | Expected | Why |
|---|---|---|---|
| section 7 | entries | 0 | no 2.7 rows |
| 369 | any | (empty) | 2.7 sent once, bare: 2A Q8 is not sent |

## Table merging

**301**: 2B.2: Q2 + Q7.a + Q4.a + Q8 merged into one entry per Q2 agent, lined up on the agent name (normalized name, else as written; case and punctuation ignored), in any row order

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 3 | one entry per Q2 agent, nothing left over |
| 575.1 | dropdown_description | Adeno-associated virus 2 | agent name = the normalized Q2 name |
| 81.1 | Text_Short | AAV |  |
| 82.1 | Text_Short | human |  |
| 83.1 | Text_Short | unknown |  |
| 84.1 | Text | replication deficient |  |
| 105.1 | Text_Short | 50 mL | Q4.a row 2 joined by its normalized name |
| 106.1 | Number (QC 106 only) | 2 | number of vessels as a number |
| 107.1 | yes_no | Y |  |
| 128.1 | Text_Short | Adeno-associated virus 2 | Q8 row written exactly like Q2's normalized name: joined |
| 129.1 | Text_Short | M1600001 |  |
| 130.1 | Text_Short | Mouse |  |
| 127.1 | yes_no | Y | an animal-protocol row joined |
| 723.1 | Text | (empty) | no Q7.a row for AAV |
| 102.1 | yes_no | Y | 2B Q4 on every entry |
| 575.2 | dropdown_description | E. coli DH5a | no normalized name: as written |
| 105.2 | Text_Short | 2 L | 'e. coli dh5a' = 'E. coli DH5a' once case and punctuation are ignored |
| 106.2 | Number (QC 106 only) | 4 |  |
| 107.2 | yes_no | N |  |
| 108.2 | Text_Short | 10^9 cfu/mL |  |
| 127.2 | yes_no | N | no animal-protocol row |
| 575.3 | dropdown_description | Lentivirus |  |
| 624.3 | user_defined_locations | Flow Cytometry Core | Q7.a: one row, naming Lentivirus -> only entry 3 |
| 723.3 | Text | Sorting |  |
| 129.3 | Text_Short | M1600002 | Q8 row 2 (written first in the sheet) |
| 127.3 | yes_no | Y |  |
| 77 | yes_no | Y | 2B done |
| 78 | Text | Bacteria and viruses |  |

**302**: 2B.2: rows naming no Q2 agent become entries of their own, after the agents (Q7.a leftovers, then Q4.a, then Q8)

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 4 | 1 agent + 3 rows that name no Q2 agent |
| 575.1 | dropdown_description | Salmonella enterica |  |
| 624.1 | user_defined_locations | Core Y | Q7.a row 2 matched by name |
| 105.1 | Text_Short | 1 L |  |
| 129.1 | Text_Short | M1700001 |  |
| 575.2 | dropdown_description | Listeria monocytogenes | Q7.a leftover first |
| 624.2 | user_defined_locations | Core X |  |
| 81.2 | Text_Short | (empty) | nothing from Q2 |
| 127.2 | yes_no | N |  |
| 575.3 | dropdown_description | Listeria monocytogenes | Q4.a leftover: its own entry (not merged with the Q7.a one) |
| 105.3 | Text_Short | 500 mL |  |
| 575.4 | dropdown_description | Staphylococcus aureus | Q8 leftover last |
| 129.4 | Text_Short | M1700002 |  |
| 127.4 | yes_no | Y | an animal-protocol row |

**303**: 2B.2: ONE row naming no agent of the form applies to every agent; two such rows do not

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 4 | 2 agents + the two Q4.a rows |
| 129.1 | Text_Short | M1800001 | the single Q8 row applies to agent A ... |
| 129.2 | Text_Short | M1800001 | ... and to agent B |
| 127.2 | yes_no | Y |  |
| 105.1 | Text_Short | (empty) | two Q4.a rows naming no agent are not copied |
| 575.3 | dropdown_description | x culture | they become entries of their own |
| 575.4 | dropdown_description | y culture |  |

**304**: 2B.2: the same agent twice in Q2 lines up with Q4.a rows in order

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 2 |  |
| 105.1 | Text_Short | 100 mL | first with first |
| 105.2 | Text_Short | 200 mL | second with second |

**305**: 2B.2 with no Q2 agent: each Q4.a row is an entry of its own (stage 1 lost a single one)

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 1 |  |
| 575.1 | dropdown_description | Vaccinia | its own name |
| 105.1 | Text_Short | 1 L |  |
| 77 | yes_no | Y | 2B has a table row |

**306**: 2B rows holding only N/A are no rows; section 2B not done

| Code | Column | Expected | Why |
|---|---|---|---|
| section 12 | entries | 0 |  |
| 77 | yes_no | N | no agent: 2B not done |
| 78 | Text | N/A | 2B Q1 as written |

**307**: 2B Q4 (102) normalized, on every 2B.2 entry

| Code | Column | Expected | Why |
|---|---|---|---|
| 102.1 | yes_no | N | normalized No |
| 102.2 | yes_no | N |  |
| 102.2 | Text | We do not plan to |  |

**351**: Select Agent Toxins: 2C Q2 + Q4.a merged on the toxin name; 2C Q1 and Q4 on every entry

| Code | Column | Expected | Why |
|---|---|---|---|
| section 207 | entries | 2 | one entry per 2C Q2 toxin |
| 308.1 | Text_Short | 10 ug/kg ip mouse |  |
| 310.1 | Text_Short | Sigma T8024 |  |
| 618.1 | yes_no | Y | a vendor is given |
| 618.1 | Text_Short | Sigma T8024 |  |
| 311.1 | Text_Short | 1 mg |  |
| 146.1 | Text_Short | TTX 1 mM | Q4.a joined by the normalized name |
| 579.1 | user_defined_locations | Neuro Core |  |
| 148.1 | Text | Patch clamp |  |
| 149.1 | custom_ddl | Lab personnel |  |
| 306.1 | dropdown_description | Tetrodotoxin | 2C Q1 on every entry |
| 145.1 | yes_no | Y | 2C Q4 on every entry |
| 308.2 | Text_Short | LD50 unknown |  |
| 618.2 | yes_no | N | no vendor |
| 146.2 | Text_Short | (empty) | no Q4.a row for Saxitoxin |
| 306.2 | dropdown_description | Tetrodotoxin |  |
| 145.2 | yes_no | Y |  |
| 133 | Text | Tetrodotoxin | 2C Q1 in section 2C |
| 229 | yes_no | Y | 2C done |

## Copied rows and concatenation

**401**: 2D: the core-facility table cannot be joined to the materials, so its answers go on every 2D.4 and 2D.6 entry

| Code | Column | Expected | Why |
|---|---|---|---|
| section 23 | entries | 2 | two 2D.4 materials |
| section 25 | entries | 1 | one 2D.6 row |
| 164.2 | Text_Short | PBMC |  |
| 165.2 | Text | Isolation |  |
| 166.2 | Text | Lab |  |
| 182.1 | yes_no | Y | 2D Q7 blank: the core table has rows -> Y |
| 182.1 | Text | Fresh blood – Flow Cytometry Core: Cell sorting ⏎ Fixed cells – Imaging Core: Confocal imaging | every core row: 'format – core: procedure' |
| 182.2 | Text | Fresh blood – Flow Cytometry Core: Cell sorting ⏎ Fixed cells – Imaging Core: Confocal imaging | the same on the second material |
| 183.1 | custom_ddl | Lab/Core Personnel | two different 'performed by' answers |
| 183.2 | custom_ddl | Lab/Core Personnel |  |
| 162.1 | yes_no | Y | 2D Q3 |
| 291.2 | Text | Yes |  |
| 174.1 | Text_Short | Tissue |  |
| 175.1 | Text_Short | Fixed |  |
| 176.1 | yes_no | Y |  |
| 178.1 | yes_no | N | col 6 'No', nothing else written |
| 677.1 | yes_no | Y | 2D.6 gets the core answers too |
| 677.1 | Text | Fresh blood – Flow Cytometry Core: Cell sorting ⏎ Fixed cells – Imaging Core: Confocal imaging |  |
| 678.1 | custom_ddl | Lab/Core Personnel |  |
| 566.1 | yes_no | Y |  |
| 566.1 | Text | Yes | stage 1 also copies the 2D Q3 answer into 566's text |
| 160 | Text | Human blood |  |
| 161 | yes_no | Y |  |
| 230 | yes_no | Y | 2D done |

**402**: 2D Q7 'No' but a core row is filled in: the core row's words open the gate (Y); one 'performed by' answer is sent as is

| Code | Column | Expected | Why |
|---|---|---|---|
| 182.1 | yes_no | Y | the explanation opens the gated question |
| 182.1 | Text | Swabs – Genomics Core: Sequencing | one core row |
| 183.1 | custom_ddl | Core personnel | one answer: as written |

**403**: 2D Q7 'No' and no core row: No; 'Yes' and no core row: Yes, no text

| Code | Column | Expected | Why |
|---|---|---|---|
| 182.1 | yes_no | N |  |
| 182.1 | Text | (empty) |  |
| 183.1 | custom_ddl | (empty) | no core rows: no personnel |

**405**: 2E: the NHP core table goes on every 2E.2 entry; 636 lists the cores

| Code | Column | Expected | Why |
|---|---|---|---|
| section 28 | entries | 2 |  |
| 188.1 | Text_Short | Brain |  |
| 191.2 | Text_Short | RNA |  |
| 199.1 | yes_no | Y | 2E Q5 Yes |
| 199.2 | Text | Fixed tissue – Histology Core: Staining ⏎ Frozen tissue – Genomics Core: RNA-seq |  |
| 200.1 | custom_ddl | Lab personnel | both rows say the same |
| 636.2 | user_defined_locations | Histology Core ⏎ Genomics Core | every core named |
| 186 | Text | Macaque tissue |  |
| 287 | yes_no | N |  |
| 231 | yes_no | Y | 2E done |

**451**: Sharps: 2D rows, then 2E rows (stage 1), then the SFC viral-vector, human-cell and toxin sharps (stage 2), numbered 1-6, each with its section

| Code | Column | Expected | Why |
|---|---|---|---|
| section 231 | entries | 6 | 2 + 1 + 1 + 1 + 1 |
| 609.1 | Text_Short | 27G needle | BMR 2D first |
| 610.1 | Text_Short | Injection |  |
| 611.1 | Text_Short | Sub-Q |  |
| 612.1 | yes_no | Y |  |
| 609.1 | Section Name (indicate the main section the sharps questions are in) | 2D: Human-Derived Materials |  |
| 612.2 | yes_no | N | 'No, but ...' |
| 612.2 | Text | No, but we use a blunt tip when possible |  |
| 613.2 | Text | No, but we use a blunt tip when possible | 613 = the words beyond Yes/No |
| 613.1 | Text | (empty) | a bare Yes: no words |
| 609.3 | Text_Short | Microtome blade | then 2E |
| 611.3 | Text_Short | Histology |  |
| 609.3 | Section Name (indicate the main section the sharps questions are in) | 2E: Non-Human Primate-Derived |  |
| 609.4 | Text_Short | Hamilton syringe | then the SFC viral-vector sharps |
| 610.4 | Text_Short | Hamilton syringe |  |
| 611.4 | Text_Short | Intracranial injection |  |
| 612.4 | yes_no | Y | the self-shielding box is ticked |
| 613.4 | Text | Used in stereotax |  |
| 609.4 | Section Name (indicate the main section the sharps questions are in) | Animals: 13c.1 (Question Group) |  |
| 609.5 | Text_Short | 26G needle | then the human-cell sharps |
| 612.5 | yes_no | N | only another safety box ticked |
| 609.5 | Section Name (indicate the main section the sharps questions are in) | Animals: 13b.1 (Question Group) |  |
| 609.6 | Text_Short | Glass syringe for dilution | then the toxin SOP's sharps |
| 611.6 | Text_Short | Glass syringe for dilution |  |
| 610.6 | Text_Short | (empty) |  |
| 609.6 | Section Name (indicate the main section the sharps questions are in) | 2C: Biological Toxins |  |

**452**: Sharps from the BMR only; the normalized Yes/No decides 612

| Code | Column | Expected | Why |
|---|---|---|---|
| section 231 | entries | 1 |  |
| 612.1 | yes_no | N | normalized No |
| 612.1 | Text | Sometimes |  |
| 613.1 | Text | Sometimes |  |
| 609.1 | Section Name (indicate the main section the sharps questions are in) | 2D: Human-Derived Materials |  |

**461**: 13b.1: human-cell rows then RDNA-cell rows; species from the BMR's 2A Q13 when given; containment (BSC No when harvesting) inverted

| Code | Column | Expected | Why |
|---|---|---|---|
| section 216 | entries | 3 | 2 human-cell rows + 1 RDNA-cell row |
| 404.1 | Text_Short | HEK293T |  |
| 405.1 | Text_Short | HEK293T |  |
| 406.1 | custom_ddl | Intravenous injection | normalized route |
| 827.1 | Text_Short | Intravenous injection |  |
| 410.1 | Text_Short | 2 weeks |  |
| 411.1 | Text_Short | 2 weeks |  |
| 413.1 | Text | Mouse | species from the BMR (2A Q13 row 2), not the SFC form |
| 803.1 | yes_no | N | BSC used for dosing -> 'outside a BSC?' N |
| 406.2 | custom_ddl | Intraperitoneal injection | as written |
| 404.3 | Text_Short | CHO-K1 | RDNA cells after the human cells |
| 406.3 | custom_ddl | Subcutaneous injection |  |
| 410.3 | Text_Short | 3 days |  |
| 413.3 | Text | Mouse |  |
| 803.3 | yes_no | (empty) | no containment question for RDNA cells |
| 656.1 | yes_no | Y | 13b Activities: BSC for dosing |
| 451.1 | Text | Bleach 10 min |  |
| 456.1 | yes_no | N | 13b Terminal: no BSC when harvesting |
| 458.1 | Text | Harvest done at the bench in the DAC | the justification |
| 457.1 | Text | Ethanol |  |
| 66 | yes_no | Y |  |
| 453 | yes_no | Y | harvest answers given |

**462**: 13b.1 species from the SFC form when the BMR gives none; the gate set by the SFC form

| Code | Column | Expected | Why |
|---|---|---|---|
| 413.1 | Text | Mouse | normalized SFC species |
| 66 | yes_no | Y | stage 1 had nothing; the human-cell form is present |
| report | Notes | mentions this form: 'stage 2 gate set by an SFC form' | listed for the team |

## Fixed rows and derived answers

**501**: 2A Q13 animal table, pre-printed rows 1-5: rows 1-3 give 61/66/67 and the species of 13a.1/13b.1/13c.1; rows 4-5 give 571/68

| Code | Column | Expected | Why |
|---|---|---|---|
| 61 | yes_no | Y | row 1 |
| 66 | yes_no | N | row 2 |
| 67 | yes_no | Y | row 3, normalized |
| 791 | yes_no | Y | row 3 also |
| 571 | yes_no | Y | row 4 or 5 Yes |
| 68 | yes_no | Y |  |
| 744 | yes_no | N | constant |
| 764 | Text | No | constant |
| 69 | yes_no | N | not on the team's list |
| section 212 | entries | 1 | 13a.1 entry from row 1's species |
| 478.1 | Text | Mouse |  |
| section 216 | entries | 0 | row 2 has no species: no 13b.1 entry |
| section 217 | entries | 1 |  |
| 423.1 | Text_Short | Rat |  |

**058**: code 69 (transgenic non-rodent) follows the team's list of forms (021, 058, 112, 134)

| Code | Column | Expected | Why |
|---|---|---|---|
| 69 | yes_no | Y | form 058 is on the list |

**502**: section done? (77/229/230/231), the 2.7 'not applicable' answer, volume over 10 L, the two purpose answers joined (30)

| Code | Column | Expected | Why |
|---|---|---|---|
| 77 | yes_no | N | 2B Q1 'None' and no 2B rows |
| 78 | Text | None |  |
| 229 | yes_no | Y | a 2C Q3 row counts |
| 230 | yes_no | Y | 2D Q1 answered |
| 231 | yes_no | N | nothing in 2E |
| 368 | yes_no | Y | 15 L >= 10 L |
| 31 | Text_Short | Up to 15 L per batch |  |
| 30 | Text | Plasmid cloning | 2A Q13 'N/A' left out |
| 59 | Text_Short | N/A |  |
| 28 | Text | E. coli cloning |  |
| 604.1 | yes_no | Y | 'None planned' starts with None |

**503**: volume 500 mL -> No; both purpose answers -> joined with ' | '

| Code | Column | Expected | Why |
|---|---|---|---|
| 368 | yes_no | N |  |
| 30 | Text | Cloning / Viral packaging |  |
| 604.1 | yes_no | N | a real 2A Q9 answer |

**504**: volume exactly 10 liters -> Yes; 9.5 L (505) -> No; no number (506) -> blank; 'vol. less than 1 liter' (509) -> No (stage 1 crashed on '. l')

| Code | Column | Expected | Why |
|---|---|---|---|
| 368 | yes_no | Y |  |

**507**: section 1: name, email, title

| Code | Column | Expected | Why |
|---|---|---|---|
| 2 | Text_Short | Dr. Ada Example |  |
| 3 | Text_Short | Dr. Ada Example |  |
| 5 | Text_Short | ada@example.edu |  |
| 6 | dropdown_description | Biochemistry |  |
| 7 | Text_Short | 555-0100 |  |
| 18 | Text | Example lab studies |  |

**508**: section 6 (PI Acknowledgment) stays empty even when 2B Q3 / 2C Q6 are filled

| Code | Column | Expected | Why |
|---|---|---|---|
| 86 | any | (empty) | section 6 is sent empty (27 Oct decision) |
| 151 | any | (empty) |  |

## SFC forms

**601**: viral vectors, vertebrate: one Vert T2 + one 13c.1 entry per vector; BSC answers inverted; 13c Activities/Terminal once per form; IACUC entry

| Code | Column | Expected | Why |
|---|---|---|---|
| section 232 | entries | 2 | one Vert T2 entry per vector |
| section 233 | entries | 0 | not invertebrate |
| 747.1 | Text_Short | Mus musculus | normalized SFC species |
| 753.1 | yes_no | N | column 6 'No' |
| 753.1 | Text_Short | No | column 6 as written |
| 753.2 | yes_no | (empty) | 'Yes, HEK cells' is not a plain Yes |
| 753.2 | Text_Short | Yes, HEK cells |  |
| 755.2 | Text | Cre |  |
| 756.1 | yes_no | N | S1 shedding 'No' |
| 758.2 | Text_Short | M1900001 |  |
| 759.1 | yes_no | Y | no BSC when harvesting -> 'outside a BSC?' Y |
| 760.1 | Text | Perfusion on a downdraft table |  |
| section 217 | entries | 2 | one 13c.1 entry per vector |
| 415.2 | Text_Short | M1900001 |  |
| 416.2 | Text_Short | AAV-PHP.eB-Cre |  |
| 419.1 | Text | GFP |  |
| 420.1 | yes_no | Y |  |
| 420.2 | yes_no | N |  |
| 422.2 | custom_ddl | Retro-orbital |  |
| 423.1 | Text_Short | Mouse | species from the BMR |
| 423.2 | Text_Short | Mouse |  |
| 238.1 | yes_no | N |  |
| 792.1 | yes_no | N | BSC used for dosing -> 'outside a BSC?' N |
| 793.1 | Text | (empty) |  |
| 663.1 | yes_no | Y | 13c Activities: BSC for dosing |
| 470.1 | Text | Clidox 10 min |  |
| 475.1 | yes_no | N | 13c Terminal: no BSC |
| 477.1 | Text | Perfusion on a downdraft table |  |
| 476.1 | Text | 70% ethanol |  |
| 474.1 | Text_Short | DAC |  |
| 67 | yes_no | Y |  |
| 790 | yes_no | Y |  |
| 237 | yes_no | Y | S1 Q? (s1_q8) Yes |
| 237 | Text | Shedding monitored for 72 h |  |
| 472 | yes_no | Y | harvest answers given |
| 573 | yes_no | Y |  |
| section 234 | entries | 1 |  |
| 787.1 | Text_Short | M1900001 |  |
| 799.1 | Text_Short | Biological Materials & Practices Record: Viral Vectors Administered to Animals |  |

**602**: viral vectors, invertebrate species -> Invert T2, not Vert T2

| Code | Column | Expected | Why |
|---|---|---|---|
| section 233 | entries | 1 |  |
| section 232 | entries | 0 |  |
| 770.1 | Text_Short | Drosophila melanogaster |  |
| 779.1 | Text_Short | GFP |  |
| 423.1 | Text_Short | Drosophila melanogaster | no BMR species: the SFC species |
| section 234 | entries | 0 | IACUC 'N/A': no entry |

**603**: a BSC answer that differs by room: 'outside a BSC?' blank, the lab's words sent

| Code | Column | Expected | Why |
|---|---|---|---|
| 792.1 | yes_no | (empty) | mixed answer |
| 793.1 | Text | Yes for 7144A; No for 7100B |  |
| 759.1 | yes_no | (empty) |  |
| 760.1 | Text | Yes for 7144A; No for 7100B |  |
| 663.1 | yes_no | (empty) |  |
| 471.1 | Text | Yes for 7144A; No for 7100B |  |
| 475.1 | yes_no | Y | harvest: Yes |

**604**: the containment column's normalized Yes/No decides

| Code | Column | Expected | Why |
|---|---|---|---|
| 792.1 | yes_no | N | normalized Yes -> 'outside a BSC?' N |
| 663.1 | yes_no | Y |  |

**605**: transgenic rodents -> Vert T1; IACUC entry for S5 only (S1's is N/A, counted); gene drive from the BMR (2025 S1 Q4 = export s1_q16)

| Code | Column | Expected | Why |
|---|---|---|---|
| section 224 | entries | 1 |  |
| 480.1 | Text_Short | C57BL/6J-Tg(Thy1-GCaMP6s) |  |
| 481.1 | Text_Short | Mouse | normalized |
| 482.1 | Text_Short | GCaMP6s |  |
| 483.1 | Text_Short | Jackson |  |
| 484.1 | Text_Short | VGER | normalized facility |
| 485.1 | Text | breeding |  |
| 486.1 | Text_Short | M2000001 |  |
| 642.1 | yes_no | N | gene drive No |
| section 234 | entries | 1 | S1 'N/A' skipped |
| 787.1 | Text_Short | M2000001 |  |
| 799.1 | Text_Short | Transgenic Rodent Registration Form |  |
| 571 | yes_no | Y | transgenic-rodent form present |
| 68 | yes_no | Y |  |
| report | Notes | mentions this form: 'stage 2 gate set by an SFC form' |  |

**606**: transgenic non-rodents: a vertebrate -> Vert T3, an invertebrate -> Invert T1 + T3; 2G gates; gene drive normalized

| Code | Column | Expected | Why |
|---|---|---|---|
| section 220 | entries | 1 |  |
| 428.1 | Text_Short | Tg(kdrl:GFP) |  |
| 429.1 | Text_Short | Zebrafish |  |
| 430.1 | Text_Short | kdrl:GFP |  |
| 431.1 | Text_Short | Aquatics facility |  |
| 432.1 | Text | imaging |  |
| 433.1 | Text_Short | M2100001 |  |
| 641.1 | yes_no | Y | normalized gene-drive Yes |
| section 225 | entries | 1 |  |
| 489.1 | Text_Short | w1118; UAS-Cas9 |  |
| 490.1 | Text_Short | Drosophila melanogaster |  |
| 492.1 | Text_Short | Bloomington |  |
| 494.1 | Text_Short | crosses |  |
| 495.1 | Text_Short | M2100001 |  |
| 646.1 | yes_no | Y |  |
| section 221 | entries | 1 |  |
| 434.1 | Text_Short | w1118; UAS-Cas9 |  |
| 436.1 | Text_Short | Cas9 |  |
| 439.1 | Text | crosses |  |
| 702.1 | Text_Short | Fly room |  |
| 437.1 | yes_no | Y |  |
| 440.1 | Text_Short | M2100001 |  |
| 767.1 | yes_no | Y |  |
| 572 | yes_no | Y | 2G: the non-rodent form is filled |
| 424 | yes_no | Y |  |
| 425 | yes_no | Y |  |
| 768 | yes_no | N |  |
| 799.1 | Text_Short | Transgenic Animal (Non-Rodent) Registration Form |  |

**607**: toxin SOP: 13d entries once per form; a fume hood -> 'outside a hood?' N; section 4 filled

| Code | Column | Expected | Why |
|---|---|---|---|
| 893.1 | dropdown_description | Tetrodotoxin (TTX) | normalized toxin name |
| 903.1 | yes_no | N | a hood is named |
| 914.1 | dropdown_description | Tetrodotoxin (TTX) |  |
| 917.1 | yes_no | Y |  |
| 921.1 | Text | 10% bleach 30 min |  |
| 927.1 | Text_Short | Trained lab staff |  |
| 934.1 | Text | 10% bleach 30 min |  |
| 892 | yes_no | Y |  |
| 911 | Text | Locked cabinet |  |
| 595 | yes_no | Y | section 4A: a toxin SOP exists |
| 505 | Checklist | Biological Toxins |  |
| 679 | Text | 10% bleach 30 min |  |
| 537 | Checklist | Biological Toxins |  |
| 669 | Text | Lab coat, double gloves |  |
| 787.1 | Text_Short | M2200001 |  |
| 799.1 | Text_Short | Biological Toxin Laboratory Standard Operating Procedure |  |
| section 231 | entries | 0 | no sharps |

**608**: toxin SOP with no hood ('N/A'): 'outside a hood?' left blank

| Code | Column | Expected | Why |
|---|---|---|---|
| 903.1 | yes_no | (empty) |  |
| 917.1 | yes_no | (empty) |  |
| 893.1 | dropdown_description | Ricin |  |
| 595 | yes_no | Y |  |

**609**: human cells: 'transgenic mice with human gene inserts?' Yes -> a 13a.1 entry (710) with the BMR species

| Code | Column | Expected | Why |
|---|---|---|---|
| section 212 | entries | 1 |  |
| 710.1 | yes_no | Y |  |
| 478.1 | Text | Mouse |  |

**610**: the same question normalized to No: no 710; the BMR's 13a.1 species entry stays

| Code | Column | Expected | Why |
|---|---|---|---|
| 710.1 | yes_no | (empty) |  |
| 478.1 | Text | Rat |  |

**611**: the SFC form beats the BMR: 2A Q13 row 3 'No' but a viral-vector form is present -> 67 Y

| Code | Column | Expected | Why |
|---|---|---|---|
| 67 | yes_no | Y |  |
| 573 | yes_no | Y |  |
| report | Notes | mentions this form: 'stage 2 gate set by an SFC form' | listed for the team |

**612**: 573 ('any of these?') No when all four gates are No; blank when one is unknown (613)

| Code | Column | Expected | Why |
|---|---|---|---|
| 573 | yes_no | N | 61, 66, 67, 892 all No |

## Rooms and storage

**701**: rooms from the Locations sheet: a cell naming two rooms -> two entries; the same room in two rows -> one entry; storage merged into its room; a storage-only room -> its own entry; device-type gates; equipment checklists on every room

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 4 | 9415, 9420, 512, then the storage-only 9416 |
| 587.1 | single_location | 269:9415 |  |
| 587.2 | single_location | 269:9420 |  |
| 587.3 | single_location | 123:512 |  |
| 587.4 | single_location | 269:9416 |  |
| 328.1 | custom_ddl | Assigned to PI Only | both rows for 9415 say assigned |
| 328.2 | custom_ddl | Assigned to PI Only | 9420 shares row 1's answer |
| 328.3 | custom_ddl | Shared |  |
| 328.4 | custom_ddl | (empty) | storage only: no space question answered |
| 831.1 | Text_Short | Tissue culture ⏎ Freezer room | both rows' words |
| 822.1 | Text | BSL-2 |  |
| 822.2 | Text | BSL-2 |  |
| 337.1 | yes_no | Y | devices in 9415 |
| 343.1 | yes_no | Y | Freezers |
| 360.1 | yes_no | Y | Refrigerators (second device) |
| 344.1 | yes_no | N |  |
| 356.1 | yes_no | N |  |
| 364.1 | yes_no | N | every device typed |
| 834.1 | Text | -80 freezer / cell lines ⏎ Fridge + freezer combo / media |  |
| 835.1 | Text | -80 freezer: Yes ⏎ Fridge + freezer combo: Yes | inventory, one line per device |
| 836.1 | Text | -80 freezer: Yes ⏎ Fridge + freezer combo: Yes |  |
| 345.1 | yes_no | Y | every device locked |
| 346.1 | yes_no | Y |  |
| 337.2 | yes_no | N | 9420 has no device |
| 343.2 | yes_no | (empty) | no device: no gates |
| 337.4 | yes_no | Y |  |
| 356.4 | yes_no | Y | Dewars |
| 343.4 | yes_no | N |  |
| 345.4 | yes_no | N | not locked |
| 346.4 | yes_no | N | 'N' |
| 834.4 | Text | LN2 dewar |  |
| 835.4 | Text | No | one device: just the answer |
| 367.1 | custom_ddl | Long Term | S3 Q3 Yes, on every room |
| 717.1 | Checklist | Sonicator ⏎ Homogenizer ⏎ Vortex | grinding + sonicating, in On Site's order |
| 718.1 | Checklist | Cryostat | sharps Yes |
| 820.1 | Text | Trained by the PI |  |
| 331.1 | Checklist | (empty) | plating No: no BSC |
| 367.2 | custom_ddl | Long Term | S3 Q3 Yes, on every room |
| 717.2 | Checklist | Sonicator ⏎ Homogenizer ⏎ Vortex | grinding + sonicating, in On Site's order |
| 718.2 | Checklist | Cryostat | sharps Yes |
| 820.2 | Text | Trained by the PI |  |
| 331.2 | Checklist | (empty) | plating No: no BSC |
| 367.3 | custom_ddl | Long Term | S3 Q3 Yes, on every room |
| 717.3 | Checklist | Sonicator ⏎ Homogenizer ⏎ Vortex | grinding + sonicating, in On Site's order |
| 718.3 | Checklist | Cryostat | sharps Yes |
| 820.3 | Text | Trained by the PI |  |
| 331.3 | Checklist | (empty) | plating No: no BSC |
| 367.4 | custom_ddl | Long Term | S3 Q3 Yes, on every room |
| 717.4 | Checklist | Sonicator ⏎ Homogenizer ⏎ Vortex | grinding + sonicating, in On Site's order |
| 718.4 | Checklist | Cryostat | sharps Yes |
| 820.4 | Text | Trained by the PI |  |
| 331.4 | Checklist | (empty) | plating No: no BSC |
| 223 | yes_no | N |  |
| 626 | yes_no | Y | 2B Q5 sharps row (stage 1, section 2B) |
| report | Notes | mentions this form: 'centrifugation = Yes' | listed: On Site has no centrifuge option |

**702**: rooms with no On Site building: the lab's entry as written, listed for the team; a corridor named two ways is one place

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 4 | corridor merged with the storage row |
| 587.1 | single_location | Wilson Hall 014 | Locations row with neither code nor room |
| 587.2 | single_location | Off-site warehouse | no Locations row at all |
| 587.3 | single_location | Medical Center North B1302 | a room but no code: the lab's entry, not the room |
| 587.4 | single_location | 23C:3rd Floor Lab Corridor | a building + a place name |
| 343.4 | yes_no | Y | the corridor freezer lands on the corridor entry |
| report | Locations for the team | Wilson Hall 014 |  |
| report | Locations for the team | Off-site warehouse |  |
| report | Locations for the team | Medical Center North B1302 |  |
| report | Locations for the team | 23C:3rd Floor Lab Corridor | no room number: checked by the team |

**703**: the same room written in different case in Q1 and Q2 is one room; a storage cell naming two rooms puts the device in both

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 2 |  |
| 344.1 | yes_no | Y | cold room in V3275 |
| 343.1 | yes_no | Y | freezer in both rooms |
| 343.2 | yes_no | Y |  |
| 344.2 | yes_no | N |  |

**704**: space answers: the option from column 3, the normalized option, unrecognized words, two different answers for one room

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 4 |  |
| 328.1 | custom_ddl | Assigned to PI Only | the answer was in column 3 |
| 328.2 | custom_ddl | Assigned to PI Only | the normalized option beats 'Shared' |
| 328.3 | custom_ddl | (empty) | 'Lab bench' is no option ... |
| 831.3 | Text_Short | Lab bench | ... the words go to 831 |
| 328.4 | custom_ddl | (empty) | Shared and PI-only for the same room: blank |
| report | Notes | mentions this form: 'room with two space answers' | listed |
| report | Notes | mentions this form: 'space assignment not' | listed |

**705**: devices: untyped device -> 'Other' gate with its name; 345 N when one device is unlocked; 346 ignores a blank; the normalized lock answer decides

| Code | Column | Expected | Why |
|---|---|---|---|
| 364.1 | yes_no | Y | an untyped device |
| 364.1 | Text_Short | Incubator | its name |
| 344.1 | yes_no | Y |  |
| 343.1 | yes_no | N |  |
| 345.1 | yes_no | N | Yes + No -> N |
| 346.1 | yes_no | Y | Yes + blank -> Y |
| 835.1 | Text | Incubator: Yes | only the device with an answer |

**706**: shipping 'Not planned' -> N (listed); long-term answer unclear -> 367 blank (listed); the shipping and long-term descriptions sent

| Code | Column | Expected | Why |
|---|---|---|---|
| 223 | yes_no | N |  |
| 332 | Text | Frozen DNA to Emory, monthly | S3 Q5.a -> 332 'Materials to be shipped' |
| 367.1 | custom_ddl | (empty) |  |
| 840.1 | Text | Old viral stocks | S3 Q3.a on every room, like 367 |
| 840.2 | Text | Old viral stocks |  |
| report | Notes | mentions this form: 'shipping 'Not planned' sent as N' |  |
| report | Notes | mentions this form: 'long-term answer not Yes/No' |  |

**707**: shipping 'Yes, occasionally' -> Y; long-term normalized No -> Short Term

| Code | Column | Expected | Why |
|---|---|---|---|
| 223 | yes_no | Y |  |
| 367.1 | custom_ddl | Short Term |  |
| 587.1 | single_location | 200:101 |  |

**708**: a room cell left blank in a filled row: entry without a location, other answers kept

| Code | Column | Expected | Why |
|---|---|---|---|
| 587.1 | single_location | (empty) | nothing written |
| 328.1 | custom_ddl | Shared |  |

**709**: one cell, three kinds of place (each room judged on its own): a room number -> 'Code:Room'; a place name -> 'Code:<name>', listed; no building code -> the lab's entry, listed

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 3 |  |
| 587.1 | single_location | 269:9415 | the room keeps its code although another place in the cell has none |
| 587.2 | single_location | 23C:Freezer farm |  |
| 587.3 | single_location | MRB IV 9415, Freezer farm (MRB III) and MCN B1302 | no code: the lab's entry |
| 328.3 | custom_ddl | Shared | every place of the cell gets the row's answers |
| report | Locations for the team | 23C:Freezer farm | a place name is checked by the team |
| report | Locations for the team | MRB IV 9415, Freezer farm (MRB III) and MCN B1302 |  |

**710**: rows holding only their form and row number are no rows (rooms, storage, SFC tables); SFC rows written out of order are taken in row order

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 1 | the empty room row is no room |
| 337.1 | yes_no | N | the empty storage row is no device |
| section 224 | entries | 1 | the empty transgenic row is no entry |
| 480.1 | Text_Short | Rag1-KO |  |
| 416.1 | Text_Short | First vector | row 1 first, although written second |
| 416.2 | Text_Short | Second vector |  |

**711**: a cell holding only spaces is empty: a space in a yellow column does not hide the original; a row of spaces is no room

| Code | Column | Expected | Why |
|---|---|---|---|
| section 209 | entries | 1 | the row of spaces is no room |
| 223 | yes_no | N | the original 'No' is used |
| 835.1 | Text | Yes |  |
| 718.1 | Checklist | Cryostat | sharps 'Yes' is used |

## Text, numbers and forms

**901**: the lab's text kept: a leading '=', HTML tags, Greek letters, line breaks; runs of spaces collapsed (stage 1); numbers as numbers or as text

| Code | Column | Expected | Why |
|---|---|---|---|
| 18 | Text | =SUM(A1:A2) is a title, not a formula | a leading '=' stays text |
| 28 | Text | Uses β-gal and µL volumes at 37 °C |  |
| 34.1 | Text_Short | <i>Escherichia coli</i> lacZ | HTML tags kept, as in stage 1 |
| 36.1 | Text_Short | line 1 ⏎ line 2 | line breaks kept |
| 106.1 | Number (QC 106 only) | 12 | a number |
| 106.2 | Number (QC 106 only) | (empty) | '12 flasks' is not a number ... |
| 106.2 | Text | 12 flasks | ... so it goes to Text |

**902**: a form with nothing but its number: every section present, nothing filled but constants

| Code | Column | Expected | Why |
|---|---|---|---|
| 744 | yes_no | N | constants are always sent |
| 77 | yes_no | N |  |
| 587 | single_location | (empty) | no rooms: Location Combined once, bare |

**960**: an SFC form whose BMR is not in this batch is left out and listed

| Code | Column | Expected | Why |
|---|---|---|---|
| report | Notes | left out, not in the import | SFC without its BMR |

