# Sanctions / PEP / Adverse News Screening Skill

A free, open-source Claude Code skill for automated sanctions, PEP, and adverse media screening using the OpenSanctions API and OSINT web research.

---

## What This Does

This skill runs a multi-stage compliance screening pipeline:

1. **Data Collection** - Identifies entity type (individual, organisation, vessel) and collects all relevant information
2. **L1 Screening** - Screens the entity against 2.1M+ records in the OpenSanctions database (sanctions lists, PEP databases, watchlists, criminal records)
3. **L2 OSINT / EDD** - For matches: conducts open-source intelligence investigation including adverse media search, company registry checks, court records, social media, and maritime databases
4. **Report Writing** - Generates professional EDD reports, false positive reports, or escalation reports
5. **Deputy MLRO Review** - Assigns risk level, provides decision recommendations, and drafts SAR narratives if needed

The skill uses a decision-tree flow to save time and tokens - no-match results get a short report and stop, while matches proceed through the full pipeline.

---

## Prerequisites

- **Claude Code** (or any AI tool that can read and follow markdown skill files)
- **OpenSanctions API key** - Get one at https://www.opensanctions.org/api/
- **Internet access** - Required for API calls and OSINT web searches

---

## Setup

### 1. Get an OpenSanctions API Key

- Visit https://www.opensanctions.org/api/
- Sign up with a business email for a free trial, or choose a paid plan
- Alternatively, self-host the API for unlimited queries: https://www.opensanctions.org/docs/self-hosted/

### 2. Set Your API Key

Set the environment variable:

```bash
export OPENSANCTIONS_API_KEY="your-api-key-here"
```

Or add it to your shell profile (`~/.zshrc`, `~/.bashrc`, etc.) for persistence:

```bash
echo 'export OPENSANCTIONS_API_KEY="your-api-key-here"' >> ~/.zshrc
```

### 3. Install the Skill

#### Option A: Project-Level (Recommended)
Copy the `sanction-screening/` folder into your project directory. Invoke with:
```
/screen
```

#### Option B: Global Installation
Copy the `sanction-screening/` folder to `~/.claude/commands/` for access across all projects:
```bash
cp -r sanction-screening/ ~/.claude/commands/sanction-screening/
```

### 4. Allow API Access

Add OpenSanctions to your allowed domains. In your project's `.claude/settings.local.json`:

```json
{
  "permissions": {
    "allow": [
      "WebFetch(https://api.opensanctions.org/*)",
      "WebFetch(https://www.opensanctions.org/*)"
    ]
  }
}
```

---

## Usage

### Basic Usage

Run the skill:
```
/screen
```

The tool will interactively guide you through data collection, then run the screening pipeline automatically.

### With Pre-Provided Data

You can provide entity information upfront:
```
/screen John Smith, DOB 1975-03-15, British national, London UK
```

Or for organisations:
```
/screen Acme Holdings Ltd, registered in UK, company number 12345678
```

Or for vessels:
```
/screen MV Ocean Star, IMO 9876543, Panama flag
```

### Output

Reports are saved to:
```
sanction-screening/reports/screening-report-[entity-name]-[YYYY-MM-DD].md
```

---

## File Structure

```
sanction-screening/
├── screen.md                          # Main entry point (/screen command)
├── agents/
│   ├── data-collection-agent.md       # Entity identification & data collection
│   ├── l1-screening-agent.md          # OpenSanctions API screening
│   ├── l2-osint-agent.md              # OSINT / enhanced due diligence
│   ├── report-writer-agent.md         # Professional report generation
│   └── deputy-mlro-agent.md           # Risk assessment & SAR recommendation
├── resources/
│   ├── entity-fields.md               # Required/optional fields per entity type
│   ├── sanctions-lists.md             # Sanctions programme descriptions
│   ├── pep-definitions.md             # PEP definitions by jurisdiction
│   ├── red-flags.md                   # AML/CFT red flag indicators
│   ├── osint-sources.md               # OSINT databases & sources
│   └── report-templates.md            # Report templates (EDD, FP, SAR)
├── reports/                           # Generated reports saved here
└── README.md                          # This file
```

---

## Customisation

The resource files in `resources/` are designed to be customised:

| File | What to Customise |
|---|---|
| `entity-fields.md` | Match score thresholds, required vs optional fields |
| `sanctions-lists.md` | Which sanctions programmes are relevant to your jurisdiction |
| `pep-definitions.md` | PEP definitions per your regulatory requirements |
| `red-flags.md` | Red flag indicators relevant to your sector and risk appetite |
| `osint-sources.md` | OSINT databases relevant to your jurisdiction and entity types |
| `report-templates.md` | Report format, branding, disclaimer text, additional sections |

---

## Decision Tree

```
/screen
  ↓
Data Collection → Identify type → Collect fields
  ↓
L1 Screening (OpenSanctions API)
  ├── No Match → Short Report → DONE
  ├── True Match → L2 OSINT → Report → Deputy MLRO → DONE
  ├── Potential Match → L2 OSINT
  │     ├── Confirmed → Full Report → Deputy MLRO → DONE
  │     ├── False Positive → FP Report → DONE
  │     └── Escalate → Escalation Report → Deputy MLRO → DONE
  └── Need More Info → Ask user → Re-screen or STOP
```

---

## Sanctions Databases Covered

Through OpenSanctions, this tool screens against:

- **OFAC SDN** (US Treasury)
- **EU Consolidated Sanctions**
- **UK HMT / OFSI Sanctions**
- **UN Security Council Sanctions**
- **Politically Exposed Persons** (~900K records)
- **Regulatory Watchlists** (debarment, enforcement)
- **Criminal / Warrant Data**
- **Maritime Sanctions** (vessels, shipping)
- Plus dozens of country-specific lists

Full list: https://www.opensanctions.org/datasets/

---

## Self-Hosting the API

For unlimited queries without rate limits, you can self-host the OpenSanctions API:

```bash
docker pull ghcr.io/opensanctions/opensanctions
docker run -p 8000:8000 ghcr.io/opensanctions/opensanctions
```

Then update the API endpoint in `agents/l1-screening-agent.md` from:
```
https://api.opensanctions.org/match/default
```
to:
```
http://localhost:8000/match/default
```

Full self-hosting docs: https://www.opensanctions.org/docs/self-hosted/

---

## Limitations

- **Not legal advice**: This tool assists compliance officers but does not replace professional judgement or legal counsel
- **Point-in-time screening**: Results reflect data at the time of screening. Entities should be re-screened periodically
- **OSINT limitations**: L2 investigation uses publicly available sources only. Some information may be behind paywalls or not publicly available
- **AI-generated reports**: Reports should be reviewed by a qualified compliance officer before action is taken
- **API rate limits**: The hosted OpenSanctions API has rate limits. Self-host for heavy usage
- **Name matching**: While OpenSanctions handles transliterations and aliases, no matching algorithm is perfect. Consider searching name variations manually for critical screenings

---

## Disclaimer

This tool is provided for informational and compliance assistance purposes only. It does not constitute legal, regulatory, or professional advice. Users are responsible for ensuring their compliance programme meets all applicable regulatory requirements. Always consult qualified compliance professionals and legal counsel for final decision-making.

---

## Licence

This skill is open source. Use it, modify it, share it.
