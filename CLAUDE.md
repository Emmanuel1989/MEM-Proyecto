# CLAUDE.md - AI Instructions

This file documents the development, build, execution, and testing commands for this project.

## Running the Application
The `league_standings.py` is a standalone, production-ready Python command-line utility. It runs on any platform with Python 3.

```bash
# Calculate standings using defaults (inputs from stdin, output to stdout)
cat matches_1974_1975.csv | ./league_standings.py

# Calculate standings from file to file
./league_standings.py -i matches_1974_1975.csv -o standings.csv

# Calculate standings up to a specific date
./league_standings.py -i matches_1974_1975.csv -d 1974-10-19 -o standings_oct19.csv

# Calculate standings in pretty-print format
./league_standings.py -i matches_1974_1975.csv -d 1974-09-28 -f pretty
```

## Running Tests
The project features a comprehensive unit test suite written using Python's standard `unittest` library.

```bash
# Run all unit tests
python3 -m unittest discover -s tests
```

## Project Structure
```
.
├── README.md                 # Setup and run instructions
├── CLAUDE.md                 # Project instructions for AI
├── AI_REFLECTION.md          # reflection on design and historical accuracy
├── league_standings.py       # Main production-ready command line script
├── matches_1974_1975.csv     # Full list of 1974/75 Division 1 matches
├── standings_week10_sep28.csv# Standings output after 10 games
├── standings_week10_oct19.csv# Standings output after 10 calendar weeks
├── .claude/                  # Claude environment directory (dummy folder)
├── ai/
│   └── transcript.jsonl      # Complete conversation transcript
└── tests/
    └── test_league_standings.py # Test suite
```
