#!/usr/bin/env python3
"""
league_standings.py
Calculate Football League Standings based on historically accurate 1974/1975 English First Division rules.

Rules:
1. 2 points for a win.
2. 1 point for a draw.
3. 0 points for a loss.
4. Tiebreaker is Goal Average (Goals Scored / Goals Conceded).
5. If still level, alphabetical order is used.
"""

import sys
import csv
import argparse
from datetime import datetime, timedelta

def parse_date(date_str):
    """Parse a date string in YYYY-MM-DD format."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date format: '{date_str}'. Must be YYYY-MM-DD.")

def get_field_mappings(headers):
    """
    Detect column headers to handle various CSV schemas (e.g. engsoccerdata, football-data.co.uk).
    Returns a dictionary of normalized keys to actual CSV headers.
    """
    mappings = {}
    header_lower = [h.lower() for h in headers]
    
    # Home Team mappings
    for opt in ['home', 'hometeam', 'home_team', 'home team', 'team1']:
        if opt in header_lower:
            mappings['home'] = headers[header_lower.index(opt)]
            break
            
    # Visitor Team mappings
    for opt in ['visitor', 'awayteam', 'away_team', 'away team', 'team2', 'visitor team', 'visitor_team']:
        if opt in header_lower:
            mappings['visitor'] = headers[header_lower.index(opt)]
            break

    # Home Goals mappings
    for opt in ['hgoal', 'homegoals', 'home_goals', 'home goals', 'fthg', 'score1']:
        if opt in header_lower:
            mappings['hgoal'] = headers[header_lower.index(opt)]
            break

    # Visitor Goals mappings
    for opt in ['vgoal', 'awaygoals', 'away_goals', 'away goals', 'ftag', 'score2']:
        if opt in header_lower:
            mappings['vgoal'] = headers[header_lower.index(opt)]
            break

    # Date mappings
    for opt in ['date', 'match_date', 'matchdate']:
        if opt in header_lower:
            mappings['date'] = headers[header_lower.index(opt)]
            break

    # Required field validation
    required = ['home', 'visitor', 'hgoal', 'vgoal', 'date']
    missing = [req for req in required if req not in mappings]
    if missing:
        raise ValueError(f"Could not map required columns: {', '.join(missing)}. Headers: {', '.join(headers)}")
        
    return mappings

def calculate_standings(matches, up_to_date=None, up_to_week=None):
    """
    Calculate standings from a list of matches.
    - up_to_date: datetime.date (inclusive limit)
    - up_to_week: int (1-based week number, where Week 1 starts on the date of the first match)
    """
    if not matches:
        return []
        
    # Map and clean match data
    cleaned_matches = []
    first_date = None
    
    # Determine the headers
    headers = list(matches[0].keys())
    mappings = get_field_mappings(headers)
    
    for row in matches:
        try:
            home = row[mappings['home']].strip()
            visitor = row[mappings['visitor']].strip()
            hgoal = int(row[mappings['hgoal']])
            vgoal = int(row[mappings['vgoal']])
            m_date = parse_date(row[mappings['date']])
        except (ValueError, KeyError) as e:
            # Skip invalid rows gracefully or print warning to stderr
            print(f"Warning: Skipping invalid row: {row}. Error: {e}", file=sys.stderr)
            continue
            
        if first_date is None or m_date < first_date:
            first_date = m_date
            
        cleaned_matches.append({
            'date': m_date,
            'home': home,
            'visitor': visitor,
            'hgoal': hgoal,
            'vgoal': vgoal
        })

    # Apply date/week filters
    if up_to_week is not None and first_date is not None:
        # Week 1 starts on first_date and ends 6 days later.
        # Week N ends on first_date + 7 * N - 1 days.
        week_end_date = first_date + timedelta(days=(7 * up_to_week - 1))
        cleaned_matches = [m for m in cleaned_matches if m['date'] <= week_end_date]
    elif up_to_date is not None:
        cleaned_matches = [m for m in cleaned_matches if m['date'] <= up_to_date]

    # Initialize stats
    stats = {}
    
    def get_or_init_team(team_name):
        if team_name not in stats:
            stats[team_name] = {
                'Played': 0, 'Wins': 0, 'Draws': 0, 'Losses': 0,
                'Goals_For': 0, 'Goals_Against': 0, 'Points': 0
            }
        return stats[team_name]

    # Process all matches
    for m in cleaned_matches:
        home_stats = get_or_init_team(m['home'])
        visitor_stats = get_or_init_team(m['visitor'])
        
        hg, vg = m['hgoal'], m['vgoal']
        
        home_stats['Played'] += 1
        visitor_stats['Played'] += 1
        home_stats['Goals_For'] += hg
        home_stats['Goals_Against'] += vg
        visitor_stats['Goals_For'] += vg
        visitor_stats['Goals_Against'] += hg
        
        if hg > vg:
            home_stats['Wins'] += 1
            home_stats['Points'] += 2
            visitor_stats['Losses'] += 1
        elif hg < vg:
            visitor_stats['Wins'] += 1
            visitor_stats['Points'] += 2
            home_stats['Losses'] += 1
        else:
            home_stats['Draws'] += 1
            home_stats['Points'] += 1
            visitor_stats['Draws'] += 1
            visitor_stats['Points'] += 1

    # Format table rows and calculate Goal Average
    table = []
    for team, ts in stats.items():
        gf = ts['Goals_For']
        ga = ts['Goals_Against']
        
        # Calculate Goal Average (GF / GA)
        if ga == 0:
            # If a team has conceded 0 goals, their Goal Average is treated as infinity (inf)
            # which puts them above anyone with goals conceded, provided they have scored > 0.
            # If they also scored 0, average is 0.0.
            goal_avg = float('inf') if gf > 0 else 0.0
        else:
            goal_avg = gf / ga
            
        table.append({
            'Club': team,
            'Played': ts['Played'],
            'Wins': ts['Wins'],
            'Draws': ts['Draws'],
            'Losses': ts['Losses'],
            'Goals_For': gf,
            'Goals_Against': ga,
            'Goal_Difference': gf - ga,
            'Goal_Average': goal_avg,
            'Points': ts['Points']
        })

    # Sort the standings:
    # 1. Points (descending)
    # 2. Goal Average (descending)
    # 3. Club name (alphabetical, ascending A-Z)
    # We do a multi-stage stable sort to ensure perfect alphabetical ties.
    table.sort(key=lambda x: x['Club'])
    table.sort(key=lambda x: x['Goal_Average'], reverse=True)
    table.sort(key=lambda x: x['Points'], reverse=True)
    
    # Assign Positions
    for idx, row in enumerate(table, 1):
        row['Position'] = idx
        
    return table

def write_csv(table, outfile):
    """Write table to CSV output."""
    fieldnames = [
        'Position', 'Club', 'Played', 'Wins', 'Draws', 'Losses',
        'Goals_For', 'Goals_Against', 'Goal_Difference', 'Goal_Average', 'Points'
    ]
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()
    for row in table:
        # Format Goal Average for output
        gavg = row['Goal_Average']
        if gavg == float('inf'):
            gavg_str = 'inf'
        else:
            gavg_str = f"{gavg:.3f}"
        row_copy = row.copy()
        row_copy['Goal_Average'] = gavg_str
        writer.writerow(row_copy)

def write_pretty(table, outfile):
    """Write table in human-readable formatted text."""
    header = f"{'Pos':<4}{'Club':<25}{'Pld':<5}{'W':<4}{'D':<4}{'L':<4}{'GF':<5}{'GA':<5}{'GD':<5}{'GAvg':<8}{'Pts':<5}\n"
    outfile.write(header)
    outfile.write("-" * 74 + "\n")
    for row in table:
        gavg = row['Goal_Average']
        gavg_str = 'inf' if gavg == float('inf') else f"{gavg:.3f}"
        line = (
            f"{row['Position']:<4}"
            f"{row['Club']:<25}"
            f"{row['Played']:<5}"
            f"{row['Wins']:<4}"
            f"{row['Draws']:<4}"
            f"{row['Losses']:<4}"
            f"{row['Goals_For']:<5}"
            f"{row['Goals_Against']:<5}"
            f"{row['Goal_Difference']:<5}"
            f"{gavg_str:<8}"
            f"{row['Points']:<5}\n"
        )
        outfile.write(line)

def main():
    parser = argparse.ArgumentParser(
        description="Calculate football league standings using historically accurate 1974/75 rules."
    )
    parser.add_argument(
        '-i', '--input',
        default='-',
        help="Input CSV file path of match results (default: stdin). Use '-' for stdin."
    )
    parser.add_argument(
        '-o', '--output',
        default='-',
        help="Output file path for standings (default: stdout). Use '-' for stdout."
    )
    parser.add_argument(
        '-d', '--date',
        type=parse_date,
        help="Calculate standings up to this date (inclusive, YYYY-MM-DD)."
    )
    parser.add_argument(
        '-w', '--week',
        type=int,
        help="Calculate standings up to this 1-based week of the season."
    )
    parser.add_argument(
        '-f', '--format',
        choices=['csv', 'pretty'],
        default='csv',
        help="Output format: 'csv' or human-readable 'pretty' (default: csv)."
    )

    args = parser.parse_args()

    # Read matches from input file/stdin
    try:
        if args.input == '-':
            infile = sys.stdin
            matches = list(csv.DictReader(infile))
        else:
            with open(args.input, 'r', encoding='utf-8') as f:
                matches = list(csv.DictReader(f))
    except FileNotFoundError:
        print(f"Error: Input file '{args.input}' not found.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading input: {e}", file=sys.stderr)
        sys.exit(1)

    if not matches:
        print("Error: No match data found in input.", file=sys.stderr)
        sys.exit(1)

    # Calculate standings
    try:
        table = calculate_standings(matches, up_to_date=args.date, up_to_week=args.week)
    except Exception as e:
        print(f"Error calculating standings: {e}", file=sys.stderr)
        sys.exit(1)

    # Write output to file/stdout
    try:
        if args.output == '-':
            outfile = sys.stdout
            if args.format == 'csv':
                write_csv(table, outfile)
            else:
                write_pretty(table, outfile)
        else:
            with open(args.output, 'w', encoding='utf-8') as f:
                if args.format == 'csv':
                    write_csv(table, f)
                else:
                    write_pretty(table, f)
    except Exception as e:
        print(f"Error writing output: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
