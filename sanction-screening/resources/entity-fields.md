# Entity Fields Reference

This file defines the required and optional fields for each entity type during screening.
Users can customise these fields to match their compliance programme requirements.

---

## Score Thresholds (Configurable)

| Classification | Score Range | Description |
|---|---|---|
| True Match | >= 0.80 | High confidence match - multiple data points confirmed |
| Potential Match | 0.50 - 0.79 | Partial match - requires L2 OSINT investigation |
| No Match | < 0.50 | No credible match found |

---

## Individual (Schema: `Person`)

### Required Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Full Legal Name | Complete legal name as per ID document | `name` | John Michael Smith |
| Date of Birth | Full DOB or Year of Birth | `birthDate` | 1975-03-15 or 1975 |
| Nationality | Country of nationality | `nationality` | GB |
| Country/Region | Domicile country or address | `country` | United Kingdom |

### Strongly Recommended Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| First Name | Given/first name | `firstName` | John |
| Last Name | Family/surname | `lastName` | Smith |
| Middle Name | Middle name(s) | `middleName` | Michael |
| Aliases | Known aliases or alternative names | `alias` | Johnny Smith |
| Gender | Male/Female/Other | `gender` | male |
| Place of Birth | City/country of birth | `birthPlace` | London, UK |

### Optional Fields (Enhance Matching)
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Passport Number | Passport document number | `passportNumber` | AB1234567 |
| National ID Number | National ID or equivalent | `idNumber` | 123-45-6789 |
| Address | Full residential address | `address` | 10 Downing St, London |
| Email | Email address(es) | `email` | john@example.com |
| Phone | Phone number(s) | `phone` | +44 7700 900000 |
| Social Media | Social media profiles/URLs | `website` | linkedin.com/in/johnsmith |
| Father's Name | Father's full name | `fatherName` | Robert Smith |
| Mother's Name | Mother's full name | `motherName` | Jane Smith |
| Tax ID | Tax identification number | `taxNumber` | GB123456789 |

### Additional Context (Not sent to API, used by L2 OSINT)
- Occupation / Job Title
- Employer / Company Affiliation
- Known Associates
- Source of Wealth
- Purpose of Business Relationship
- Any documents provided (passport scan, utility bill, etc.)

---

## Organisation (Schema: `Organization` or `Company`)

### Required Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Legal Name | Full registered legal name | `name` | Acme Holdings Ltd |
| Jurisdiction | Country of incorporation | `jurisdiction` | GB |
| Country/Region | Primary operating country | `country` | United Kingdom |

### Strongly Recommended Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Registration Number | Company registration number | `registrationNumber` | 12345678 |
| Tax/VAT Number | Tax or VAT identification | `taxNumber` / `vatCode` | GB123456789 |
| Aliases / Trading Names | Alternative or trading names | `alias` | Acme Corp |
| Incorporation Date | Date of incorporation | `incorporationDate` | 2005-06-15 |
| Sector / Industry | Business sector | `sector` | Financial Services |
| Legal Form | Entity type (Ltd, LLC, etc.) | `legalForm` | Private Limited Company |

### Optional Fields (Enhance Matching)
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| LEI Code | Legal Entity Identifier | `leiCode` | 5493001KJTIIGC8Y1R12 |
| DUNS Number | D&B DUNS number | `dunsCode` | 123456789 |
| Website | Company website | `website` | www.acme.com |
| Email | Company email | `email` | info@acme.com |
| Phone | Company phone | `phone` | +44 20 7946 0958 |
| Address | Registered office address | `address` | 1 Company Lane, London |
| OpenCorporates URL | OpenCorporates profile | `opencorporatesUrl` | opencorporates.com/companies/gb/12345678 |
| Status | Active/Dissolved/Struck Off | `status` | active |

### Additional Context (Not sent to API, used by L2 OSINT)
- Directors / Officers (names)
- Ultimate Beneficial Owners (UBOs)
- Shareholders (significant)
- Parent Company / Group Structure
- Subsidiaries
- Source of Funds
- Nature of Business
- Any corporate documents provided

---

## Vessel (Schema: `Vessel`)

### Required Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Vessel Name | Current name of vessel | `name` | MV Ocean Star |
| IMO Number | International Maritime Organisation number | `imoNumber` | 9876543 |
| Flag State | Current flag state | `flag` | Panama |

### Strongly Recommended Fields
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| MMSI | Maritime Mobile Service Identity | `mmsi` | 123456789 |
| Call Sign | Radio call sign | `callSign` | D5AB7 |
| Vessel Type | Type of vessel | `type` | Bulk Carrier |
| Tonnage | Gross tonnage | `tonnage` | 45000 |
| Owner/Operator | Name of owner or operator | `owner` | Ocean Shipping Ltd |

### Optional Fields (Enhance Matching)
| Field | Description | OpenSanctions Property | Example |
|---|---|---|---|
| Registration Number | Port of registry number | `registrationNumber` | PAN-2020-1234 |
| Build Date | Year/date of construction | `buildDate` | 2015 |
| Past Flags | Previous flag states | `pastFlags` | Liberia, Marshall Islands |
| Previous Names | Former vessel names | `previousName` | MV Sea Star |
| Model | Vessel model | `model` | Capesize |
| Gross Registered Tonnage | GRT | `grossRegisteredTonnage` | 42000 |
| Deadweight Tonnage | DWT | `deadweightTonnage` | 55000 |
| Country | Country association | `country` | Panama |

### Additional Context (Not sent to API, used by L2 OSINT)
- Current Location / Last Known Port
- Recent Port Calls
- Charterer Information
- Cargo Details
- AIS History (gaps, dark periods)
- Ship-to-Ship Transfer History
- Classification Society
- P&I Club
