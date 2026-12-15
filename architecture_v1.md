# 4CarersAI – System Architecture

**Version:** 1.0  
**Status:** Prototype

## 1. Overview

4CarersAI is an AI-powered assistant prototype designed to support unpaid carers through conversational assistance, emotional support and general guidance.

The application uses a modular Python architecture, separating the user interface, AI processing, configuration and safety mechanisms.

## 2. System Architecture

```mermaid
flowchart TD
    A[User] --> B[app.py - Streamlit]
    B --> C[orchestrator.py]
    C --> D[guardrails.py]
    D --> E{Crisis detected?}
    E -->|Yes| F[Crisis signposting]
    E -->|No| G[PII redaction]
    G --> H[AI processing]
    H --> I[Response returned]
    F --> I
    I --> B
```

*Illustrative flow; verify against the implemented code.*

## 3. Main Components

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit user interface |
| `orchestrator.py` | Coordinates assistant responses |
| `config.py` | Checks AI configuration |
| `guardrails.py` | Crisis detection and PII redaction |
| `system_prompt.md` | Defines assistant behaviour |
| `crisis_response.md` | Stores crisis signposting guidance |
| `tests/` | Automated testing |
| `evaluation/` | Manual evaluation |

## 4. Data Flow

1. User submits a message through Streamlit.
2. The orchestrator receives the message.
3. Guardrails check for selected crisis-related language.
4. Crisis messages receive predefined signposting.
5. Other messages undergo basic PII redaction.
6. The application processes the message using its configured response pathway.
7. The response is displayed to the user.

## 5. Privacy and Safety

The prototype includes basic email and UK phone number redaction, keyword-based crisis detection and predefined UK crisis signposting.

These mechanisms have limitations and are not comprehensive privacy protection or clinically validated safeguarding systems.

## 6. Technology Stack

- Python
- Streamlit
- Pytest
- Regular expressions
- CSV and Markdown
- AI API integration (when configured)

## 7. Future Improvements

- Improve safety detection.
- Expand privacy protection.
- Extend automated testing and evaluation.
- Improve response quality and accessibility.