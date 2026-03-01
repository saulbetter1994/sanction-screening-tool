# OSINT Sources & Databases

Reference list of open-source intelligence sources for L2 enhanced due diligence.
Users should customise this based on their jurisdiction and the entity types they screen.

---

## Company Registries

### Global
| Source | URL | Coverage |
|---|---|---|
| OpenCorporates | opencorporates.com | 200M+ companies worldwide (largest open registry) |
| LEI Search (GLEIF) | search.gleif.org | Global Legal Entity Identifier database |
| ICIJ Offshore Leaks | offshoreleaks.icij.org | Panama Papers, Paradise Papers, Pandora Papers leaked data |

### By Country
| Country | Source | URL |
|---|---|---|
| UK | Companies House | find-and-update.company-information.service.gov.uk |
| UK | Persons with Significant Control (PSC) | (included in Companies House) |
| US | SEC EDGAR | sec.gov/cgi-bin/browse-edgar |
| US | State Corporation Searches | (varies by state, e.g., Delaware Division of Corporations) |
| EU | European Business Register | ebr.org |
| Hong Kong | ICRIS | icris.cr.gov.hk |
| Singapore | ACRA BizFile | bizfile.gov.sg |
| Australia | ASIC | connectonline.asic.gov.au |
| Canada | Corporations Canada | corporationscanada.ic.gc.ca |
| Germany | Handelsregister | handelsregister.de |
| France | Infogreffe | infogreffe.fr |
| India | MCA | mca.gov.in |
| Japan | EDINET | disclosure.edinet-fsa.go.jp |

---

## Sanctions-Specific Searches

| Source | URL | Use |
|---|---|---|
| OFAC Sanctions Search | sanctionssearch.ofac.treas.gov | Direct OFAC SDN search |
| EU Sanctions Map | sanctionsmap.eu | Interactive EU sanctions by country/regime |
| UN Security Council Sanctions | scsanctions.un.org | UN consolidated sanctions list |
| UK OFSI Sanctions List | gov.uk/government/publications/financial-sanctions-consolidated-list-of-targets | UK financial sanctions |
| World Bank Debarment List | worldbank.org/en/projects-operations/procurement/debarred-firms | Debarred entities from World Bank projects |

---

## PEP & Political Data

| Source | URL | Use |
|---|---|---|
| Every Politician | everypolitician.org | Historical and current political figures worldwide |
| CIA World Factbook | cia.gov/the-world-factbook | Government structure and leaders by country |
| Wikidata | wikidata.org | Structured data on public figures |
| Wikipedia | wikipedia.org | Background information on PEPs |
| National government websites | (varies) | Official lists of ministers, parliamentarians |

---

## Court Records & Legal

| Source | URL | Coverage |
|---|---|---|
| PACER | pacer.uscourts.gov | US federal court records |
| CourtListener | courtlistener.com | Free US court opinion search |
| BAILII | bailii.org | British and Irish legal information |
| EUR-Lex | eur-lex.europa.eu | EU law and court decisions |
| WorldLII | worldlii.org | Global legal information |
| Interpol Red Notices | interpol.int/en/How-we-work/Notices/Red-Notices | International arrest warrants |
| FBI Most Wanted | fbi.gov/wanted | US most wanted lists |

---

## Adverse Media & News

### Search Strategies
When searching for adverse media, use combinations of:

**Core search terms** (combine with entity name):
- sanctions, sanctioned, designated
- money laundering, AML, financial crime
- fraud, embezzlement, corruption, bribery
- criminal, convicted, charged, indicted, arrested
- investigation, probe, enforcement
- terrorist, terrorism, financing
- tax evasion, tax fraud
- regulatory action, fine, penalty
- asset freeze, seizure, forfeiture

**Search operators**:
- `"full name" AND (sanctions OR "money laundering" OR fraud)`
- `"company name" AND (investigation OR enforcement OR penalty)`
- `"vessel name" IMO AND (sanctions OR seized OR detained)`

### News Sources
| Source | URL | Coverage |
|---|---|---|
| Google News | news.google.com | Global news aggregation |
| Reuters | reuters.com | Global financial and political news |
| Bloomberg | bloomberg.com | Financial news and data |
| OCCRP | occrp.org | Organised Crime and Corruption Reporting |
| Global Witness | globalwitness.org | Corruption and natural resource exploitation |
| Transparency International | transparency.org | Corruption research and reports |
| FinCEN Files | icij.org/investigations/fincen-files | Leaked suspicious activity reports |
| ACAMS moneylaundering.com | moneylaundering.com | AML news and resources |

---

## Maritime / Vessel Sources

| Source | URL | Use |
|---|---|---|
| MarineTraffic | marinetraffic.com | Live vessel tracking, port calls, ownership |
| VesselFinder | vesselfinder.com | Vessel tracking and fleet information |
| Equasis | equasis.org | Ship safety and inspection data (free, registration required) |
| FleetMon | fleetmon.com | Vessel tracking and port data |
| IMO GISIS | gisis.imo.org | IMO ship and company data |
| Lloyd's List Intelligence | lloydslistintelligence.com | Maritime intelligence (paid) |
| Windward | windward.ai | Maritime risk intelligence (paid) |

### Vessel Investigation Techniques
1. **Ownership trail**: Check IMO GISIS and Equasis for registered owner, DOC company, group beneficial owner
2. **Flag history**: Look for frequent flag changes (flag hopping) which may indicate sanctions evasion
3. **AIS gaps**: Check MarineTraffic for periods where AIS was switched off (dark activity)
4. **Port calls**: Review port call history for visits to sanctioned jurisdictions
5. **STS transfers**: Look for ship-to-ship transfers, especially near sanctioned countries
6. **Name changes**: Check previous vessel names for sanctions history

---

## Social Media & Digital

| Source | URL | Use |
|---|---|---|
| LinkedIn | linkedin.com | Professional profiles, employment history, connections |
| Twitter/X | x.com | Public statements, associations |
| Facebook | facebook.com | Personal connections, location data |
| Instagram | instagram.com | Lifestyle, location, associations |
| Telegram | telegram.org | Messaging groups (some public channels) |
| Wayback Machine | web.archive.org | Historical website snapshots |
| Google Cache | (Google search: cache:url) | Cached versions of web pages |

---

## Financial & Regulatory

| Source | URL | Use |
|---|---|---|
| SEC Enforcement Actions | sec.gov/litigation | US securities enforcement |
| FCA Register | register.fca.org.uk | UK financial services register |
| FCA Enforcement | fca.org.uk/news/enforcement | UK enforcement actions |
| FINRA BrokerCheck | brokercheck.finra.org | US broker/adviser background checks |
| FDIC BankFind | banks.data.fdic.gov | US bank information |
| SFC Register | sfc.hk | Hong Kong securities regulator |
| MAS Register | eservices.mas.gov.sg/fid | Singapore financial register |
| ASIC Banned List | asic.gov.au | Australian banned and disqualified persons |

---

## Crypto / Blockchain

| Source | URL | Use |
|---|---|---|
| Blockchain Explorer | blockchain.com/explorer | Bitcoin transaction lookup |
| Etherscan | etherscan.io | Ethereum address and transaction lookup |
| OFAC SDN Crypto Addresses | (included in OFAC SDN list) | Sanctioned cryptocurrency wallet addresses |
| Chainalysis Reactor | chainalysis.com | Blockchain analysis (paid, law enforcement) |
| Crystal Blockchain | crystalblockchain.com | Crypto compliance tool (paid) |

---

## Property & Asset Registries

| Source | URL | Coverage |
|---|---|---|
| UK Land Registry | gov.uk/search-property-information | UK property ownership |
| Overseas Entities Register | find-and-update.company-information.service.gov.uk | UK property owned by overseas entities |
| US County Records | (varies by county) | US property and court records |
| OpenStreetMap | openstreetmap.org | Geographic/location verification |

---

## Investigation Best Practices

1. **Document everything**: Save URLs, screenshots, dates of access
2. **Cross-reference**: Never rely on a single source - corroborate across multiple sources
3. **Check dates**: Ensure information is current and relevant
4. **Consider aliases**: Search all known name variations and transliterations
5. **Check associates**: Investigate known associates and connected entities
6. **Verify identity**: Confirm you are researching the correct individual/entity (common name problem)
7. **Language**: Search in the subject's native language as well as English
8. **Archive**: Use Wayback Machine for deleted or changed web content
