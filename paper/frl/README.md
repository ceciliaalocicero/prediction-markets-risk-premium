# Finance Research Letters draft

Rough draft of a letter based on the project results (notebook `p1_data_cleaning.ipynb`, as summarised in `CATCHUP_3DEC.md`).

| File | Content |
|---|---|
| `main.tex` | Manuscript (Elsevier `elsarticle`, review mode, line numbers, author-date references) |
| `refs.bib` | References |
| `highlights.txt` | Highlights, uploaded as a separate file in Editorial Manager |
| `main.pdf` | Compiled draft |

Figures are read from `../../reports/figures/`.

## Build

```bash
tectonic -X compile main.tex
```

`latexmk -pdf main.tex` works too if TeX Live is installed. Red `[TODO: ...]` marks show open items. Remove the `\todo` macro before submitting.

## FRL rules and status

Rules marked **unverified** come from secondary sources, because ScienceDirect blocked automated access to the guide for authors. Check them against the [guide for authors](https://www.sciencedirect.com/journal/finance-research-letters/publish/guide-for-authors) before submitting.

| Rule | Draft status |
|---|---|
| Body under 2,500 words, excluding abstract, references, tables, figures and appendices | About 1,840 words. Leaves about 650 for the weather placebo and any additions |
| Abstract (FRL limit **unverified**: 250 words according to some sources; we keep it short to be safe) | 94 words |
| 3 to 5 highlights, at most 85 characters each including spaces (Elsevier standard; **unverified** for FRL) | 5 highlights, 67 to 74 characters each |
| Keywords and JEL codes | 6 keywords; JEL G13, G14, G41, E44 |
| First submission: one Word or PDF file with figures and tables embedded. Journal formatting needed only at revision (**unverified**) | PDF is ready |
| Declarations: CRediT, competing interests, data availability, generative-AI use | Sections are in place; text to be completed |
| Submission fee | Elsevier's fee-policy page implies FRL charges one (it mentions a waiver for an FRL special issue). The amount is **unverified**; a third-party guide gives USD 150–200. Check in Editorial Manager |

## Open items before submission

1. **Data checks.** Replace the local macro data with the Drive version. Run the live-endpoint check in `CATCHUP_3DEC.md` §2.3, then re-run the notebook and confirm every number in the draft.
2. **Macro end date.** Fill in the last month of the sample (§2.1).
3. **Table 1.** Add the 95% intervals for the continuous and economic labels (notebook §6b).
4. **Table 2.** Add t-statistics for Kalshi − realised at 2–3 sd, plus the number of quotes and days per cell (§9b–9d).
5. **Figures.** Regenerate both figures without in-figure titles; the gap figure's title is cut off. Add the 0.56¢ bound as a dashed line on the gap figure. Use vector PDF or 300 dpi.
6. **Weather placebo (§4.3).** Run it, or delete the subsection. It is the most direct answer to "is this just a longshot bias?"
7. **Lee, Lee & Lee (2026).** Complete the authors' initials, volume and article number in `refs.bib`.
8. **Front matter.** Agree the author order, corresponding author and e-mail, CRediT roles, acknowledgements, and the code/data link.
9. **Generative-AI declaration.** Elsevier requires one if AI tools were used in writing. This draft was produced with Claude, so state it.
10. **Cover letter.** Write a few sentences: the question, the two findings, and why it matters for readers of Diercks et al. (2026) and Fabi et al. (2026).
11. **Before submitting.** Post the paper on SSRN to timestamp the result.
