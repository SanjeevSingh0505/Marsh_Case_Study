# Assumptions and limitations

This note records the assumptions behind the SEC 10-K risk-language analysis. The results are descriptive signals from company disclosures, not independent measurements of each insurer's underlying risk.

## 1. Filing sample and source text
 
- The peer set is the eight insurers listed in `config.yaml` (ACGL, ALL, CB, EG, PGR, RNR, TRV, and WRB), with one 10-K for each report year from 2023 through 2025. The 24 filings are treated as comparable observations; the sample is not assumed to represent every insurer.
- The ticker and report year encoded in each filing name are assumed to identify the right company and year. Tickers are mapped to company names using the project configuration.
- Only Item 1A, “Risk Factors,” is analyzed. The extraction logic treats text between the Item 1A heading and Item 1B or Item 2 as the section and selects the longest matching section candidate. It assumes the headings and boundaries are correctly identified in each filing.
- The extracted Item 1A text is assumed to be complete and readable. Errors in the source HTML, extraction boundaries, tables, or formatting may affect counts.
- Word count is calculated by splitting the extracted text on whitespace. This is a consistent, simple denominator, not a linguistic tokenizer; punctuation, hyphenation, and formatting can affect it.

## 2. Theme definitions

- The six themes and their keyword lists in `config.yaml` are treated as a suitable, stable taxonomy for all companies and years:
  - Catastrophe / climate: “catastrophe losses,” “climate change,” “hurricane,” and “severe weather.”
  - Reinsurance / recoverables: “reinsurance recoverable,” “retrocession,” and “counterparty credit risk.”
  - Social inflation / litigation: “social inflation,” “litigation trends,” “nuclear verdict,” and “claims severity.”
  - Reserve adequacy: “reserve development,” “adverse development,” and “loss reserves.”
  - Cyber risk: “cyber,” “data breach,” and “ransomware.”
  - Technology / AI: “artificial intelligence,” “machine learning,” and “automation.”
- These themes can overlap. A passage may be relevant to more than one theme, and theme definitions are not assumed to be exhaustive descriptions of every risk an insurer faces.

## 3. Literal keyword-count analysis

- The literal method counts every occurrence of each configured phrase. Matching is case-insensitive, and whitespace between words in a phrase can vary. It does not interpret context, recognize synonyms, or infer meaning.
- Each matching phrase occurrence contributes to the count. Multiple configured phrases in one sentence can therefore produce multiple hits. The patterns have no explicit word-boundary checks, so substring matches may also be counted.
- The method assumes the configured terms are useful indicators of the themes. It can miss relevant wording that uses different terms and can include incidental uses that are not substantively about the theme.

## 4. GenAI semantic-count analysis

- The GenAI method uses Gemini 3.5 Flash Lite through LangChain. The configured theme labels, descriptions, and keywords guide the model but are not intended to be exhaustive search terms.
- The prompt asks the model to count distinct sentences that explicitly discuss a theme-related risk, exposure, loss, event, or management concern. It allows relevant paraphrases, counts at most one occurrence per theme per sentence, and permits a sentence to count for multiple themes when it substantively discusses each. It instructs the model not to infer risk severity or company intent.
- A valid JSON response with the expected theme keys and non-negative integer counts is assumed to be usable. These checks validate response shape, not whether the model classified every sentence correctly.
- The notebook does not set a sampling temperature or random seed, nor does it record a human-reviewed accuracy score. Model counts may vary across runs and should be treated as estimates, not ground truth.
- GenAI rates are relevant sentence counts per 1,000 words; literal rates are keyword hits per 1,000 words. These are different units and must not be compared as if they were equivalent counts. GenAI adds contextual coverage, but this analysis alone does not establish that its results are more accurate.

## 5. Trend calculations and interpretation

- Normalized frequency is calculated as `count / word_count * 1,000`. This adjusts for differences in section length; it does not adjust for company size, business mix, disclosure style, or the substance of the risks.
- Peer medians give each insurer equal weight, regardless of premiums, assets, or market share. Company-level changes and peer medians are descriptive comparisons across the selected report years; no statistical-significance test or causal analysis is performed.
- “Fastest rising” depends on the measure used. Absolute change in rate and percentage change can rank themes differently, especially when a theme starts from a small baseline. Any such claim should state which measure and period it uses.
- A higher disclosure frequency is interpreted only as more frequent discussion in Item 1A. It does not, by itself, demonstrate higher risk severity, actual exposure, more claims or losses, greater AI adoption, or a change in financial performance.
- Year-to-year wording may change because of business events, acquisitions, regulation, litigation, reporting choices, or revised drafting—not only because the underlying risk changed. No causal explanation is assumed from counts alone.

## 6. Illustrative company example

- Travelers (TRV) is used as an illustrative company for the Technology / AI review. It is not assumed to represent the peer set.
- The Travelers keyword table counts the configured terms in its Item 1A text and checks those counts against the stored theme totals. The accompanying “paraphrased language comparison” in the regex notebook is manually written, not extracted from the filings or generated by the counting code. Treat it as a hypothesis and verify it against the source filing before using it as evidence.

## Practical implication

Use the counts to identify disclosure trends for follow-up, not as standalone risk ratings. A stronger next step is to review cited source passages, classify their direction and materiality, validate a sample with human reviewers, and compare the results with independent operational or financial evidence.