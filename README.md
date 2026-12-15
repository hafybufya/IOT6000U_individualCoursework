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
    subgraph U["User interface"]
        A["Carer"]
        B["Streamlit web app"]
    end

    subgraph P["Python application"]
        C["PII detection and redaction"]
        D{"Crisis / safety check"}
        E["Safe signposting response"]
        F["System prompt"]
        G["Output safety check"]
    end

    subgraph AI["AI service"]
        H["LLM API"]
    end

    A --> B
    B --> C
    C --> D
    D -->|"Crisis detected"| E
    D -->|"Safe input"| F
    F --> H
    H --> G
    G -->|"Safe response"| B
    G -->|"Unsafe response"| E
    E --> B

```

```
