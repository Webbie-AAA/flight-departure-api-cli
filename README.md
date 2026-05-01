# Flight Departure API — CLI Tool

A command-line tool that queries a live flight departures API and displays real-time departure information for airports and countries. Results are formatted in the terminal using `rich` for a clean, readable output.

## Tech Stack

- **Language:** Python
- **Libraries:** requests, rich, countryflag
- **Testing:** pytest, requests-mock, pytest-cov
- **Code quality:** pylint, ESLint, Prettier

## Project Structure

```
flight-departure-api-cli/
├── airports/         # Airport lookup and departure query logic
├── countries/        # Country-level filtering logic
├── coding_problems/  # Practice problems completed during the programme
├── requirements.txt
└── .pylintrc / .eslintrc.json / .prettierrc
```

## Features

- Queries a live flight departures API by airport or country
- Displays departure boards in a formatted, colour-coded terminal UI via `rich`
- Country flag rendering in the terminal using `countryflag`
- API calls mocked in tests using `requests-mock` for reliable, offline testing
- Coverage reporting via `pytest-cov`

## Setup

```bash
git clone https://github.com/Webbie-AAA/flight-departure-api-cli
cd flight-departure-api-cli
pip install -r requirements.txt
```

Set your API key as an environment variable:

```
FLIGHT_API_KEY=<your-api-key>
```

Then run:

```bash
python airports/main.py
```

## Tests

```bash
pytest --cov
```

## Context

Built as part of the Sigma Labs Data Engineering Training Programme (Dec 2025 – Feb 2026).
