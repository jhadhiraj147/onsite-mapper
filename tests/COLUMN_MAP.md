# Where every input column goes

Made by `tests/column_map.py`, which traces each export column of both workbooks through the mapper (a marker in every cell; each cell then blanked, set to Yes, set to No). **Sent** = the cell's text reaches these On Site codes. **Decides** = the cell only decides these codes (a Yes/No, a gate, a tick). **Not sent** = it changes nothing; the reason is from the reviewed list in the same file. The '... normalized' columns are not listed: each one stands in for the column it is next to.

430 columns: 184 sent, 25 decide, 147 not sent.

## BMR workbook

| Sheet | Column | Row | Question | On Site |
|---|---|---|---|---|
| master | s1_q1 |  | Principal Investigator Name: | sent: 2, 3 |
| master | s1_q2 |  | Email: | sent: 5 |
| master | s1_q3 |  | Home Department: | sent: 6 |
| master | s1_q4 |  | Phone: | sent: 7 |
| master | s1_q5 |  | Co-Principal Investigator Name: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q6 |  | Email: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q7 |  | Home Department: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q8 |  | Phone: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q9 |  | Lab Manager/Research Contact Name: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q10 |  | Email: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q11 |  | Home Department: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q12 |  | Phone: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q13 |  | Q1 Please provide a title for your IBC registration. This is the title that will appear on your IBC approval l | sent: 18 |
| master | s1_q14 |  | Q2 The review and voting actions related to your IBC registration will be documented in meeting minutes that w | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q15 |  | Q3 Based on this definition, do your research activities involve the generation or use of recombinant DNA mole | sent: 256 |
| master | s1_q16 |  | Q4 Based on this definition, do your research activities involve the generation or use of gene drive modified  | decides 641, 642, 646, 767 |
| master | s1_q17 |  | Q5 Do you currently hold any CDC or USDA permits for receipt or use of biological specimens or agents? (YES/NO | not sent: S1 Q5 CDC/USDA permits: not in the team's mapping (no On Site question was chosen for it) |
| master | s1_q18 |  | Q5.a If YES, please list these here and attach a copy of the permit to your IBC submission. | not sent: S1 Q5.a permit list: not in the team's mapping (no On Site question was chosen for it) |
| master | s1_q19 |  | Q6 To support World Health Organization and Centers for Disease Control directives, Vanderbilt University rema | not sent: S1 Q6 poliovirus materials: not in the team's mapping (no On Site question was chosen for it) |
| master | s1_q20 |  | Q6.a If YES, please describe poliovirus PIM and storage locations/configurations here. | not sent: S1 Q6.a poliovirus description: not in the team's mapping (no On Site question was chosen for it) |
| master | s2a1_q1 |  | Q1 Provide a non-technical summary of the recombinant and synthetic nucleic acid use of your research program. | sent: 28 |
| master | s2a1_q2 |  | Q2 Is your only use of recombinant and synthetic nucleic acids restricted to the administration of plasmids or | sent: 29 |
| master | s2a1_q3 |  | Q3 Provide a technical description of the RDNA used in your research program. Briefly describe all procedures  | sent: 30 |
| master | s2a1_q4 |  | Q4 What is the maximum volume of genetically modified culture that may be present in one vessel? If your lab w | sent: 31 |
| master | s2a1_q5 |  | Q5 What are the nucleic acid sequences of interest used as inserts for your RDNA activities? Please list all g | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2a1_q6 |  | Q6 For plasmids only, what genetic constructs are used for your RDNA activities? Please list these below. | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2a1_q7 |  | Q7 For replication-incompetent viral vectors only, what genetic constructs are used for your RDNA activities?  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2a1_q8 |  | Q8 Please summarize which genes of interest / pathways (Table 5) will be used in conjunction with viral vector | sent: 369 |
| master | s2a1_q9 |  | Q9 List below any viral vectors listed in Question 7 that will be purchased commercially as premade or ready t | sent: 370; decides 604 |
| master | s2a1_q10 |  | Q10 Does your work (or materials in long-term storage) involve any RDNA (including RDNA that is synthetically  | not sent: 2A Q10 RDNA in long-term storage: not in the team's mapping (no On Site question was chosen for it) |
| master | s2a1_q11 |  | Q10.a If YES, please list or comprehensively describe these nucleic acids. | not sent: 2A Q10.a its description: not in the team's mapping (no On Site question was chosen for it) |
| master | s2a1_q12 |  | Q11 What cells (primary or established cell lines), microbiological agents (bacteria, yeasts, viruses, etc.) o | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2a1_q13 |  | Q12 Which of the above host cells or organisms are cultured in a shaking incubator and where is the shaking in | sent: 30, 59 |
| master | s2a1_q14 |  | Q13 Does your RDNA use include any of the following animal research activities? Please complete the table belo | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2a1_q15 |  | Q14 Aside from live animal research related activities on an IACUC protocol, will your research activities req | sent: 270 |
| master | s2a1_q16 |  | Q14.a If YES, please describe techniques and materials. | not sent: 2A Q14.a techniques and materials: not in the team's mapping (no On Site question was chosen for it) |
| master | s2a1_q17 |  | Q15 What subsection(s) of the NIH Guidelines applies to your RDNA use and what biosafety level do you believe  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q1 |  | Q1 Please provide a brief but detailed description of your research activities (50-100 words) involving the in | sent: 78 |
| master | s2b_q2 |  | Q2 Please complete the following table regarding all infectious agents (including those you have modified) to  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q3 |  | Q3 Could any of the planned research activities involving infectious agents result in the following outcomes? | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q4 |  | Q4 Will your lab be generating liquid cultures of any agents listed above? (YES/NO) | sent: 102 |
| master | s2b_q5 |  | Q4.a If YES, complete the table below. When completing this section, please add or delete rows to tables as ne | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q6 |  | Q5 Will your in vitro procedures involving agents or specimens containing agents include any of the following? | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q7 |  | Q6 Please complete the table below to capture any locations (other than cores) where equipment shared with oth | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q8 |  | Q7 Will any viable infected materials be submitted or taken to a core or shared resource facility for procedur | not sent: 2B Q7 materials taken to a core (its table 2B Q7.a is sent): not in the team's mapping (no On Site question was chosen for it) |
| master | s2b_q9 |  | Q7.a If YES, complete the table below. When completing this section, please add or delete rows to tables as ne | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2b_q10 |  | Q8 What infectious agents will be used on animal protocols? (If none, indicate N/A in table.) | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2c_q1 |  | Q1 Please provide a brief but detailed description of your research activities (50-100 words) involving biolog | sent: 133, 306 |
| master | s2c_q2 |  | Q2 Which biological toxins are you using in your research? Please complete the table to characterize your mate | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2c_q3 |  | Q3 What toxins will be used on animal protocols? (If none, indicate N/A in table.) | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2c_q4 |  | Q4 Will any biological toxins requiring a toxin safety plan be submitted or taken to a core or shared resource | sent: 145 |
| master | s2c_q5 |  | Q4.a If YES, complete the table below. When completing this section, please add or delete rows to tables as ne | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2c_q6 |  | Q5 TO BE COMPLETED ONLY IF THE TOXIN IN USE IS A SELECT AGENT: Could any of the planned research activities in | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2d_q1 |  | Q1 Please provide a brief description of your research activities (50-100 words) involving human-derived fluid | sent: 160 |
| master | s2d_q2 |  | Q2 Is your use of the human-derived materials described in #1 limited to only the use of human clinical sample | sent: 161 |
| master | s2d_q3 |  | Q3 Are any of the human-derived materials described in #1 obtained from subjects participating in an infectiou | sent: 162, 291, 566 |
| master | s2d_q4 |  | Q4 Are you using viable/unfixed human-derived materials (other than cells) in your research? (YES/NO) | sent: 163 |
| master | s2d_q5 |  | Q4.a If yes, please complete the following table. When completing this question, please add or delete rows to  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2d_q6 |  | Q5 Are you using sharp devices (i.e., needles, blades) for any procedures (other than animal procedures on an  | sent: 293 |
| master | s2d_q7 |  | Q5.a If yes, please complete the following table. Please remember to include Pasteur pipettes, capillary tubes | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2d_q8 |  | Q6 Are you using human cells for activities that do NOT involve introduction of new recombinant DNA? (YES/NO) | sent: 294 |
| master | s2d_q9 |  | Q6.a If yes, please complete the following table. Cells that have been genetically modified but not generated  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2d_q10 |  | Q7 Will any viable human-derived materials be submitted or taken to a core or shared resource facility for pro | sent: 182, 677 |
| master | s2d_q11 |  | Q7.a If YES, complete the table below. When completing this section, please add or delete rows to tables as ne | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2e_q1 |  | Q1 Please provide a brief but detailed description of your research use of these materials (50-100 words), inc | sent: 186 |
| master | s2e_q2 |  | Q2 What biologically-viable non-human primate-derived materials are you using in your research? Please complet | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2e_q3 |  | Q3 Will any sharp devices (i.e., needles, blades) be required for bench procedures involving the materials abo | sent: 287 |
| master | s2e_q4 |  | Q3.a If yes, please complete the following table. When completing this question, please add or delete rows to  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2e_q5 |  | Q4 Will any viable macaque-derived materials be submitted or taken to a core or shared resource facility for p | sent: 199 |
| master | s2e_q6 |  | Q4.a If YES, complete the table below. When completing this section, please add or delete rows to tables as ne | not sent: the table's row count (the table's own rows are traced separately) |
| master | s3_q1 |  | Q1 Where will your team be manipulating biological materials and who manages the space? Please list all locati | not sent: the table's row count (the table's own rows are traced separately) |
| master | s3_q2 |  | Q2 Where are your actively used biological materials stored (i.e., freezers/walk-in freezers, cold rooms, liqu | not sent: the table's row count (the table's own rows are traced separately) |
| master | s3_q3 |  | Q3 Do you have any biological materials in long term storage that are not actively used and not captured in Se | decides 367 |
| master | s3_q4 |  | Q3.a If yes, please describe the nature of these materials in the box below. Include the agent name, storage c | sent: 840 |
| master | s3_q5 |  | Q4 Will your lab members be using any of the following cutting devices in conjunction with viable biological m | not sent: the table's row count (the table's own rows are traced separately) |
| master | s3_q6 |  | Q5 Will your lab be shipping any biological materials? (YES/NO) | decides 223 |
| master | s3_q7 |  | Q5.a If YES, describe: materials to be shipped, how frequently shipments will occur, whether the shipments are | sent: 332 |
| s2a1_q5 | c1 |  | Name of insert DNA | sent: 34 |
| s2a1_q5 | c2 |  | Representative of gene family or group? (Y/N) | sent: 35 |
| s2a1_q5 | c3 |  | Genus & Species origin of insert DNA | sent: 36 |
| s2a1_q5 | c4 |  | Name and function of expressed protein or gene target | sent: 37 |
| s2a1_q5 | c5 |  | Is gene of interest expressed, modified, or knocked-down | sent: 38 |
| s2a1_q6 | c1 |  | Name of plasmid backbone | sent: 40 |
| s2a1_q6 | c2 |  | Type of plasmid (e.g., shuttle vector, expression plasmid, etc.) | sent: 41 |
| s2a1_q6 | c3 |  | Description of promoter activity and/or expression pattern (e.g. constitutive, dox inducible, tissue specific, | sent: 43 |
| s2a1_q6 | c4 |  | List any other genes present that will be expressed (e.g., antibiotic resistance / fluorescent reporters) | sent: 44 |
| s2a1_q7 | c1 |  | Name of viral vector construct / component | sent: 46 |
| s2a1_q7 | c2 |  | Class of viral vector (e.g., AAV, adenoviral, lentiviral*, baculoviral, packaging vector, etc.)*Include genera | sent: 47 |
| s2a1_q7 | c3 |  | Host range (e.g. murine-only, human-only, mammalian, etc.) | sent: 48 |
| s2a1_q7 | c4 |  | List any other genes present that will be expressed (e.g., antibiotic resistance / fluorescent reporters) | sent: 50 |
| s2a1_q7 | c5 |  | Description of promoter activity and/or expression pattern (e.g. constitutive, dox inducible, tissue specific, | sent: 51 |
| s2a1_q12 | c1 |  | Name of host cells or invertebrate organism | sent: 56 |
| s2a1_q12 | c2 |  | Genus and Species origin of host cells | sent: 57 |
| s2a1_q12 | c3 |  | Special features/roles of host cells or organism (Examples: tumor-forming, viral packaging line, attenuated st | sent: 58 |
| s2a1_q14 | c2 | 1 | YES/NO | sent: 61 |
| s2a1_q14 | c3 | 1 | Species, if applicable | sent: 478; decides 378, 379, 380, 381, 382, 383, 710, 806, 807, 818, 828, 829, 842, 843, 844, 845 |
| s2a1_q14 | c4 | 1 | Animal protocol(s) number, if applicable | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c5 | 1 | If YES, did your lab generate the RDNA? | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c2 | 2 | YES/NO | sent: 66 |
| s2a1_q14 | c3 | 2 | Species, if applicable | sent: 413 |
| s2a1_q14 | c4 | 2 | Animal protocol(s) number, if applicable | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c5 | 2 | If YES, did your lab generate the RDNA? | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c2 | 3 | YES/NO | sent: 67, 791 |
| s2a1_q14 | c3 | 3 | Species, if applicable | sent: 423 |
| s2a1_q14 | c4 | 3 | Animal protocol(s) number, if applicable | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c5 | 3 | If YES, did your lab generate the RDNA? | not sent: 2A Q13 animal table, columns 4-5: not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c2 | 4 | YES/NO | decides 68, 571 |
| s2a1_q14 | c3 | 4 | Species, if applicable | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c4 | 4 | Animal protocol(s) number, if applicable | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c5 | 4 | If YES, did your lab generate the RDNA? | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c2 | 5 | YES/NO | decides 68, 571 |
| s2a1_q14 | c3 | 5 | Species, if applicable | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c4 | 5 | Animal protocol(s) number, if applicable | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q14 | c5 | 5 | If YES, did your lab generate the RDNA? | not sent: 2A Q13 rows 4-5 (only their Yes/No is used): not in the team's mapping (no On Site question was chosen for it) |
| s2a1_q17 | c1 |  | Activity | sent: 71 |
| s2a1_q17 | c2 |  | Applicable Activity Reference from Section III of NIHG (use link above) | sent: 72 |
| s2a1_q17 | c3 |  | BSL Recommended in NIHG | sent: 73 |
| s2b_q2 | c1 |  | Genus/species and strain if applicable | sent: 575 |
| s2b_q2 | c2 |  | Common name/infectious disease caused | sent: 81 |
| s2b_q2 | c3 |  | Host range for infection(rodent only, mammalian, etc.) | sent: 82 |
| s2b_q2 | c4 |  | Infectious dose and route of exposure (if known) | sent: 83 |
| s2b_q2 | c5 |  | Significant features of the strain in use that impact exposure risk (e.g. antibiotic resistance, non-native sp | sent: 84 |
| s2b_q3 | c2 | 1 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 1 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 2 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 2 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 3 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 3 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 4 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 4 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 5 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 5 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 6 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 6 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 7 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 7 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 8 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 8 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c2 | 9 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q3 | c3 | 9 | If YES, which agent(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2b_q5 | c1 |  | Agent to be cultured | sent: 575 |
| s2b_q5 | c2 |  | Maximum volume to be cultured in one vessel | sent: 105 |
| s2b_q5 | c3 |  | Maximum number of vessels cultured at one time | sent: 106 |
| s2b_q5 | c4 |  | Will glass vessels be used for culturing steps? | sent: 107 |
| s2b_q5 | c5 |  | Maximum concentration of processed agent | sent: 108 |
| s2b_q6 | c2 | Use of sharps (needles, blad | Yes/No | sent: 626; decides 718 |
| s2b_q6 | c3 | Use of sharps (needles, blad | If yes, describe safety measures implemented to reduce exposure risk. | sent: 820 |
| s2b_q6 | c2 | Tissue collection | Yes/No | not sent: 2B Q5 row 'Tissue collection': no On Site equipment option for it |
| s2b_q6 | c3 | Tissue collection | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 row 'Tissue collection': no On Site equipment option for it |
| s2b_q6 | c2 | Grinding or homogenizing | Yes/No | decides 717 |
| s2b_q6 | c3 | Grinding or homogenizing | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 column 3 of this row: only the sharps row's is sent (820) |
| s2b_q6 | c2 | Plating or transferring cult | Yes/No | decides 331 |
| s2b_q6 | c3 | Plating or transferring cult | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 column 3 of this row: only the sharps row's is sent (820) |
| s2b_q6 | c2 | Shaking incubation | Yes/No | decides 717 |
| s2b_q6 | c3 | Shaking incubation | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 column 3 of this row: only the sharps row's is sent (820) |
| s2b_q6 | c2 | Sonicating or vortexing | Yes/No | decides 717 |
| s2b_q6 | c3 | Sonicating or vortexing | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 column 3 of this row: only the sharps row's is sent (820) |
| s2b_q6 | c2 | Centrifugation | Yes/No | not sent: 2B Q5 centrifugation: no On Site 'Centrifuge' option (listed in the report) |
| s2b_q6 | c3 | Centrifugation | If yes, describe safety measures implemented to reduce exposure risk. | not sent: 2B Q5 column 3 of this row: only the sharps row's is sent (820) |
| s2b_q7 | c1 |  | Activity Description | not sent: 2B Q6 shared equipment outside cores: not in the team's mapping (no On Site question was chosen for it) |
| s2b_q7 | c2 |  | Shared Equipment | not sent: 2B Q6 shared equipment outside cores: not in the team's mapping (no On Site question was chosen for it) |
| s2b_q7 | c3 |  | Location (Room/Building) | not sent: 2B Q6 shared equipment outside cores: not in the team's mapping (no On Site question was chosen for it) |
| s2b_q7 | c4 |  | Agents | not sent: 2B Q6 shared equipment outside cores: not in the team's mapping (no On Site question was chosen for it) |
| s2b_q9 | c1 |  | Agent/Biomaterial Format | sent: 575 |
| s2b_q9 | c2 |  | Core/Shared Resource | sent: 624 |
| s2b_q9 | c3 |  | Procedure | sent: 723 |
| s2b_q9 | c4 |  | Performed by lab or core personnel? | not sent: 2B Q7.a 'performed by lab or core personnel': not in the team's mapping (no On Site question was chosen for it) |
| s2b_q10 | c1 |  | Agent | sent: 128 |
| s2b_q10 | c2 |  | IACUC protocol # | sent: 129 |
| s2b_q10 | c3 |  | Species | sent: 130 |
| s2c_q2 | c1 |  | Toxin Name and source organism | not sent: 2C Q2 toxin name: only lines the row up with 2C Q4.a (whose name is 146); the team's mapping sends no name from 2C Q2 |
| s2c_q2 | c2 |  | LD50 (µg/kg) including route of exposure and species) | sent: 308 |
| s2c_q2 | c3 |  | Toxin safety plan applicable? (Yes/No) | not sent: 2C Q2 'toxin safety plan applicable?': not in the team's mapping (no On Site question was chosen for it) |
| s2c_q2 | c4 |  | Vendor and product number (Example: Sigma, D0564) | sent: 310, 618 |
| s2c_q2 | c5 |  | Acquisition quantity and format? (example: 1 mg purified toxin in glass septum vial) | sent: 311 |
| s2c_q3 | c1 |  | Toxin Name | not sent: 2C Q3 toxins on animal protocols: not in the team's mapping (no On Site question was chosen for it) |
| s2c_q3 | c2 |  | IACUC protocol #’s | not sent: 2C Q3 toxins on animal protocols: not in the team's mapping (no On Site question was chosen for it) |
| s2c_q3 | c3 |  | Species to be administered to | not sent: 2C Q3 toxins on animal protocols: not in the team's mapping (no On Site question was chosen for it) |
| s2c_q5 | c1 |  | Biotoxin & concentration | sent: 146 |
| s2c_q5 | c2 |  | Core/Shared Resource | sent: 579 |
| s2c_q5 | c3 |  | Procedure | sent: 148 |
| s2c_q5 | c4 |  | Performed by lab or core personnel? | sent: 149 |
| s2c_q6 | c2 | 1 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 1 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 2 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 2 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 3 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 3 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 4 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 4 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 5 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 5 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 6 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 6 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c2 | 7 | YES or NO | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2c_q6 | c3 | 7 | If YES, which toxin(s)? | not sent: feeds section 6 (PI Acknowledgment), which is sent empty (27 Oct decision) |
| s2d_q5 | c1 |  | What kind of body fluid or tissue? | sent: 164 |
| s2d_q5 | c2 |  | From whom were these materials acquired? (Name and institution or affiliation) | sent: 165 |
| s2d_q5 | c3 |  | What will the body fluid or tissue be used for? | sent: 166 |
| s2d_q7 | c1 |  | Sharp device description (needle, scalpel, scissors, etc.) | sent: 609 |
| s2d_q7 | c2 |  | Manufacturer & Product name and/or catalog number (Ex: BD U-100) | sent: 610 |
| s2d_q7 | c3 |  | Description of use (ex: trimming tissue) | sent: 611 |
| s2d_q7 | c4 |  | Is this a safety engineered sharp? (YES/NO) If NO, see note below. | sent: 612, 613 |
| s2d_q9 | c1 |  | Name of cell line | sent: 174 |
| s2d_q9 | c2 |  | Tissue of origin | sent: 175 |
| s2d_q9 | c3 |  | Are the cells genetically modified? (Y/N) | sent: 176 |
| s2d_q9 | c4 |  | If Yes, what is the modification? | sent: 176 |
| s2d_q9 | c5 |  | In vitro procedure description (e.g. assay, protein purification, microscopy, etc.) | sent: 177 |
| s2d_q9 | c6 |  | Administered on an IACUC protocol? (Y/N) | sent: 178 |
| s2d_q11 | c1 |  | Biomaterial Format (i.e., cells, tissues, body fluids) | sent: 182, 677 |
| s2d_q11 | c2 |  | Core/Shared Resource | sent: 182, 677 |
| s2d_q11 | c3 |  | Procedure | sent: 182, 677 |
| s2d_q11 | c4 |  | Performed by lab or core personnel? | sent: 183, 678 |
| s2e_q2 | c1 |  | Genus/species of source materials | sent: 188 |
| s2e_q2 | c2 |  | What kind of materials (cells, tissues, body fluid)? | sent: 189 |
| s2e_q2 | c3 |  | Who (name/institution) did you acquire the materials from? | sent: 190 |
| s2e_q2 | c4 |  | If the materials were acquired from a Vanderbilt IACUC protocol, list the protocol number. | sent: 191 |
| s2e_q4 | c1 |  | Sharp device description (needle, scalpel, scissors, etc.) | sent: 609 |
| s2e_q4 | c2 |  | Manufacturer & Product name and/or catalog number (Ex: BD U-100) | sent: 610 |
| s2e_q4 | c3 |  | Description of use (ex: trimming tissue) | sent: 611 |
| s2e_q6 | c1 |  | Biomaterial Format (i.e., cells, tissues, body fluids) | sent: 199 |
| s2e_q6 | c2 |  | Core/Shared Resource | sent: 199, 636 |
| s2e_q6 | c3 |  | Procedure | sent: 199 |
| s2e_q6 | c4 |  | Performed by lab or core personnel? | sent: 200 |
| s3_q1 | c1 |  | Room and Building | sent: 587 |
| s3_q1 | c2 |  | Space Assignment(assigned to PI only, departmental resource, shared with collaborator, other) | sent: 831 |
| s3_q1 | c3 |  | If space is not assigned to PI, who manages access to the space? | sent: 831 |
| s3_q1 | c4 |  | Briefly describe all biomaterials handled in each space (i.e., human clinical samples, murine tissue, non-path | sent: 822 |
| s3_q2 | c1 |  | Storage Device Description | sent: 364, 834 |
| s3_q2 | c2 |  | Location (Room & Building) | sent: 587 |
| s3_q2 | c3 |  | Is storage device, lab or room where device is located locked? (Y/N) | decides 345 |
| s3_q2 | c4 |  | Is device shared with other labs? (Y/N) | not sent: S3 Q2 'is the device shared with other labs?': not in the team's mapping (no On Site question was chosen for it) |
| s3_q2 | c5 |  | What kind of bio-materials are stored in device? | sent: 834 |
| s3_q2 | c6 |  | Inventory of materials available? (Y/N) | sent: 835, 836; decides 346 |
| s3_q5 | c2 | 1 | YES or NO | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c3 | 1 | If YES, where is the device located and who owns it? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c4 | 1 | Who provides training/qualification? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c5 | 1 | What biological materials are being cut? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c2 | 2 | YES or NO | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c3 | 2 | If YES, where is the device located and who owns it? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c4 | 2 | Who provides training/qualification? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c5 | 2 | What biological materials are being cut? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c2 | 3 | YES or NO | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c3 | 3 | If YES, where is the device located and who owns it? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c4 | 3 | Who provides training/qualification? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c5 | 3 | What biological materials are being cut? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c2 | 4 | YES or NO | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c3 | 4 | If YES, where is the device located and who owns it? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c4 | 4 | Who provides training/qualification? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |
| s3_q5 | c5 | 4 | What biological materials are being cut? | not sent: S3 Q4 cutting devices: not in the team's mapping (no On Site question was chosen for it) |

## SFC workbook

| Sheet | Column | Row | Question | On Site |
|---|---|---|---|---|
| master | s1_q1 |  | Principal Investigator: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q2 |  | Species: | sent: 423, 747, 770; decides 713, 714, 746, 748, 750, 751, 752, 753, 754, 755, 756, 757, 758, 759, 760, 761, 762, 763, 769, 773, 774, 775, 776, 777, 778, 779, 780, 781, 782, 783, 784, 785 |
| master | s1_q3 |  | IACUC protocol # (s): | sent: 758, 780, 787; decides 799 |
| master | s1_q4 |  | Housing Location/Facility: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q5 |  | IBC registration #: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q6 |  | Original form prepared by/Date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q7 |  | Latest revision date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s1_q8 |  | Q1 Does your model employ the use of animals that would require modification of commonly used handling/restrai | decides 237 |
| master | s1_q9 |  | Q1.a If yes, explain. | sent: 237 |
| master | s1_q10 |  | Q2 Is there any potential for shedding of the viral vectors through secretions or excretions of the animals? | decides 238, 713, 756 |
| master | s1_q11 |  | Q2.a If yes, explain. | sent: 238, 714, 757 |
| master | s1_q12 |  | Q3 In the table below, list all viral vectors to be administered. | not sent: the table's row count (the table's own rows are traced separately) |
| master | s1_q13 |  | Q4 Please describe the secondary containment transport system to be used. | not sent: S1 Q4 secondary containment transport: not in the team's mapping (no On Site question was chosen for it) |
| master | s1_q14 |  | Q5 Please complete the table below for all sharp devices (other than scissors or forceps) to be used on the an | not sent: the table's row count (the table's own rows are traced separately) |
| master | s1_q15 |  | Q6 Please complete the table below to describe the containment practices that your procedures will employ. | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2_q1 |  | Principal Investigator: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s2_q2 |  | Species: | sent: 413 |
| master | s2_q3 |  | IACUC protocol # (s): | sent: 787; decides 799 |
| master | s2_q4 |  | Housing Location/Facility: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s2_q5 |  | IBC registration #: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s2_q6 |  | Original form prepared by/Date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s2_q7 |  | Latest revision date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s2_q8 |  | Q1 What form of cancer (and/or what disease process) is being studied using the models listed on this form? | sent: 459 |
| master | s2_q9 |  | Q2 Does your model employ the use of transgenic mice that contain human gene inserts? | decides 378, 379, 380, 381, 382, 383, 478, 710, 806, 807, 818, 828, 829, 842, 843, 844, 845 |
| master | s2_q10 |  | Q2.a If YES, briefly describe the modification. | not sent: S2 Q3: not in the team's mapping (no On Site question was chosen for it) |
| master | s2_q11 |  | Q3 Are any of the cells to be administered from sources known or suspected to be infected with bloodborne path | not sent: S2 Q3.a: not in the team's mapping (no On Site question was chosen for it) |
| master | s2_q12 |  | Q3.a If YES, provide details. | not sent: S2 Q4: not in the team's mapping (no On Site question was chosen for it) |
| master | s2_q13 |  | Q4 In the table below, list all human cells to be administered. (If using unmodified cells, simply state "N/A" | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2_q14 |  | Q5 Please describe the secondary containment transport system to be used. | not sent: S2 Q5 secondary containment transport: not in the team's mapping (no On Site question was chosen for it) |
| master | s2_q15 |  | Q6 Please complete the table below for all sharp devices (other than scissors or forceps) to be used on the an | not sent: the table's row count (the table's own rows are traced separately) |
| master | s2_q16 |  | Q7 Please complete the table below to describe the containment practices that your procedures will employ. | not sent: the table's row count (the table's own rows are traced separately) |
| master | s3_q1 |  | Principal Investigator: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s3_q2 |  | Prepared by/date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s3_q3 |  | IACUC number(s): | sent: 787; decides 799 |
| master | s3_q4 |  | IBC Number: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s3_q5 |  | Hazardous agent approval #: (to be completed by BSO) | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s3_q6 |  | Species: | sent: 413 |
| master | s3_q7 |  | Cell preparation location: | not sent: S3 Q2: not in the team's mapping (no On Site question was chosen for it) |
| master | s3_q8 |  | Housing location: | not sent: S3 Q3: not in the team's mapping (no On Site question was chosen for it) |
| master | s3_q9 |  | Q1 Cell description | not sent: the table's row count (the table's own rows are traced separately) |
| master | s4_q1 |  | Procedure title: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s4_q2 |  | Latest validation/verification completed by/date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s4_q3 |  | Validation/verification description: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s4_q4 |  | Name Biological Toxin/Venom: | sent: 893, 914 |
| master | s4_q5 |  | Vendor Name: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q6 |  | Product ID/Catalog Number: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q7 |  | Animal protocol # (if applicable): | sent: 787; decides 799 |
| master | s4_q8 |  | Storage Location (Room#/Building): | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q9 |  | Location where material will be handled: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q10 |  | Principal Investigator: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q11 |  | Department: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q12 |  | Phone: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q13 |  | Email: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q14 |  | Toxin Mentor: | sent: 927 |
| master | s4_q15 |  | Title: | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q16 |  | Q1 Who will be handling this material? The following lab personnel are authorized toxin users and acknowledge  | not sent: the table's row count (the table's own rows are traced separately) |
| master | s4_q17 |  | Q2 Basic Description of Research Use of Materials Provide a brief summary of the proposed use of toxin for you | sent: 911 |
| master | s4_q18 |  | Q3 Where is the toxin located and how is it secured? | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q19 |  | Q4 Where is the inventory log and when does it need to be completed? | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q20 |  | Q5 Which hood or BSC is designated for toxin use? | decides 903, 917 |
| master | s4_q21 |  | Q6 How is the toxin secondarily contained to prevent a spill? | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q22 |  | Q7 What surface decontaminant can be used for treating surfaces that may have been contaminated with toxin? Ho | sent: 679, 921, 934; decides 931, 932, 933, 935, 936, 937, 938, 940, 941, 942, 943 |
| master | s4_q23 |  | Q8 What personal protective equipment must be worn, for what tasks, and where do you get it? | sent: 669 |
| master | s4_q24 |  | Q9 What sharps will need to be used for this procedure? | sent: 609, 611; decides 610, 612, 613, 614 |
| master | s4_q25 |  | Q10 What specific safe sharps handling techniques apply to this procedure? | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q26 |  | Q11 How is solid, non-sharps waste to be collected and treated for disposal? (Waste will either be treated by  | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q27 |  | Q12 Are there specific post-exposure actions to be followed as prescribed by Occupational Health? If YES, what | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q28 |  | Q13 SUPPLIES NEEDED FOR PROCEDURE (Include or reference safety supplies mentioned in previous sections) | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q29 |  | Q14 SET-UP & PRE-CHECKS (This should include safety practice actions such as advance notification of lab staff | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q30 |  | Q15 PROCEDURAL STEPS | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q31 |  | Q16 CLEAN-UP & RECORDKEEPING (Include waste collection, area decon, inventory records, etc.) | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s4_q32 |  | Q17 PRINCIPAL INVESTIGATOR ACKNOWLEDGEMENT OF RESPONSIBILITIES RELATED TO SELECT AGENT TOXIN POSSESSION Princi | not sent: toxin SOP: not in the team's mapping (no On Site question was chosen for it) |
| master | s5_q1 |  | Principal Investigator: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s5_q2 |  | Prepared by/date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s5_q3 |  | IACUC number(s): | sent: 486, 787; decides 799 |
| master | s5_q4 |  | IBC Number: | not sent: S5 Q2: not in the team's mapping (no On Site question was chosen for it) |
| master | s5_q5 |  | Q1 Transgenic rodent description | not sent: the table's row count (the table's own rows are traced separately) |
| master | s6_q1 |  | Principal Investigator: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s6_q2 |  | Prepared by/date: | not sent: form header (names, contacts, dates): not in the team's mapping |
| master | s6_q3 |  | IACUC number(s): | sent: 433, 440, 495, 787; decides 799 |
| master | s6_q4 |  | IBC Number: | not sent: S6 Q2: not in the team's mapping (no On Site question was chosen for it) |
| master | s6_q5 |  | Q1 Transgenic animal description | not sent: the table's row count (the table's own rows are traced separately) |
| master | s8_q1 |  | MDM Description: | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q2 |  | Prepared by/date: | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q3 |  | Corresponds to SOP: | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q4 |  | Reviewed by/date: | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q5 |  | Q1 1. Macaque-derived materials (MDM) should be shipped or delivered directly to the lab where they will be st | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q6 |  | Q2 2. If the package will be immediately stored as delivered, the person handling the package should verify th | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q7 |  | Q3 3. If the package will be opened before storage: a. The area where the package will be handled should be po | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q8 |  | Q4 1.a. The area where the work will occur should be posted with “Herpes B Risk” signage. Equipment level post | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q9 |  | Q5 1.b. Action should be taken to assure that the sink and eyewash are accessible and functional. The team sho | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q10 |  | Q6 1.c. Persons who will perform work with MDM should prepare the biosafety cabinet or dedicated bench area th | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q11 |  | Q7 1.d. Prior to retrieving MDM from storage, persons who will handle these materials should inspect and don a | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q12 |  | Q8 2. Aerosol generating activities need to be carried out in a biosafety cabinet unless otherwise approved by | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q13 |  | Q9 3. Primary containers of MDM should be closed and secondarily contained for movement from one workstation t | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q14 |  | Q10 4. Sharps should be eliminated if possible. When necessary, sharps designed to minimize handling steps wil | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q15 |  | Q11 5. Glass devices should be eliminated if possible. Plastic or Teflon-coated alternatives are less likely t | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q16 |  | Q12 6. Solid, non-sharps waste generated during MDM processing (including tissue residues) will be collected i | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q17 |  | Q13 7. Whole tissues, organs or anatomical parts must be collected separately, double-bagged and stored in a l | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q18 |  | Q14 8. All procedure consumables including PPE and wipes used in disinfection should be collected and discarde | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q19 |  | Q15 9. At the conclusion of procedures, all surfaces and items that came in contact with MDM should be cleaned | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| master | s8_q20 |  | Q16 10. Once MDM work is complete and the area thoroughly disinfected, the biohazard bag of consumables should | not sent: S8 MDM procedures: no On Site mapping (accepted 1 Dec 2026) |
| s1_q12 | c1 |  | Protocol # | sent: 415 |
| s1_q12 | c2 |  | Name of viral vector construct | sent: 416 |
| s1_q12 | c3 |  | Plasmid or viral vector backbone (i.e., pLenti6, Stratagene) | not sent: S1 vector table column 3: not in the team's mapping (no On Site question was chosen for it) |
| s1_q12 | c4 |  | Name & function of inserted DNA | sent: 419, 755, 779 |
| s1_q12 | c5 |  | Is backbone replication deficient? (Y/N) | decides 420 |
| s1_q12 | c6 |  | Was the vector made in your lab? (Y/N) | sent: 753, 776 |
| s1_q12 | c7 |  | Method of administration | sent: 422 |
| s1_q14 | c1 |  | Device Description (include brand, name and product #) | sent: 609, 610 |
| s1_q14 | c2 |  | Procedural use | sent: 611 |
| s1_q14 | c3 |  | Self-shielding | decides 612 |
| s1_q14 | c4 |  | Luer-lock | decides 612 |
| s1_q14 | c5 |  | Fixed needle | decides 612 |
| s1_q14 | c6 |  | Fixed blade | decides 612 |
| s1_q14 | c7 |  | Other | decides 612 |
| s1_q14 | c8 |  | If device is NOT self-shielding, please provide rationale/necessity for use of device configuration selected. | sent: 613 |
| s1_q15 | c2 | Where will viral vector admi | Vector Administration | not sent: where the animals are dosed: a User Defined Location in On Site, not sent (stage 2 rule) |
| s1_q15 | c3 | Where will viral vector admi | Cell/tissue Harvest | not sent: where the animals are harvested: a User Defined Location in On Site, not sent (stage 2 rule) |
| s1_q15 | c2 | Is this location in the DAC  | Vector Administration | not sent: S1 'in the DAC or the lab?' for dosing: no On Site question (harvest: 474) |
| s1_q15 | c3 | Is this location in the DAC  | Cell/tissue Harvest | sent: 474 |
| s1_q15 | c2 | Will you be using a BSC? (YE | Vector Administration | sent: 471, 760, 782, 793; decides 663, 792 |
| s1_q15 | c3 | Will you be using a BSC? (YE | Cell/tissue Harvest | sent: 477, 760, 782; decides 475 |
| s1_q15 | c2 | What disinfectant will you b | Vector Administration | sent: 470 |
| s1_q15 | c3 | What disinfectant will you b | Cell/tissue Harvest | sent: 476 |
| s1_q15 | c2 | If a BSC will not be used, p | Vector Administration | sent: 471, 760, 782, 793 |
| s1_q15 | c3 | If a BSC will not be used, p | Cell/tissue Harvest | sent: 477, 760, 782 |
| s2_q13 | c1 |  | Protocol # | not sent: S2 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s2_q13 | c2 |  | Cell name AND tissue source | sent: 404, 405 |
| s2_q13 | c3 |  | Route of administration | sent: 406, 827 |
| s2_q13 | c4 |  | Dose | not sent: S2 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s2_q13 | c5 |  | Vector/ Construct backbone | not sent: S2 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s2_q13 | c6 |  | Name & function of insert | sent: 410, 411 |
| s2_q13 | c7 |  | Who modified the cells? | not sent: S2 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s2_q15 | c1 |  | Device Description (include brand, name and product #) | sent: 609, 610 |
| s2_q15 | c2 |  | Procedural use | sent: 611 |
| s2_q15 | c3 |  | Self-shielding | decides 612 |
| s2_q15 | c4 |  | Luer-lock | decides 612 |
| s2_q15 | c5 |  | Fixed needle | decides 612 |
| s2_q15 | c6 |  | Fixed blade | decides 612 |
| s2_q15 | c7 |  | Slip-Tip | decides 612 |
| s2_q15 | c8 |  | Rationale – to be completed if device is NOT self-shielding OR if a slip-tip must be used. | sent: 613 |
| s2_q16 | c2 | Where will cell administrati | In vivo cell administration | not sent: where the animals are dosed: a User Defined Location in On Site, not sent (stage 2 rule) |
| s2_q16 | c3 | Where will cell administrati | Cell/tissue Harvest (Terminal Procedures) | not sent: where the animals are harvested: a User Defined Location in On Site, not sent (stage 2 rule) |
| s2_q16 | c2 | Is this location in the DAC  | In vivo cell administration | sent: 449 |
| s2_q16 | c3 | Is this location in the DAC  | Cell/tissue Harvest (Terminal Procedures) | sent: 455 |
| s2_q16 | c2 | Will you be using a BSC? (YE | In vivo cell administration | sent: 658, 709, 804; decides 656, 803 |
| s2_q16 | c3 | Will you be using a BSC? (YE | Cell/tissue Harvest (Terminal Procedures) | sent: 458; decides 456 |
| s2_q16 | c2 | What disinfectant will you b | In vivo cell administration | sent: 451 |
| s2_q16 | c3 | What disinfectant will you b | Cell/tissue Harvest (Terminal Procedures) | sent: 457 |
| s2_q16 | c2 | If a BSC will not be used, p | In vivo cell administration | sent: 658, 709, 804 |
| s2_q16 | c3 | If a BSC will not be used, p | Cell/tissue Harvest (Terminal Procedures) | sent: 458 |
| s3_q9 | c1 |  | Protocol # | not sent: S3 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s3_q9 | c2 |  | Name of modified cells and species of origin | sent: 404, 405 |
| s3_q9 | c3 |  | Method of modification (See list below table) | not sent: S3 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s3_q9 | c4 |  | Name of vector backbone used for modification | not sent: S3 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s3_q9 | c5 |  | Were the modified cells made in your lab? (Y/N) | not sent: S3 cell table: not in the team's mapping (no On Site question was chosen for it) |
| s3_q9 | c6 |  | Name & function of inserted DNA | sent: 410, 411 |
| s3_q9 | c7 |  | Method of administration (See list below table) | sent: 406, 827 |
| s4_q16 | c1 |  | Lab Personnel Name | not sent: toxin SOP table: not in the team's mapping (no On Site question was chosen for it) |
| s4_q16 | c2 |  | Personnel ID Number | not sent: toxin SOP table: not in the team's mapping (no On Site question was chosen for it) |
| s4_q16 | c3 |  | Signature | not sent: toxin SOP table: not in the team's mapping (no On Site question was chosen for it) |
| s5_q5 | c1 |  | Name of Transgenic Rodent Line | sent: 480 |
| s5_q5 | c2 |  | Species of Transgenic Rodent Line | sent: 481 |
| s5_q5 | c3 |  | Vector backbone used to make Transgenic | sent: 482 |
| s5_q5 | c4 |  | Promoter of Vector backbone | sent: 483 |
| s5_q5 | c5 |  | Facility used to make Transgenic Rodent | sent: 484 |
| s5_q5 | c6 |  | Name & function of inserted DNA | sent: 485 |
| s6_q5 | c1 | vertebrate | Name of Transgenic Animal Line | sent: 428 |
| s6_q5 | c2 | vertebrate | Species of Transgenic Animal Line | sent: 429 |
| s6_q5 | c3 | vertebrate | Vector backbone used to make Transgenic | sent: 430 |
| s6_q5 | c4 | vertebrate | Promoter of Vector backbone | not sent: S6 column 4 for a vertebrate: Vert T3 has no question for it (invertebrates: 492) |
| s6_q5 | c5 | vertebrate | Facility used to make Transgenic Animal/Institution Transgenic Animal Obtained from | sent: 431 |
| s6_q5 | c6 | vertebrate | Name & function of inserted DNA | sent: 432 |
| s6_q5 | c1 | invertebrate | Name of Transgenic Animal Line | sent: 434, 489 |
| s6_q5 | c2 | invertebrate | Species of Transgenic Animal Line | sent: 435, 490; decides 428, 429, 430, 431, 432, 433, 434, 436, 437, 439, 440, 489, 491, 492, 493, 494, 495, 641, 646, 647, 648, 649, 691, 692, 693, 694, 695, 696, 697, 699, 700, 701, 702, 703, 704, 705, 765, 766, 767 |
| s6_q5 | c3 | invertebrate | Vector backbone used to make Transgenic | sent: 436, 491 |
| s6_q5 | c4 | invertebrate | Promoter of Vector backbone | sent: 492 |
| s6_q5 | c5 | invertebrate | Facility used to make Transgenic Animal/Institution Transgenic Animal Obtained from | sent: 493, 702 |
| s6_q5 | c6 | invertebrate | Name & function of inserted DNA | sent: 439, 494 |

