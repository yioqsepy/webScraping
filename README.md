# Web Scraper with GUI

Web scraping tool with web interface for searching text on any webpage.

## Requirements

- Python 3.8+
- Ver requirements.txt

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python app.py
```

Then open http://localhost:5000 in your browser.

## Features

- Enter any URL and search for text on that page
- Highlights matches found
- Shows context around matches
- Clean, responsive web interface

## API Endpoints

- `GET /` - Main interface
- `POST /api/scrape` - Scrape and search

## Running Tests

```bash
pytest
```
