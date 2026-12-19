# CAVAM

**Clinical workflow and healthcare operations prototype**

CAVAM explores how digital tools can reduce documentation burden, improve visibility into ward operations, and support collaboration between healthcare professionals. It is an independent project informed by clinical nursing experience and an interest in healthcare IT and workflow improvement.

## Current prototype

The public repository contains a Python/Streamlit application for a simulated 12-bed hospital ward.

| Feature | Current implementation |
| --- | --- |
| Bedside documentation | Vital signs, pain scores, care logs, repositioning and suction records |
| Device management | Infusion records, device observations and checklist-based status updates |
| Documentation workflow | Draft generation from selected care logs, an editable draft pool and a simulated double-check process |
| Staff workload dashboard | Example physical and mental condition indicators and a fatigue trend chart using mock data |
| Incident review | A demonstration of how workload and nurse-call activity could be presented together during incident review |
| Discharge support (Imigi) | Structured observation input for healthcare assistants, manual two-axis assessment and illustrative rule-based suggestions |

## Design approach

- Reduce repetitive input through simple interfaces and structured records.
- Preserve human review and approval in documentation workflows.
- Explore how staff workload and operational context can inform workflow improvement.
- Support collaboration between nurses, healthcare assistants and managers.

The broader CAVAM concept also explores AI-assisted documentation, privacy-conscious processing, and integration with existing enterprise systems. These are future design directions, not capabilities of the current public prototype.

## Repository structure

| File | Description |
| --- | --- |
| `app.py` | Main Streamlit application, clinical and management screens |
| `models.py` | Patient, device and staff session data models, mock ward generator and interval-based estimation |
| `discharge_tracker.py` | Separate experimental discharge-support interface |

**Technology:** Python, Streamlit, Pandas, NumPy and Python dataclasses.

## Run locally

With Python 3 installed:

```sh
git clone https://github.com/taku-kawamoto/CAVAM.git
cd CAVAM
python -m venv .venv
source .venv/bin/activate
python -m pip install streamlit pandas numpy
python -m streamlit run app.py
```

Select a demonstration staff profile to explore the clinical or management screens. The application uses simulated data and Streamlit session state.

## Demonstrations

- [Project concept and architectural vision](https://youtu.be/cDFY7oq2jqc?si=MEk3hoObb3-fPp3P)
- [MVP and matrix interface demo](https://youtu.be/NqFRfNlxmWg?si=z8q1gEdcbwtThuxP)

### Conceptual architecture

![CAVAM conceptual architecture](IMG_0133.jpeg)

The videos and architecture illustrate the project's broader design vision and may include features beyond the current code.

## Historical NurseCanvas pilot evaluation

[Read the retrospective evaluation report and next-study protocol](docs/evaluations/nursecanvas-pilot-reanalysis-2026-12-19/README.md) — Japanese report with an English executive summary, pseudonymized measurements, reproducible calculations and source limitations.

In a historical exploratory evaluation with **two external nurses**, mean recorded input time was 232.50 seconds for keyboard input and 165.75 seconds for NurseCanvas (66.75 seconds / 28.7% less recorded time). Task equivalence, record quality and full workflow time were not documented. The tested build could not be identified, so these observations do **not** validate the current code, an AI-specific effect, clinical safety or financial ROI.

## Scope and limitations

This is an exploratory software prototype, not a production clinical system. It uses mock data, preset staff profiles, simple calculations and illustrative rules. The public code does not implement an external LLM integration, production authentication, persistent clinical records or live electronic health record integration. The demonstration approval flow is not a secure access-control mechanism.

The workload and incident views are illustrative, not validated analytics or evidence of causality. Clinical suggestions are not validated decision-support tools. Do not enter real patient or employee information or use this software for clinical decisions.

Production deployment would require appropriate security and privacy controls, access management, auditability, clinical validation and organizational approval.

## About the project

Developed as a personal portfolio project at the intersection of clinical nursing, healthcare operations and information technology, with a focus on translating frontline workflow needs into practical software prototypes.

---

**日本語概要:** CAVAMは、看護記録・確認業務・職員の負荷の可視化・退院支援などの業務改善を検討するための個人開発プロトタイプです。公開版は仮想病棟データを用いたデモであり、実際の医療業務や臨床判断に使用するものではありません。

