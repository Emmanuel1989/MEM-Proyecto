import unittest
from datetime import date
import io
import sys
import os

# Adjust path to import league_standings
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import league_standings

class TestLeagueStandings(unittest.TestCase):

    def test_get_field_mappings_standard(self):
        headers = ['home', 'visitor', 'hgoal', 'vgoal', 'Date']
        mappings = league_standings.get_field_mappings(headers)
        self.assertEqual(mappings['home'], 'home')
        self.assertEqual(mappings['visitor'], 'visitor')
        self.assertEqual(mappings['hgoal'], 'hgoal')
        self.assertEqual(mappings['vgoal'], 'vgoal')
        self.assertEqual(mappings['date'], 'Date')

    def test_get_field_mappings_alternative(self):
        headers = ['HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'Date']
        mappings = league_standings.get_field_mappings(headers)
        self.assertEqual(mappings['home'], 'HomeTeam')
        self.assertEqual(mappings['visitor'], 'AwayTeam')
        self.assertEqual(mappings['hgoal'], 'FTHG')
        self.assertEqual(mappings['vgoal'], 'FTAG')
        self.assertEqual(mappings['date'], 'Date')

    def test_get_field_mappings_missing(self):
        headers = ['HomeTeam', 'FTHG', 'FTAG', 'Date'] # Missing visitor
        with self.assertRaises(ValueError):
            league_standings.get_field_mappings(headers)

    def test_calculate_standings_basic(self):
        matches = [
            {'Date': '1974-08-17', 'home': 'Arsenal', 'visitor': 'Chelsea', 'hgoal': '2', 'vgoal': '1'},
            {'Date': '1974-08-17', 'home': 'Liverpool', 'visitor': 'Everton', 'hgoal': '0', 'vgoal': '0'},
            {'Date': '1974-08-24', 'home': 'Chelsea', 'visitor': 'Liverpool', 'hgoal': '1', 'vgoal': '3'},
        ]
        
        table = league_standings.calculate_standings(matches)
        
        # We expect 4 teams: Liverpool, Arsenal, Everton, Chelsea
        self.assertEqual(len(table), 4)
        
        # Liverpool: Played 2, 1 Win, 1 Draw, 0 Losses, GF 3, GA 1, Points 3. Goal Average = 3.000. Position = 1.
        self.assertEqual(table[0]['Club'], 'Liverpool')
        self.assertEqual(table[0]['Played'], 2)
        self.assertEqual(table[0]['Wins'], 1)
        self.assertEqual(table[0]['Draws'], 1)
        self.assertEqual(table[0]['Losses'], 0)
        self.assertEqual(table[0]['Goals_For'], 3)
        self.assertEqual(table[0]['Goals_Against'], 1)
        self.assertEqual(table[0]['Points'], 3)
        self.assertEqual(table[0]['Goal_Average'], 3.0)
        self.assertEqual(table[0]['Position'], 1)

        # Arsenal: Played 1, 1 Win, 0 Draws, 0 Losses, GF 2, GA 1, Points 2. Goal Average = 2.000. Position = 2.
        self.assertEqual(table[1]['Club'], 'Arsenal')
        self.assertEqual(table[1]['Points'], 2)
        self.assertEqual(table[1]['Goal_Average'], 2.0)
        self.assertEqual(table[1]['Position'], 2)

        # Everton: Played 1, 0 Wins, 1 Draw, 0 Losses, GF 0, GA 0, Points 1. Goal Average = 0.0. Position = 3.
        self.assertEqual(table[2]['Club'], 'Everton')
        self.assertEqual(table[2]['Points'], 1)
        self.assertEqual(table[2]['Goal_Average'], 0.0)
        self.assertEqual(table[2]['Position'], 3)

        # Chelsea: Played 2, 0 Wins, 0 Draws, 2 Losses, GF 2, GA 5, Points 0. Goal Average = 0.4. Position = 4.
        self.assertEqual(table[3]['Club'], 'Chelsea')
        self.assertEqual(table[3]['Points'], 0)
        self.assertAlmostEqual(table[3]['Goal_Average'], 0.4)
        self.assertEqual(table[3]['Position'], 4)

    def test_calculate_standings_goal_average_tiebreaker(self):
        # Teams level on points, different Goal Average
        # Team A: GF 10, GA 5 = Goal Average 2.0
        # Team B: GF 12, GA 8 = Goal Average 1.5
        # Both have 2 points (1 win)
        matches = [
            {'Date': '1974-08-17', 'home': 'Team A', 'visitor': 'Opponent X', 'hgoal': '10', 'vgoal': '5'},
            {'Date': '1974-08-17', 'home': 'Team B', 'visitor': 'Opponent Y', 'hgoal': '12', 'vgoal': '8'},
        ]
        table = league_standings.calculate_standings(matches)
        # Note Opponent X and Y also get added, but we focus on Team A and Team B
        # Let's retrieve them
        team_a = next(t for t in table if t['Club'] == 'Team A')
        team_b = next(t for t in table if t['Club'] == 'Team B')
        
        self.assertEqual(team_a['Points'], 2)
        self.assertEqual(team_b['Points'], 2)
        self.assertEqual(team_a['Goal_Average'], 2.0)
        self.assertEqual(team_b['Goal_Average'], 1.5)
        
        # Team A must be ranked higher than Team B
        self.assertTrue(team_a['Position'] < team_b['Position'])

    def test_calculate_standings_alphabetical_tiebreaker(self):
        # Teams level on points and Goal Average, sorted alphabetically
        # Team Z: GF 2, GA 1, Points 2
        # Team A: GF 2, GA 1, Points 2
        matches = [
            {'Date': '1974-08-17', 'home': 'Team Z', 'visitor': 'Opponent X', 'hgoal': '2', 'vgoal': '1'},
            {'Date': '1974-08-17', 'home': 'Team A', 'visitor': 'Opponent Y', 'hgoal': '2', 'vgoal': '1'},
        ]
        table = league_standings.calculate_standings(matches)
        team_a = next(t for t in table if t['Club'] == 'Team A')
        team_z = next(t for t in table if t['Club'] == 'Team Z')
        
        self.assertEqual(team_a['Points'], 2)
        self.assertEqual(team_z['Points'], 2)
        self.assertEqual(team_a['Goal_Average'], 2.0)
        self.assertEqual(team_z['Goal_Average'], 2.0)
        
        # Team A must be ranked higher than Team Z (alphabetical order A-Z)
        self.assertTrue(team_a['Position'] < team_z['Position'])

    def test_calculate_standings_zero_conceded(self):
        # Team A has GF 2, GA 0 -> Goal Average is float('inf')
        # Team B has GF 10, GA 2 -> Goal Average is 5.0
        # Both have 2 points (1 win)
        matches = [
            {'Date': '1974-08-17', 'home': 'Team A', 'visitor': 'Opponent X', 'hgoal': '2', 'vgoal': '0'},
            {'Date': '1974-08-17', 'home': 'Team B', 'visitor': 'Opponent Y', 'hgoal': '10', 'vgoal': '2'},
        ]
        table = league_standings.calculate_standings(matches)
        team_a = next(t for t in table if t['Club'] == 'Team A')
        team_b = next(t for t in table if t['Club'] == 'Team B')
        
        self.assertEqual(team_a['Goal_Average'], float('inf'))
        self.assertEqual(team_b['Goal_Average'], 5.0)
        
        # Team A (inf Goal Average) must be ranked higher than Team B (5.0 Goal Average)
        self.assertTrue(team_a['Position'] < team_b['Position'])

    def test_calculate_standings_date_filter(self):
        matches = [
            {'Date': '1974-08-17', 'home': 'Arsenal', 'visitor': 'Chelsea', 'hgoal': '2', 'vgoal': '1'},
            {'Date': '1974-08-24', 'home': 'Chelsea', 'visitor': 'Liverpool', 'hgoal': '1', 'vgoal': '3'},
        ]
        # Calculate up to 1974-08-17
        table = league_standings.calculate_standings(matches, up_to_date=date(1974, 8, 17))
        clubs = [t['Club'] for t in table]
        self.assertIn('Arsenal', clubs)
        self.assertIn('Chelsea', clubs)
        self.assertNotIn('Liverpool', clubs) # Liverpool only played on Aug 24

    def test_calculate_standings_week_filter(self):
        matches = [
            {'Date': '1974-08-17', 'home': 'Arsenal', 'visitor': 'Chelsea', 'hgoal': '2', 'vgoal': '1'},
            {'Date': '1974-08-24', 'home': 'Chelsea', 'visitor': 'Liverpool', 'hgoal': '1', 'vgoal': '3'},
        ]
        # First match is Aug 17. Week 1 is Aug 17 to Aug 23.
        # Week 1 filter should only include Aug 17 match.
        table = league_standings.calculate_standings(matches, up_to_week=1)
        clubs = [t['Club'] for t in table]
        self.assertIn('Arsenal', clubs)
        self.assertIn('Chelsea', clubs)
        self.assertNotIn('Liverpool', clubs)

if __name__ == '__main__':
    unittest.main()
