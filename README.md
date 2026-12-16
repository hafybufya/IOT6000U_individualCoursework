# 4CarersAI 💜

**An AI-powered assistant prototype designed to support unpaid carers.**

## About

4CarersAI explores how generative AI can make everyday support more accessible for unpaid carers.

The prototype aims to provide:
- Writing assistance.
- General emotional support.
- Health-related guidance within appropriate boundaries.
- Crisis signposting.

## Technology

- Python
- Streamlit
- Pytest
- AI API integration

## Project Structure

```text
├── app.py
├── pipeline/
├── prompts/
├── tests/
├── evaluation/
├── requirements.txt
├── requirements-local.txt
├── architecture_v1.md
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/hafybufya/IOT6000U_individualCoursework.git
cd IOT6000U_individualCoursework
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements-local.txt
```

Configure any required AI API credentials using the project's configuration instructions.

## Running the Application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Testing

Run automated tests:

```bash
python -m pytest tests/ -v
```

Manual evaluation scenarios and results are stored in the `evaluation/` directory.

## Safety and Limitations

4CarersAI is an experimental prototype, not a replacement for professional medical, mental health or emergency support.

Its crisis detection and personal information redaction are basic demonstrations and are not comprehensive or clinically validated.

## Documentation

See [`architecture_v1.md`](architecture_v1.md) for the system architecture and component descriptions.

## Project Status

Currently under development as an individual software engineering coursework project.