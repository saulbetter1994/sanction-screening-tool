# Report Templates

Templates for screening reports. Users can customise these to match their firm's compliance standards.

---

## Template 1: No Match Report (Short)

```
# SANCTIONS / PEP SCREENING REPORT

## Report Details
- **Reference Number**: [SCR-YYYY-MM-DD-NNNN]
- **Date of Screening**: [date]
- **Screening Analyst**: AI-Assisted Screening Tool
- **Report Status**: FINAL

---

## Subject Details
- **Entity Type**: [Individual / Organisation / Vessel]
- **Full Name**: [name]
- **Date of Birth / Incorporation**: [date]
- **Nationality / Jurisdiction**: [country]
- **Country / Region**: [country]
- **Additional Identifiers**: [any ID numbers, registration numbers, IMO, etc.]

---

## Screening Methodology
- **Database Used**: OpenSanctions (default dataset - ~2.1M entities)
- **Datasets Covered**: Consolidated sanctions, PEPs, regulatory watchlists, debarment lists, criminal records
- **Sanctions Programmes Checked**: OFAC, EU, UK HMT, UN, [others as applicable]
- **Screening Date/Time**: [timestamp]
- **API Match Threshold**: [score threshold used]

---

## Screening Result

**RESULT: NO MATCH**

No matches were identified against any sanctions, PEP, or watchlist databases for the subject.

### Match Summary
| Database | Results | Highest Score |
|---|---|---|
| Sanctions | No matches | N/A |
| PEPs | No matches | N/A |
| Watchlists | No matches | N/A |

---

## Recommendation
Based on the screening conducted, no sanctions, PEP, or watchlist concerns have been identified. The subject may proceed through the standard onboarding / review process subject to other applicable due diligence requirements.

---

## Disclaimer
This screening was conducted using publicly available data via the OpenSanctions API. This report does not constitute legal advice. The screening covers major international sanctions programmes but may not include all local or sector-specific lists. Firms should ensure this screening meets their regulatory obligations and supplement with additional checks as required.
```

---

## Template 2: Full EDD Report (True Match / Confirmed Match)

```
# ENHANCED DUE DILIGENCE (EDD) SCREENING REPORT

## Report Details
- **Reference Number**: [SCR-YYYY-MM-DD-NNNN]
- **Date of Screening**: [date]
- **Screening Analyst**: AI-Assisted Screening Tool
- **Report Status**: FINAL
- **Classification**: CONFIDENTIAL

---

## 1. Executive Summary
[2-3 sentence summary of the screening outcome, key finding, and recommendation]

---

## 2. Subject Details

### Primary Information
| Field | Value |
|---|---|
| Entity Type | [Individual / Organisation / Vessel] |
| Full Name | [name] |
| Date of Birth / Incorporation | [date] |
| Nationality / Jurisdiction | [country] |
| Country / Region | [country] |
| Address | [address] |

### Additional Identifiers
| Identifier | Value |
|---|---|
| [Passport / Reg. Number / IMO] | [value] |
| [Tax ID / VAT] | [value] |
| [Other IDs] | [value] |

### Background Information Provided
[Any additional context provided during data collection - occupation, employer, source of wealth, etc.]

---

## 3. L1 Screening Results

### Match Summary
| # | Matched Name | Dataset | Score | Match Type |
|---|---|---|---|---|
| 1 | [name] | [sanctions list] | [score] | [True/Potential] |
| 2 | [name] | [list] | [score] | [True/Potential] |

### Match Detail
**Match #1**:
- **Matched Entity**: [full name from database]
- **Entity ID**: [OpenSanctions entity ID]
- **Dataset(s)**: [which sanctions list(s)]
- **Matching Properties**: [which fields matched - name, DOB, nationality, etc.]
- **Sanctions Programme**: [specific programme if sanctioned]
- **Designation Date**: [date of designation]
- **Designation Reason**: [stated reason for sanctions/listing]
- **Sanctions Type**: [asset freeze / travel ban / etc.]
- **PEP Status**: [if applicable - position, country, dates]

---

## 4. L2 OSINT / Enhanced Due Diligence Findings

### 4.1 Identity Verification
[Findings from cross-referencing identity against public records, company registries, etc.]
- Source: [URL/reference]
- Finding: [detail]

### 4.2 Adverse Media
[Findings from news and media searches]
- **Search terms used**: [list search queries]
- **Relevant articles identified**: [count]

| Date | Source | Headline / Summary | Relevance |
|---|---|---|---|
| [date] | [source] | [brief description] | [High/Medium/Low] |

### 4.3 Corporate / Network Analysis
[If applicable - corporate structure, directors, shareholders, connected entities]

### 4.4 Vessel Investigation
[If applicable - flag history, AIS data, port calls, ownership chain]

### 4.5 Additional OSINT Findings
[Any other relevant findings - social media, court records, regulatory actions]

---

## 5. Red Flags Identified

| # | Red Flag | Evidence | Severity |
|---|---|---|---|
| 1 | [description] | [source/evidence] | [High/Medium/Low] |
| 2 | [description] | [source/evidence] | [High/Medium/Low] |

---

## 6. Evidence Summary

| # | Evidence Type | Source | Date Accessed | Key Finding |
|---|---|---|---|---|
| 1 | [Sanctions list match] | [OpenSanctions] | [date] | [detail] |
| 2 | [News article] | [URL] | [date] | [detail] |
| 3 | [Company registry] | [URL] | [date] | [detail] |

---

## 7. Conclusion

### Determination: [TRUE MATCH / FALSE POSITIVE / ESCALATE]

[Detailed justification for the determination, referencing specific evidence and findings. Explain why this is/is not the same entity as the database match.]

---

## 8. Recommendation
[Specific recommendation for the business - reject, approve with conditions, file SAR, etc.]

---

## Appendix A: Raw Match Data
[Full JSON or structured data from OpenSanctions API response]

## Appendix B: Source URLs
[Complete list of all URLs accessed during the investigation with dates]

## Appendix C: Search Queries Used
[List of all search queries used during OSINT investigation]

---

## Disclaimer
This screening was conducted using publicly available data via the OpenSanctions API and open-source intelligence. This report does not constitute legal advice. The determination and recommendations herein are based on available evidence at the time of screening and should be reviewed by a qualified compliance officer before action is taken.
```

---

## Template 3: False Positive Report

```
# FALSE POSITIVE DETERMINATION REPORT

## Report Details
- **Reference Number**: [SCR-YYYY-MM-DD-NNNN]
- **Date of Screening**: [date]
- **Screening Analyst**: AI-Assisted Screening Tool
- **Report Status**: FINAL

---

## 1. Subject Details
| Field | Value |
|---|---|
| Entity Type | [Individual / Organisation / Vessel] |
| Full Name | [name] |
| Date of Birth / Incorporation | [date] |
| Nationality / Jurisdiction | [country] |

---

## 2. Initial Match Details

The following match(es) were identified during L1 screening:

| Matched Name | Dataset | Score | Reason for Alert |
|---|---|---|---|
| [name] | [list] | [score] | [name similarity / partial data match] |

### Matched Entity Details
- **Matched Entity**: [full name from database]
- **Database Record**: [DOB, nationality, other details of the matched record]

---

## 3. Investigation Summary

### Evidence of Differentiation
[Clear explanation of why the subject is NOT the same as the matched database record]

| Factor | Subject | Database Match | Conclusion |
|---|---|---|---|
| Date of Birth | [subject DOB] | [match DOB] | [Match / Mismatch] |
| Nationality | [subject] | [match] | [Match / Mismatch] |
| Location | [subject] | [match] | [Match / Mismatch] |
| Occupation | [subject] | [match] | [Match / Mismatch] |
| [Other factor] | [subject] | [match] | [Match / Mismatch] |

### Supporting Evidence
[List specific evidence that confirms false positive - different DOB, different country, different person confirmed through public records, etc.]

---

## 4. Determination

**DETERMINATION: FALSE POSITIVE**

[Summary statement explaining why this is a false positive, referencing the differentiating factors above.]

---

## 5. Recommendation
The match has been determined to be a false positive. The subject may proceed through the standard onboarding / review process subject to other applicable due diligence requirements.

**Recommended actions**:
- Record this false positive determination for audit trail
- No further enhanced due diligence required for this match
- Standard periodic re-screening should continue as per policy

---

## Disclaimer
This screening was conducted using publicly available data. This false positive determination is based on available evidence at the time of screening and should be reviewed by a qualified compliance officer.
```

---

## Template 4: Escalation Report

```
# ESCALATION REPORT - INCONCLUSIVE SCREENING

## Report Details
- **Reference Number**: [SCR-YYYY-MM-DD-NNNN]
- **Date of Screening**: [date]
- **Screening Analyst**: AI-Assisted Screening Tool
- **Report Status**: REQUIRES REVIEW
- **Escalation Reason**: Insufficient evidence to confirm or deny match

---

## 1. Subject Details
[Same format as EDD report]

---

## 2. Match Details
[Same format as EDD report - L1 results]

---

## 3. Investigation Conducted
[Summary of all OSINT/EDD steps taken]

### Steps Completed
- [ ] OpenSanctions API screening
- [ ] Adverse media search
- [ ] Company registry check
- [ ] Court records check
- [ ] Social media review
- [ ] [Other steps]

---

## 4. Inconclusive Findings
[Explain what was found and why it is inconclusive]

| Finding | Supports Match | Supports FP | Inconclusive |
|---|---|---|---|
| [finding 1] | | | [reason] |
| [finding 2] | | | [reason] |

---

## 5. Outstanding Questions
[Specific questions that need to be resolved]
1. [Question 1 - what additional information or verification is needed]
2. [Question 2]
3. [Question 3]

---

## 6. Recommended Next Steps
1. [Specific action to resolve - e.g., request additional ID from customer]
2. [Contact information request]
3. [Manual database check]
4. [Other]

---

## 7. Risk Assessment (Preliminary)
**Preliminary Risk Level**: [High / Medium / Low / Unable to Determine]
**Rationale**: [Explain based on available information]

---

## Disclaimer
This report represents an incomplete screening due to insufficient available evidence. A qualified compliance officer should review this report and determine next steps before any business decision is made.
```

---

## Template 5: SAR Narrative Section (Deputy MLRO Addendum)

```
## SUSPICIOUS ACTIVITY REPORT - NARRATIVE

### SAR Reference: [SAR-YYYY-MM-DD-NNNN]
### Related Screening Reference: [SCR-YYYY-MM-DD-NNNN]

---

### 1. Subject of Report
- **Name**: [full name]
- **DOB**: [date]
- **Address**: [address]
- **Account/Reference**: [internal reference number]
- **Relationship Start Date**: [date]

### 2. Summary of Suspicious Activity
[Concise summary of why a SAR is being recommended - 2-3 sentences]

### 3. Description of Activity
[Detailed chronological narrative of the suspicious activity or findings]

#### Timeline of Relevant Events
| Date | Event | Source |
|---|---|---|
| [date] | [event description] | [evidence source] |

### 4. Reason for Suspicion
[Explain specifically why the activity/findings are suspicious, referencing applicable red flags and evidence]

### 5. Actions Taken
[What steps have been taken so far - screening, EDD, internal review, etc.]

### 6. Recommendation
[Specific recommendation - file SAR with relevant FIU, maintain/terminate relationship, apply enhanced monitoring, etc.]

---

*This SAR narrative has been prepared as a recommendation by the AI-assisted Deputy MLRO review. It must be reviewed and approved by the MLRO or Deputy MLRO before submission to the relevant Financial Intelligence Unit (FIU).*
```

---

## Template 6: Deputy MLRO Assessment (Appended to Reports)

```
---

# DEPUTY MLRO ASSESSMENT

## Assessment Details
- **Reviewing Officer**: AI-Assisted Deputy MLRO
- **Date of Review**: [date]
- **Screening Reference**: [SCR-YYYY-MM-DD-NNNN]

---

## Risk Assessment

### Overall Risk Level: [HIGH / MEDIUM / LOW]

| Risk Factor | Assessment | Weight |
|---|---|---|
| Sanctions Match | [Yes/No - detail] | [High/Medium/Low] |
| PEP Status | [Yes/No - detail] | [High/Medium/Low] |
| Adverse Media | [Significant/Minor/None] | [High/Medium/Low] |
| Geographic Risk | [High/Medium/Low risk jurisdiction] | [High/Medium/Low] |
| Red Flags Identified | [count and severity] | [High/Medium/Low] |
| Corporate Structure Risk | [Complex/Standard/N/A] | [High/Medium/Low] |

---

## Decision Recommendation

### Recommendation: [APPROVE / APPROVE WITH CONDITIONS / REJECT / ESCALATE TO MLRO / FILE SAR]

### Rationale
[Detailed explanation of the recommendation, referencing specific findings from the screening report]

### Conditions (if applicable)
1. [Condition 1 - e.g., enhanced ongoing monitoring]
2. [Condition 2 - e.g., periodic re-screening every 3 months]
3. [Condition 3 - e.g., transaction monitoring with specific thresholds]

### Ongoing Monitoring Requirements
- **Re-screening Frequency**: [Monthly / Quarterly / Semi-Annual / Annual]
- **Transaction Monitoring**: [Yes/No - specify thresholds]
- **Enhanced Reporting**: [Yes/No - specify requirements]

---

## SAR Recommendation
**SAR Filing Recommended**: [YES / NO]
[If YES, the SAR narrative section is attached above]

---

*This assessment is generated by an AI-assisted tool and serves as advisory input for the MLRO. Final decisions must be made by a qualified MLRO or Deputy MLRO. This does not constitute legal or regulatory advice.*
```

---

## Report File Naming Convention

```
reports/
├── screening-report-[entity-name]-[YYYY-MM-DD].md          # Main report
├── need-more-info-[entity-name]-[YYYY-MM-DD].md            # Need more info log
```

- Entity name: lowercase, hyphens for spaces (e.g., `john-smith`, `acme-holdings`, `mv-ocean-star`)
- Date: screening date in YYYY-MM-DD format
- If duplicate names on same day, append counter: `-01`, `-02`, etc.
