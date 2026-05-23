# 1974/75 English First Division Standing Calculator

A production-ready, command-line application that calculates the standings table for a football league, specifically tailored to the historically accurate rules of the **1974/75 English Football League First Division**.

## Table of Contents
1. [Rules of the 1974/75 Season](#rules-of-the-197475-season)
2. [Dual Interpretations of "10th Week"](#dual-interpretations-of-10th-week)
3. [Setup & Installation](#setup--installation)
4. [Running the Application](#running-the-application)
5. [Running the Automated Tests](#running-the-automated-tests)
6. [File Structure](#file-structure)

---

## Rules of the 1974/75 Season
As outlined in `Core Rules.docx`, English top-flight football in the mid-1970s operated under distinct competitive rules that differ from the modern system:
- **Win:** 2 points
- **Draw:** 1 point
- **Loss:** 0 points
- **Tie-Breaker:** **Goal Average**, calculated as:
  $$\text{Goal Average} = \frac{\text{Goals Scored}}{\text{Goals Conceded}}$$
  This system favored teams that conceded fewer goals. Goal Difference was only used as informational data and did not resolve standing order.

## Dual Interpretations of "10th Week"
Because football schedules involve midweek games, "the 10th week of the season" can refer to:
1. **Matchday 10 / After 10 Matches Played:** By September 28, 1974, the majority of teams had played exactly 10 games. Ipswich Town led the division with 8 wins and 16 points (2 points ahead of Manchester City).
2. **Calendar Week 10:** October 19, 1974, marks the 10th Saturday since the season kicked off. On this day, teams had played 12–14 matches. Liverpool led the table with 19 points, ahead of Manchester City on Goal Average.

We have generated historically accurate standing CSV files for **both** interpretations:
- `standings_week10_sep28.csv` (Matchday 10 / 10 Games)
- `standings_week10_oct19.csv` (Calendar Week 10)

---

## Setup & Installation
This application is written in standard Python 3 and requires no third-party package installations.

### Prerequisites
- Python 3.6 or higher.

---

## Running the Application
The script `league_standings.py` is executable and accepts input either from files or standard input (`stdin`).

### Command Line Options
- `-i`, `--input`: Path to input CSV of match results (default: `stdin`). Use `-` for stdin.
- `-o`, `--output`: Path to output CSV/pretty standings file (default: `stdout`). Use `-` for stdout.
- `-d`, `--date`: Filter matches played up to and including this date (inclusive, `YYYY-MM-DD`).
- `-w`, `--week`: Filter matches played up to this 1-based week of the season (starts on date of first match).
- `-f`, `--format`: Output format: `csv` (default) or `pretty` (human-readable table).

### Examples:
```bash
# Make the script executable (Unix/macOS)
chmod +x league_standings.py

# 1. Calculate and output standard CSV to stdout (default behaviour)
./league_standings.py -i matches_1974_1975.csv

# 2. Output the standings at Matchday 10 (September 28, 1974) to a file
./league_standings.py -i matches_1974_1975.csv -d 1974-09-28 -o standings_week10_sep28.csv

# 3. Output the standings at Calendar Week 10 (October 19, 1974) to a file
./league_standings.py -i matches_1974_1975.csv -d 1974-10-19 -o standings_week10_oct19.csv

# 4. Read from stdin and display a pretty human-readable table
cat matches_1974_1975.csv | ./league_standings.py -f pretty
```

---

## Running the Automated Tests
The application is backed by a comprehensive unit test suite covering header auto-detection, calculation accuracy, 1974/75 tie-breaker rules (Goal Average and alphabetical), zero-conceded cases, date filters, and week filters.

To run the unit tests, execute:
```bash
python3 -m unittest discover -s tests
```

---

## File Structure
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
