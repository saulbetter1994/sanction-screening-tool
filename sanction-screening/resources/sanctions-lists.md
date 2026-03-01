# Sanctions Lists & Datasets Reference

This file describes the major sanctions programmes and databases available through OpenSanctions.
Users can customise which lists are most relevant to their jurisdiction and compliance programme.

---

## OpenSanctions Datasets

### Primary Datasets (via API)

| Dataset | Entities | Updates | Description |
|---|---|---|---|
| `default` | ~2.1M | Daily | Full curated dataset - sanctions + PEPs + watchlists. **Recommended for screening.** |
| `sanctions` | ~100K | Daily | Consolidated sanctions only (all jurisdictions) |
| `peps` | ~900K | Daily | Politically Exposed Persons only |
| `crime` | ~256K | Daily | Criminal/warrant data |
| `debarment` | ~219K | Daily | Debarred entities (procurement bans) |
| `regulatory` | ~163K | Daily | Regulatory watchlists |
| `maritime` | ~128K | Daily | Maritime-specific sanctions (vessels, shipping) |

---

## Major Sanctions Programmes

### United States

| Programme | Authority | Scope |
|---|---|---|
| OFAC SDN List | US Treasury / OFAC | Specially Designated Nationals - individuals and entities whose assets are blocked. US persons prohibited from dealing with SDNs. |
| OFAC Consolidated | US Treasury / OFAC | Consolidated non-SDN sanctions lists including sectoral sanctions. |
| OFAC Sectoral (SSI) | US Treasury / OFAC | Sectoral Sanctions Identifications - targets specific sectors (e.g., Russian energy, finance). |
| BIS Entity List | US Commerce / BIS | Export control restrictions - entities subject to specific licence requirements. |
| BIS Denied Persons | US Commerce / BIS | Individuals/entities denied export privileges. |
| State Dept AECA | US State Department | Arms Export Control Act debarred parties. |

### European Union

| Programme | Authority | Scope |
|---|---|---|
| EU Consolidated Sanctions | EU Council | EU-wide sanctions - asset freezes, travel bans, arms embargoes. |
| EU Financial Sanctions (FSF) | EU Council | Financial sanctions targeting specific individuals and entities. |

### United Kingdom

| Programme | Authority | Scope |
|---|---|---|
| UK HMT Sanctions | HM Treasury | UK autonomous sanctions list - asset freezes and financial restrictions. |
| OFSI Consolidated | OFSI | Office of Financial Sanctions Implementation consolidated list. |

### United Nations

| Programme | Authority | Scope |
|---|---|---|
| UN Security Council | UNSC Committees | UN sanctions - binding on all member states. Includes Al-Qaeda, ISIL, Taliban, country-specific regimes. |

### Other Jurisdictions

| Programme | Jurisdiction | Scope |
|---|---|---|
| DFAT Consolidated | Australia | Australian sanctions list |
| GAC Consolidated | Canada | Canadian sanctions list |
| SECO Sanctions | Switzerland | Swiss sanctions list |
| MAS Sanctions | Singapore | Monetary Authority of Singapore |
| HKMA Sanctions | Hong Kong | Hong Kong Monetary Authority |
| BOJ / JFSA | Japan | Japanese sanctions and financial watchlists |
| RBI / MEA | India | Indian sanctions lists |

---

## Sanctions Types Explained

| Type | What It Means |
|---|---|
| **Asset Freeze** | All funds and economic resources belonging to the designated person/entity must be frozen. No funds or economic resources can be made available to them. |
| **Travel Ban** | The designated person is prohibited from entering or transiting through the imposing jurisdiction. |
| **Arms Embargo** | Prohibition on sale, supply, transfer of arms and military equipment to the designated country/entity. |
| **Sectoral Sanctions** | Restrictions targeting specific economic sectors (e.g., energy, finance, defence) rather than specific individuals. |
| **Trade Restrictions** | Restrictions on import/export of specific goods, services, or technology. |
| **Financial Restrictions** | Restrictions on financial transactions, banking services, or access to capital markets. |

---

## List Update Frequencies

- **Daily**: OFAC, EU, UK HMT, UN - these lists change frequently
- **Weekly**: Some smaller jurisdiction lists
- **Monthly**: Some debarment and regulatory lists
- OpenSanctions aggregates and normalises all sources daily

---

## Important Notes for Screening

1. **Sanctions are jurisdiction-specific**: A UK firm must comply with UK/EU/UN sanctions. A US firm must comply with OFAC/US sanctions. Many firms screen against all major lists.
2. **Secondary sanctions**: US OFAC sanctions can apply to non-US persons in certain cases (e.g., dealing with SDNs, Iranian sanctions).
3. **Delisted entities**: Entities may be removed from sanctions lists. Delisting does not mean they are "safe" - check the reason for delisting.
4. **Name variations**: Sanctioned entities often have multiple transliterations, aliases, and name variants. Always check aliases.
5. **50% Rule (OFAC)**: Entities owned 50% or more by one or more blocked persons are also considered blocked, even if not explicitly listed.
