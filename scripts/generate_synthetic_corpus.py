"""Generate deterministic, entirely synthetic document-text examples for pipeline testing.

These examples are not patient records, clinical evidence, or a substitute for a
licensed and appropriately governed real-world evaluation corpus.
"""
import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TEMPLATES = {
    "laboratory_report": [
        ("LABORATORY INVESTIGATION", "Specimen: {specimen}", "Haemoglobin: {hb} g/dL", "Fasting glucose: {glucose} mg/dL", "Laboratory observations are listed for review."),
        ("CLINICAL PATHOLOGY REPORT", "Sample type: {specimen}", "Complete blood count", "WBC count: {wbc} cells/uL", "Platelet count: {platelets} cells/uL"),
        ("BIOCHEMISTRY RESULTS", "Specimen received: {specimen}", "HbA1c: {a1c} %", "Creatinine: {creatinine} mg/dL", "Results require review against the original report."),
        ("LIPID PROFILE", "Sample: {specimen}", "Total cholesterol: {cholesterol} mg/dL", "HDL: {hdl} mg/dL", "LDL: {ldl} mg/dL", "Triglycerides: {triglycerides} mg/dL"),
    ],
    "prescription": [
        ("PRESCRIPTION", "Medicine: {medicine}", "Strength: {strength}", "Dose: {dose}", "Frequency: {frequency}", "Route: oral", "Duration: {duration}"),
        ("MEDICATION ORDER", "Rx", "{medicine} {strength}", "Take {dose} {frequency}", "Route: oral", "Duration: {duration}", "Follow the prescriber's verified instructions."),
        ("PHARMACY PRESCRIPTION", "Drug: {medicine}", "Dosage form: tablet", "Instruction: {dose}, {frequency}", "Course: {duration}"),
        ("OUTPATIENT MEDICINE NOTE", "Prescribed item: {medicine}", "Strength: {strength}", "Administration: {frequency}", "Duration: {duration}"),
    ],
    "discharge_summary": [
        ("HOSPITAL DISCHARGE SUMMARY", "Admission date: {date}", "Discharge date: {date2}", "Hospital course: synthetic example narrative for software testing.", "Discharge advice: follow-up review as documented."),
        ("INPATIENT DISCHARGE REPORT", "Reason for admission: synthetic test scenario.", "Treatment course: example text only.", "Date of discharge: {date2}", "Follow-up: review with the responsible care team."),
        ("DISCHARGE NOTE", "Admission: {date}", "Hospital course: illustrative synthetic text.", "Discharged on: {date2}", "Discharge instructions: see source document."),
        ("SUMMARY AT DISCHARGE", "Inpatient stay completed in this synthetic example.", "Clinical course: sample narrative.", "Date of discharge: {date2}", "Follow-up advice: sample text."),
    ],
    "clinical_note": [
        ("CLINICAL NOTE", "Chief complaint: {complaint}", "History of present illness: synthetic example.", "Physical examination: sample findings for parser testing.", "Assessment: illustrative note.", "Plan: clinician review."),
        ("OUTPATIENT REVIEW", "Presenting concern: {complaint}", "History: synthetic text for software testing.", "Examination: sample text.", "Assessment and plan: refer to source note."),
        ("PROGRESS NOTE", "Chief complaint: {complaint}", "Examination findings: synthetic example.", "Assessment: sample assessment text.", "Plan: follow-up documented in source."),
        ("CONSULTATION NOTE", "History of present illness: synthetic scenario.", "Physical examination: example content.", "Assessment: sample only.", "Plan: review source record."),
    ],
    "referral_letter": [
        ("REFERRAL LETTER", "Dear Consultant,", "Reason for referral: {complaint}", "Kindly review this synthetic example.", "Relevant notes: sample text only."),
        ("SPECIALIST REFERRAL", "Referred to: specialist service", "Clinical question: {complaint}", "Please provide specialist opinion.", "Enclosures: illustrative documents."),
        ("CONSULTANT REQUEST", "Dear Consultant,", "I am referring this example for review of {complaint}.", "Kindly assess and advise.", "This is synthetic training text."),
        ("INTER-DEPARTMENT REFERRAL", "Referral reason: {complaint}", "Referred to specialist for opinion.", "Please review the accompanying synthetic note."),
    ],
    "unclassified": [
        ("GENERAL DOCUMENT", "This is a synthetic administrative document.", "No medical document category is stated.", "Reference note: {topic}."),
        ("OFFICE MEMORANDUM", "Subject: {topic}", "Please review the attached administrative information.", "This example contains no clinical report structure."),
        ("DOCUMENT RECEIPT", "Received item: {topic}", "Administrative processing note.", "No prescription, laboratory or discharge content."),
        ("GENERAL CORRESPONDENCE", "Regarding {topic}.", "Please retain this administrative correspondence.", "No clinical assessment is included."),
    ],
}

VALUES = {
    "specimen": ["synthetic blood sample", "simulated serum sample", "example specimen"],
    "hb": ["12.8", "13.4", "14.1", "11.9"],
    "glucose": ["92", "104", "87", "110"],
    "wbc": ["6200", "7100", "5800", "6900"],
    "platelets": ["245000", "278000", "231000", "260000"],
    "a1c": ["5.4", "5.8", "5.2", "6.0"],
    "creatinine": ["0.8", "1.0", "0.9", "1.1"],
    "cholesterol": ["180", "192", "168", "205"],
    "hdl": ["48", "52", "44", "50"],
    "ldl": ["108", "116", "98", "125"],
    "triglycerides": ["120", "135", "110", "145"],
    "medicine": ["Examplemed", "Samplecillin", "Demonstration tablet", "Syntheticcare"],
    "strength": ["250 mg", "500 mg", "10 mg", "5 mg"],
    "dose": ["one tablet", "one capsule", "half tablet"],
    "frequency": ["once daily", "twice daily", "every 8 hours"],
    "duration": ["3 days", "5 days", "7 days"],
    "date": ["2026-01-12", "2026-02-18", "2026-03-05", "2026-04-21"],
    "date2": ["2026-01-15", "2026-02-22", "2026-03-09", "2026-04-25"],
    "complaint": ["a sample symptom", "a fictional concern", "an illustrative complaint"],
    "topic": ["equipment inventory", "appointment scheduling", "records administration"],
}

def generate_records(seed: int = 2026, examples_per_template: int = 2) -> list[dict]:
    if examples_per_template < 1:
        raise ValueError("examples_per_template must be at least 1.")
    rng = random.Random(seed)
    records = []
    for label, templates in TEMPLATES.items():
        for template_index, template in enumerate(templates):
            group_id = f"synthetic-{label}-layout-{template_index + 1:02d}"
            for sample_index in range(examples_per_template):
                values = {key: rng.choice(options) for key, options in VALUES.items()}
                lines = [part.format(**values) for part in template]
                # Minor deterministic variation without changing the document label.
                if sample_index % 2:
                    lines = [lines[0], *reversed(lines[1:])]
                lines.append(f"Synthetic sample reference: {label}-{template_index + 1}-{sample_index + 1}.")
                records.append({
                    "document_id": f"synthetic-{label}-{template_index + 1:02d}-{sample_index + 1:02d}",
                    "group_id": group_id,
                    "text": "\n".join(lines),
                    "label": label,
                    "source": "MEDLUNA-AI synthetic generator",
                    "synthetic": True,
                })
    rng.shuffle(records)
    return records

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data/generated/synthetic_documents.jsonl")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--examples-per-template", type=int, default=2)
    args = parser.parse_args()
    records = generate_records(args.seed, args.examples_per_template)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Generated {len(records)} synthetic records across {len(TEMPLATES)} labels.")
    print(f"Output: {args.out}")
    print("Synthetic-only: do not report these results as clinical or real-world performance.")

if __name__ == "__main__":
    main()
