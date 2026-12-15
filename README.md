# IOT6000U_individualCoursework

Module Code IOT6000U
Module Title Digital Innovation and Product Development
Module Organiser(s) Jonathan Jackson & Alim Gias
Assessment 002 Individual Coursework
Weighting (%) 80%
Deadline Tuesday 12th January 2027, 23:59
Duration / Length 3000 words




## Process Flow Diagram

```mermaid
flowchart LR
    subgraph D["User device (mobile browser / PWA)"]
        U["Carer"]
        UI["Web front end<br/>(Streamlit)"]
    end

    subgraph S["App server (UK-hosted)"]
        RL["Rate limiter"]
        PII["PII redaction<br/>(Microsoft Presidio)"]
        IG{"Input guardrail<br/>crisis keywords +<br/>moderation"}
        ESC["Crisis response<br/>Samaritans 116 123<br/>NHS 111 / 999"]
        SP["System prompt<br/>(signpost, don't diagnose)"]
        OG{"Output moderation<br/>+ safety check"}
        ENV[("Secrets<br/>(.env, not in repo)")]
    end

    subgraph AI["Third-party AI services"]
        STT["Speech-to-text<br/>(Whisper)"]
        LLM["LLM<br/>(GPT-4o-mini,<br/>Azure OpenAI UK South)"]
        TTS["Text-to-speech<br/>(Azure Speech)"]
    end

    U -- "voice" --> UI
    UI --> RL --> STT
    STT -- "transcript" --> PII
    PII -- "redacted text" --> IG
    IG -- "crisis detected" --> ESC
    IG -- "safe" --> SP --> LLM
    LLM --> OG
    OG -- "unsafe" --> ESC
    OG -- "safe" --> TTS
    ESC --> TTS
    TTS -- "audio + text" --> UI
    ENV -.-> LLM
    ENV -.-> STT
    ENV -.-> TTS
```
