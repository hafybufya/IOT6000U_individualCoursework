# 4CarersAI – System Architecture v3

Changes since v1: four themed pages, conversation memory, three-tier crisis check,
moderation layer, fixed helpline notes appended to AI replies.
Changes since v2: read-aloud (text-to-speech) using on-device browser voices.

```mermaid
flowchart TD
    subgraph DEVICE["User's browser"]
        U["Carer"]
        NAV["Top navigation<br/>Home · Translation Lounge · Emotional Support · Medical Support"]
        UI["Themed chat page<br/>ui/views.py, ui/chat.py, ui/theme.py"]
        TTS["Read aloud<br/>browser Web Speech API, on-device voices only<br/>ui/speech.py + pipeline/speech.py"]
        SS[("Session memory per page<br/>display history + redacted AI memory<br/>never written to disk")]
    end

    subgraph SERVER["App server (local machine for the PoC)"]
        ORC["Orchestrator<br/>orchestrator.py"]
        CR{"Crisis check v3<br/>guardrails.py<br/>self / other / concern / none"}
        INJ{"Prompt injection check<br/>guardrails.py"}
        FIX["Fixed responses<br/>crisis signposting: 999, NHS 111, Samaritans 116 123, Shout 85258<br/>or injection refusal"]
        PII["PII redaction<br/>regex + Microsoft Presidio"]
        CFG{"API key configured?"}
        DEMO["Demo response"]
        SP["System prompt + page prompt + last 12 redacted messages<br/>llm.py, modes.py"]
        NOTE["Append fixed helpline note<br/>(other / concern tiers)"]
        ERR["Safe error message"]
        RESP["Response returned"]
    end

    subgraph EXT["Third-party AI service (trust boundary)"]
        MOD["OpenAI moderation<br/>self_harm_intent"]
        LLM["OpenAI API<br/>GPT-4o-mini"]
    end

    U --> NAV --> UI
    UI <--> SS
    UI -->|message + redacted history + page| ORC
    ORC --> CR
    CR -->|self| FIX
    CR -->|other / concern / none| INJ
    INJ -->|detected| FIX
    INJ -->|no| PII
    PII --> CFG
    CFG -->|no key| DEMO
    CFG -->|key present| MOD
    MOD -->|self-harm intent| FIX
    MOD -->|clear, or skipped for 'other'| SP
    SP -->|redacted text only| LLM
    LLM --> NOTE --> RESP
    LLM -.->|API failure| ERR
    FIX --> RESP
    DEMO --> NOTE
    ERR --> RESP
    RESP --> UI
    UI -->|reply text, stays on device| TTS

    style EXT fill:#fdecea,stroke:#c0392b,stroke-width:2px,stroke-dasharray: 5 5
    style FIX fill:#fff4e5,stroke:#e67e22
    style TTS fill:#e8f6ef,stroke:#27ae60
    style PII fill:#e8f6ef,stroke:#27ae60
```
