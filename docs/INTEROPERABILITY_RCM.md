# Stage 9: healthcare interoperability and RCM

Use interoperability_report(text, approved=True) for preliminary FHIR R4 collection Bundle and explicit diagnosis coding candidates. Only synthetic or approved de-identified inputs. Observations omit inferred units and nonfinite values. Three illustrative LOINC mappings are notes only, pending specimen and method confirmation. Two illustrative ICD-10 mappings match exact diagnosis lines, not inferred conditions. No full terminology dataset, jurisdiction-specific coding rules, official validator, patient linkage or FHIR server integration yet.

Use review_claim(record, approved=True) with a synthetic dictionary containing claim_id, patient_id, provider_id, service_date (ISO date), currency, total and items (list of amount dictionaries). Decimal arithmetic checks totals, missing fields and malformed/negative amounts. No eligibility, coverage, fraud, reimbursement or submission decision. All outputs require human review.

References for subsequent verification: https://hl7.org/fhir/R4/ ; https://loinc.org/ ; https://icd.who.int/ . Full terminology licensing and release versions must be reviewed before expansion. No paid API or real patient data required. CI verification pending.
