# Canyon Guide — Business Value & Implementation Strategy

An academic executive decision-support prototype for evaluating a bounded hybrid AI onboarding solution. Developed by Victoria (Wei) Wang as part of a Group 8 consulting project at the University of Utah MSBA program.

## Features
- Business baseline and value proposition
- Interactive economic ROI, payback and break-even simulator
- Conservative, base and optimistic scenarios
- Organizational readiness assessment, 90-day pilot and KPI scorecard
- Governance stopping rules and management decision framework

## Run locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Assumptions and limitations
Case aggregate baselines are from the team project report. All costs, time savings, adoption rates and targets are illustrative planning assumptions, not measured outcomes. Labor capacity value is not guaranteed cash savings. The default model assumes 12 months of benefits and 12 months of operating costs; choose nine benefit months to represent a three-month preparation/pilot period. Payback is steady-state only. This standalone simulator does not connect to live employee data, AI APIs, or the team's n8n workflow. No employee records, policy documents or credentials are included. Confirm course/client permission before public distribution of case aggregate data.
