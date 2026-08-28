# RazorRevive AI

An explainable, safety-bounded revenue recovery agent for Razorpay merchants. It detects revenue at risk, diagnoses likely causes, recommends an intervention, creates a recovery journey, and measures recovered money across a batch.

## Demo capabilities

- Failed-payment, abandoned-checkout, and overdue-invoice detection
- Recovery-probability scoring and reason diagnosis
- Bounded interventions with discount caps, cooldowns, and escalation
- English/Hinglish recovery message generation
- Live recovery queue, customer timeline, audit trail, and batch metrics
- Simulation mode that works without credentials
- Razorpay Test Mode credential readiness

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.generate_dataset
python -m scripts.initialize_database
streamlit run app.py
```

Never commit `.env` or live payment credentials.

## Test

```bash
pytest -q
```

All dashboard outcomes are explicitly marked as synthetic simulation results. Razorpay calls default to simulation; Test Mode calls require an explicit `execute=True` change.
