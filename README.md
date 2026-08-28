# RazorRevive Nexus

### Graph-Powered Multi-Agent Revenue Recovery for Razorpay Merchants

RazorRevive Nexus is an explainable, safety-bounded revenue recovery system for failed payments, abandoned checkouts, and overdue invoices. It diagnoses revenue loss, retrieves evidence from a Recovery Intelligence Graph, selects a bounded intervention, creates a Razorpay Test Mode Payment Link, and records every decision in an audit trail.

> Most recovery systems send the same reminder to everyone. RazorRevive Nexus remembers what worked, for whom, under which payment condition, and uses that evidence to choose the next safe action.

## Razorpay AI Buildathon

- **Track:** AI Revenue Recovery
- **Payment environment:** Razorpay Test Mode only
- **Dataset:** Reproducible synthetic payment and recovery records
- **Real customer data:** Not used
- **Core objective:** Detect revenue at risk, choose the right intervention, execute safely, and measure the outcome

## End-to-End Workflow

```mermaid
flowchart TD
    A["Payment failure or abandonment"] --> B["Detection Agent"]
    B --> C["Diagnosis Agent"]
    C --> D["Recovery Intelligence Graph"]
    D --> E["Strategy Agent"]
    E --> F["Safety Agent"]
    F --> G{"Policy approved?"}
    G -->|Yes| H["Razorpay Payment Link"]
    G -->|No| I["Stop or human escalation"]
    H --> J["Customer communication"]
    J --> K["Verified webhook outcome"]
    K --> L["Audit trail and graph memory"]
```

## Working Modules

### Recovery Command Center

- Revenue at risk, simulated recovery, conversion, and active interventions
- Performance trend, live agent activity, and recovery funnel

### Recovery Control Room

Runs the complete orchestration pipeline: detection, diagnosis, graph retrieval, strategy selection, policy validation, Payment Link creation, communication, and audit logging.

### Recovery Intelligence Graph

An interactive graph connects customers, transactions, products, payment methods, failure reasons, strategies, and outcomes. Hoverable nodes explain the closest historical evidence.

### Strategy Experiment Lab

Trains a recovery model and evaluates generic reminders, business rules, ML targeting, and the Graph-safe Agent on an unseen held-out test set.

### Webhook Security Center

- HMAC-SHA256 signature verification
- Forged webhook rejection
- Valid payment-event acceptance
- Duplicate-event protection and idempotent processing

### Merchant Policy Studio

Merchants configure maximum autonomous value, discount caps, attempt limits, cooldowns, approved channels, quiet hours, opt-out requirements, and reasons requiring human review. The Safety Agent loads the policy dynamically.

## Multi-Agent System

| Agent | Responsibility |
|---|---|
| Detection Agent | Finds and prioritizes revenue-risk events |
| Diagnosis Agent | Classifies likely payment and checkout failures |
| Graph Agent | Retrieves similar historical cases and outcomes |
| Strategy Agent | Selects the evidence-supported next action |
| Safety Agent | Approves, blocks, delays, or escalates interventions |
| Communication Agent | Produces safe English, Hindi, or Hinglish messages |

## Graph Scale

| Metric | Value |
|---|---:|
| Synthetic transactions | 1,000 |
| Unique customers | 376 |
| Graph nodes | 1,410 |
| Graph relationships | 6,000 |
| Products | 8 |
| Payment methods | 5 |
| Failure reasons | 14 |
| Recovery strategies | 5 |
| Outcome types | 2 |

## Demonstration Scenarios

### Approved Recovery

A ₹15,903.37 payment fails because of a temporary bank issue. The system analyses 25 similar cases, recommends a personalized Payment Link, validates the action, generates safe communication, and records the decision.

### High-Value Escalation

A ₹22,229.17 transaction exceeds the ₹20,000 autonomous threshold. The system still generates an evidence-supported recommendation, but the Safety Agent refuses autonomous execution and requests human approval.

### Webhook Attack and Duplicate

A forged webhook is rejected, a correctly signed `payment_link.paid` event is accepted, and the repeated event is safely ignored.

## Safety Principles

- Explain every financial action
- Keep autonomous actions bounded
- Require approval for high-value or sensitive cases
- Stop communication after successful payment
- Respect attempt limits, cooldowns, channels, and quiet hours
- Reject invalid webhook signatures and duplicate events
- Never expose sensitive failure details to customers
- Clearly label synthetic outcomes

## Technology Stack

| Layer | Technology |
|---|---|
| Dashboard | Streamlit |
| API | FastAPI |
| Graph engine | NetworkX |
| Machine learning | Scikit-learn |
| Data processing | Pandas, NumPy |
| Visualizations | Plotly |
| Payments | Razorpay Test Mode API |
| Persistence | SQLite, SQLAlchemy |
| Security | HMAC-SHA256 |
| Testing | Pytest |

## Project Structure

```text
razorrevive-nexus/
├── agents/             # Detection, diagnosis, strategy, safety, communication
├── api/                # FastAPI webhook API
├── config/             # Merchant safety policy
├── data/               # Reproducible synthetic records
├── models/             # SQLAlchemy audit models
├── pages/              # Interactive Streamlit modules
├── scripts/            # Dataset, database, Payment Link, webhook tools
├── services/           # Graph, Razorpay, recovery, webhook, audit services
├── tests/              # Automated tests
├── app.py
├── requirements.txt
├── .env.example
└── README.md
```

## Local Installation

```bash
git clone https://github.com/sannith868/razorrevive-nexus.git
cd razorrevive-nexus
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install and run:

```bash
pip install -r requirements.txt
python -m scripts.generate_dataset
python -m scripts.initialize_database
python -m streamlit run app.py
```

The dashboard opens at `http://localhost:8501`.

## Environment Variables

Copy `.env.example` to `.env` and add Test Mode values:

```env
RAZORPAY_KEY_ID=rzp_test_your_key_id
RAZORPAY_KEY_SECRET=your_test_secret
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret
DATABASE_URL=sqlite:///razorrevive.db
```

Never commit `.env` or use live credentials for this prototype.

## API

```bash
python -m uvicorn api.main:app --reload --port 8000
```

API documentation is available at `http://localhost:8000/docs`.

## Testing

```bash
python -m pytest -v
```

Current result: **15 tests passed**. Tests cover graph construction, similar-case retrieval, explainability, safe approval, high-value escalation, sensitive-case blocking, discount and attempt limits, Payment Link simulation, webhook signatures, idempotency, and the complete recovery pipeline.

## Data and Evaluation Integrity

All records and outcomes are synthetic. The project does not claim real merchant performance. Values are explicitly described as simulations or held-out experimental results.

## Limitations

- No production merchant or customer data is used.
- Communication is generated but not delivered through a real provider.
- NetworkX supports the local prototype; production could use a managed graph database.
- Counterfactual recovery effects require live experimentation and causal validation.
- Real webhook delivery requires a public HTTPS endpoint.

## Production Roadmap

- Managed graph database and event streaming
- Merchant-specific model training
- Contextual-bandit intervention optimization
- WhatsApp and email provider integration
- Consent, suppression-list, drift-monitoring, and A/B testing services
- Role-based approvals, observability, and alerting

## Author

**Govind Sannith Reddy**

- GitHub: [sannith868](https://github.com/sannith868)
- Repository: [RazorRevive Nexus](https://github.com/sannith868/razorrevive-nexus)

## Disclaimer

This is a student Buildathon prototype using synthetic data and Razorpay Test Mode. It does not process real customer payments or claim real-world revenue recovery.

## Live Demo
[Open RazorRevive Nexus](https://razorrevive-nexus-hvkrnawqvivedyknuhuhpd.streamlit.app/)
