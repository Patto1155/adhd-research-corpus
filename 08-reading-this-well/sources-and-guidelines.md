# Where does the information on these pages come from?

> **Short answer:** These pages lean mainly on consensus statements and national clinical guidelines, then systematic reviews, meta-analyses and very large registry and genetic studies. These pages use the World Federation of ADHD consensus statement (2021, updated 2026) as their anchor. Claims were checked against abstracts and PubMed or Crossref records, rarely full texts, and no clinician has reviewed the pages.

## How these pages were written

- **Who maintains them.** The pages are maintained by the owner of this GitHub repository, who is not a clinician.
- **How they were drafted.** They were drafted with AI assistance. A first set of AI writers drafted each page from published sources, chosen as described further down this page.
- **How they were checked.** Separate AI checkers then tested the claims against the cited sources, in three rounds. This is the maintainers' own account of the process, and nobody outside the project has audited it. Figures that could not be confirmed were either removed or kept with their origin, such as a press release or a secondary summary, stated in the text.
- **What the checking rested on.** In the first two rounds, PubMed, doi.org, Crossref and Europe PMC could not be opened directly, so confirmation rested on abstracts and index records shown in web search results. In the third round (November 2026), most sources were matched against their PubMed or Crossref record and the numbers against the abstract; a few were checked against open-access full texts. Tables and supplementary material were still rarely read.
- **How the pages are kept consistent.** A formatting checker (`tools/check_format.py`) tests every page for its standard shape, numbered citations that match their sources, and links that resolve. Charts are drawn by scripts and may show only numbers that the page text states and cites, so a chart and its page cannot drift apart.
- **Where disagreements are logged.** During the third round, checkers also recorded places where good sources disagree, including research the pages do not yet cite, in a working register for editors ([research/conflicting-claims.md](../research/conflicting-claims.md)). It is a to-do list for future revisions, not reader advice, and its entries have not yet all been worked into the pages.
- **Who has not reviewed them.** No clinician has reviewed these pages.

In practice, each cited paper was looked for in search results showing its bibliographic record (authors, title, journal, year, and usually a DOI or PubMed ID). Where part of a record could not be confirmed, it was removed or replaced with a short description in square brackets, and no DOI was constructed or guessed. Where a detail rested on memory, a secondary report or an unconfirmed identifier, checkers flagged it, and each flag was resolved by removing the detail or saying on the page where it came from.

So these pages are better than unsourced writing and short of a professionally fact-checked review. If you are relying on a specific number, open the cited source.

Corrections go through GitHub issues. If you find a mismatch or an error, please open an issue as the [contributing guide](../.github/CONTRIBUTING.md) describes.

## The guidelines and consensus statements

Clinical guidelines tell clinicians what to do; consensus statements summarise what experts agree the evidence shows. Neither is written for patients, but both are the best single place to see where the field stands. They mostly agree on the basics and differ on details such as which medicine to offer first and how to organise services.

### International

- **World Federation of ADHD International Consensus Statement (2021)** [1]. 208 evidence-based conclusions about ADHD, written by about 80 authors from 27 countries (published records give 79 or 80). A finding was included only if it came from a meta-analysis (of at least five studies or 2,000 people) or from a study of more than 2,000 people. This is the anchor document these pages use for "what is established".
- **World Federation of ADHD International Consensus Statement: 2026 update** [2]. Published online in November 2026, it adds 252 statements drawn from studies published between January 2021 and July 2025, using the same rules (meta-analyses of at least five studies or 2,000 people, with publication bias considered, or studies of 2,000 or more people). It was approved by 118 authors from 29 countries. Its authors say most of the 2021 conclusions still stand, with added nuance and a few areas where the balance of findings has shifted. These pages were written before it appeared and have not yet been checked against each of its statements.
- **European consensus on adult ADHD (Kooij et al., 2019)** [3]. An updated European expert consensus on diagnosing and treating adults. It describes adult ADHD as often lifelong and underdiagnosed in Europe.
- **International consensus on girls and women (Young et al., 2020)** [4]. An expert consensus on why girls and women are under-recognised and how assessment should adapt. It is a consensus, not a systematic review.
- **Adult ADHD clinical review (Buitelaar and Newcorn, 2026)** [5]. A review in the *New England Journal of Medicine* written for clinicians. Its abstract states that about 2.5% of adults worldwide have ADHD, that coexisting psychiatric and physical conditions are common, and that ADHD remains unrecognised in many people. It is a narrative clinical review, not a guideline, and it is cited here as a companion to the guidelines.

### National

- **United Kingdom: NICE guideline NG87** [6]. *Attention deficit hyperactivity disorder: diagnosis and management.* Published March 2018, last substantially updated September 2019. Minor edits followed in January 2023 (describing ADHD as a neurodevelopmental disorder and moving to ICD-11 terms) and May 2025 (a link to NICE guidance on digital assessment tools). NICE's page records that it was last reviewed in July 2026. Covers children, young people and adults.
- **Australia: AADPA guideline** [7]. *Australian Evidence-Based Clinical Practice Guideline for ADHD*, from the Australian ADHD Professionals Association (now the Australasian ADHD Professionals Association). Its recommendations were approved by the National Health and Medical Research Council on 29 July 2022; it was published in October 2022 and summarised in a journal paper in 2023. Official sources disagree on how many recommendations it contains: the journal summary says 113, while AADPA's own product page and the Australian Government's announcement say 111. AADPA has since posted revised versions of the guideline document, the latest dated January 2026. Covers all ages.
- **Canada: CADDRA Canadian ADHD Practice Guidelines** [8]. The current edition is 4.1 (dated 2020; the published document is labelled January 2021). In July 2026 CADDRA board members previewed upcoming guideline updates at the Canadian Academy of Child and Adolescent Psychiatry conference, but no release date had been announced when this page was written (November 2026).
- **United States: APSARD adult guideline (not yet published)** [9]. The American Professional Society of ADHD and Related Disorders is writing the first US guideline for diagnosing and treating ADHD in adults. It entered its final review stage in August 2026 and publication was expected in autumn 2026, though one report suggested 2027. Searches on 24 November 2026 found no published version, so check apsard.org for its current status. US guidance for children comes from the American Academy of Pediatrics, which these pages do not rely on.

### Where the guidelines differ on the first medicine

The guidelines do not give the same first choice. What each says, in brief:

- **NICE** [6] offers methylphenidate first for children aged 5 and over and young people (1.7.7), suggests considering lisdexamfetamine if a 6-week trial of methylphenidate did not help enough (1.7.8), and offers lisdexamfetamine or methylphenidate first for adults (1.7.11). Read from the NICE website for this page.
- **AADPA** [7] lists methylphenidate, dexamfetamine or lisdexamfetamine as equal first-line options for children aged 5 and over, adolescents and adults, giving as its reason the minimal difference in efficacy and tolerability between them. It grades these recommendations low certainty. Read from the open-access journal summary.
- **CADDRA** [8] is described in secondary sources as favouring long-acting stimulants of either class first. We have not checked this against the CADDRA document itself, so treat it as unconfirmed.
- **A 2018 network meta-analysis** [10], not a guideline, weighed efficacy and tolerability together and supported methylphenidate as the preferred first choice in children and adolescents and amphetamines in adults, for short-term treatment.

Possible reasons for the differences include NICE's attention to cost, AADPA's judgement that the stimulants are interchangeable, and licensing that differs by country; these are our suggestions and none of the sources was checked for them. All four predate the 2025 treatment reviews.

## The other source types these pages use

- **Umbrella reviews and network meta-analyses** for treatment. A network meta-analysis compares many treatments at once, including ones never tested head to head. An umbrella review pools many meta-analyses. The 2025 *BMJ* umbrella review by Gosling and colleagues [11] covers 221 treatment–comparison–outcome combinations across 31 treatments and links to a public decision-support database (ebiadhd-database.org).
- **Cochrane reviews.** Cochrane is an international network known for strict appraisal of trial quality. Its reviews sometimes rate evidence lower than other groups do; these pages report both where they disagree, for example on methylphenidate in children.
- **National registry studies**, mainly from Sweden and Denmark, which link health, prescription and other records for whole populations. They give large numbers and allow within-person and sibling designs, but they only include diagnosed people and cannot prove cause. These designs are explained in [Reading ADHD research: what do the numbers really mean?](how-to-read-the-evidence.md)
- **Large genetic and imaging consortia** such as the Psychiatric Genomics Consortium and ENIGMA, which pool data from many sites.

Single small studies appear only where nothing better exists, and are labelled **Limited**.

To see the whole source base in charts (how strong the evidence is in each folder, what kinds of study it is, and how recent), go to [What evidence do these pages rest on, taken as a whole?](the-evidence-at-a-glance.md)

## How sources were chosen

1. **Prefer the highest level available.** Consensus statements and guidelines first, then systematic reviews and meta-analyses, then large registry or genetic studies, then individual trials and cohorts.
2. **Prefer recent where it matters.** Our working assumption, which we have not tested, is that treatment evidence moves faster than genetics, so treatment pages favour 2018–2025 reviews.
3. **Report disagreement.** Where good sources conflict, pages give both positions rather than picking one.
4. **One home per fact.** Each key number is given in full, with its caveats, on one home page. Other pages may give the headline figure, matching the home page, and link to it for the detail.
5. **Note funding where it was seen.** Some registry studies were funded by drug manufacturers. This is noted where it was seen, without implying the findings are wrong; funding was not reviewed study by study for every page.

## What is uncertain or debated

Guidelines lag behind research by several years: NICE [6] dates from 2018 with an update in 2019, AADPA [7] from 2022 and CADDRA [8] from 2020, all before the 2025 treatment umbrella review [11]. Guidelines also reflect local health systems, so a recommendation that suits the NHS may not transfer elsewhere.

Consensus statements can carry the views of the experts who wrote them. Several authors of the World Federation of ADHD statement, for example, declared financial links with drug companies, which the statement discloses.

## What this means for you

If you want to know what your clinician is likely working from, the guideline for your country is the best place to look. NICE publishes information for the public alongside NG87, and AADPA publishes a consumer companion to its guideline. These pages are a guide to the research behind those guidelines, not a substitute for them.

## Related pages

- [Reading ADHD research: what do the numbers really mean?](how-to-read-the-evidence.md)
- [What evidence do these pages rest on, taken as a whole?](the-evidence-at-a-glance.md)
- [Can these pages tell me what to do about my ADHD?](not-medical-advice.md)
- [ADHD terms explained: what do the technical words mean?](glossary.md)
- [ADHD myths: which popular claims are wrong or half right?](myths-and-corrections.md)
- [How is ADHD diagnosed, and why is there no test?](../01-is-this-real/how-diagnosis-works.md)
- [How well does ADHD medication work?](../06-treatment-what-works/how-well-medication-works.md)
- [Back to all worries](../README.md#find-your-worry)

## Sources

1. Faraone SV, et al. The World Federation of ADHD International Consensus Statement: 208 evidence-based conclusions about the disorder. *Neurosci Biobehav Rev*. 2021;128:789–818. DOI 10.1016/j.neubiorev.2021.01.022. PMID 33549739. — **Evidence: Strong**, consensus limited to meta-analyses or studies with N > 2,000. Abstract records differ on the author count (79 or 80).
2. Faraone SV, et al. The World Federation of ADHD International Consensus Statement: 2026 update. *Neurosci Biobehav Rev*. 2026;193:107083. DOI 10.1016/j.neubiorev.2026.107083. PMID 43044899. — **Evidence: Strong**, consensus limited to meta-analyses (publication bias considered) or studies with N ≥ 2,000; 118 authors. Several authors declare financial links with drug manufacturers.
3. Kooij JJS, et al. Updated European Consensus Statement on diagnosis and treatment of adult ADHD. *Eur Psychiatry*. 2019;56:14–34. DOI 10.1016/j.eurpsy.2018.11.001. PMID 30453134. — **Evidence: Guideline**, expert consensus statement by 63 experts.
4. Young S, et al. Females with ADHD: an expert consensus statement taking a lifespan approach providing guidance for the identification and treatment of attention-deficit/hyperactivity disorder in girls and women. *BMC Psychiatry*. 2020;20:404. DOI 10.1186/s12888-020-02707-9. PMID 32787804. — **Evidence: Guideline**, expert consensus statement, not a systematic review.
5. Buitelaar JK, Newcorn JH. Adult attention deficit-hyperactivity disorder. *N Engl J Med*. 2026;395(15):1519–28. DOI 10.1056/NEJMcp2516040. PMID 42874105. — **Evidence: Limited**, narrative clinical review by two authors; figures are the abstract's own, not a systematic estimate.
6. National Institute for Health and Care Excellence. Attention deficit hyperactivity disorder: diagnosis and management (NG87). Published March 2018; last substantive update September 2019; minor change May 2025 (link to HealthTech guidance added); last reviewed July 2026. nice.org.uk/guidance/ng87. — **Evidence: Guideline**, national guideline; recommendations 1.7.7, 1.7.8 and 1.7.11 read on the NICE website.
7. Australian ADHD Professionals Association. Australian Evidence-Based Clinical Practice Guideline for Attention Deficit Hyperactivity Disorder. 2022. adhdguideline.aadpa.com.au. Journal summary: May T, et al. The Australian evidence-based clinical practice guideline for attention deficit hyperactivity disorder. *Aust N Z J Psychiatry*. 2023;57(8):1101–1116. DOI 10.1177/00048674231166329. PMID 37254562. PMC10363932. — **Evidence: Guideline**, NHMRC-approved national guideline; the first-line wording is from the open-access journal summary.
8. Canadian ADHD Resource Alliance (CADDRA). Canadian ADHD Practice Guidelines, 4.1 edition. 2020. caddra.ca. — **Evidence: Guideline**, national guideline, now six years old.
9. American Professional Society of ADHD and Related Disorders. US Adult ADHD Guidelines (in development). apsard.org/Web/Guidelines; status reported in *Psychiatric Times*, 2026. — **Evidence: Guideline**, but not yet published (in development); status confirmed by search on 24 November 2026.
10. Cortese S, et al. Comparative efficacy and tolerability of medications for attention-deficit hyperactivity disorder in children, adolescents, and adults: a systematic review and network meta-analysis. *Lancet Psychiatry*. 2018;5(9):727–38. DOI 10.1016/S2215-0366(18)30269-4. PMID 30097390. — **Evidence: Strong** for the short term, network meta-analysis of 133 double-blind trials; the preferred-first-choice conclusion is from the abstract.
11. Gosling CJ, et al. Benefits and harms of ADHD interventions: umbrella review and platform for shared decision making. *BMJ*. 2025;391:e085875. DOI 10.1136/bmj-2025-085875. PMID 41297970. — **Evidence: Strong**, umbrella review covering 221 treatment–comparison–outcome combinations.

---
Last reviewed: November 2026 · [How these pages are made](../08-reading-this-well/sources-and-guidelines.md) · [Not medical advice](../08-reading-this-well/not-medical-advice.md)
