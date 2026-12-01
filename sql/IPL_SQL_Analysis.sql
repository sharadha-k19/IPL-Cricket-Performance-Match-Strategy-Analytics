USE ipl_analytics;

SELECT COUNT(*) AS total_rows
FROM deliveries;

SELECT COUNT(DISTINCT match_id) AS unique_matches
FROM deliveries;
-- Check missing values in important columns
SELECT 
SUM(match_id IS NULL) AS missing_match_id,
SUM(season IS NULL) AS missing_season,
SUM(batting_team_clean IS NULL) AS missing_batting_team,
SUM(bowling_team_clean IS NULL) AS missing_bowling_team,
SUM(striker IS NULL) AS missing_striker,
SUM(bowler IS NULL) AS missing_bowler
FROM deliveries;

-- Check season coverage
SELECT season,COUNT(DISTINCT match_id) AS matches,COUNT(*) AS delivery_records
FROM deliveries
GROUP BY season 
ORDER BY season;


-- create matches TABLE
USE ipl_analytics;

CREATE TABLE matches(
    match_id BIGINT PRIMARY KEY,
    season VARCHAR(10),
    start_Date DATE,
    venue VARCHAR(255),
    innings_count INT,
    winner_clean VARCHAR(100),
    match_status VARCHAR(50)
);

SELECT COUNT(*) AS total_matches
FROM matches;

SELECT match_status,COUNT(*) AS match_count
FROM matches
GROUP BY match_status;
-- claculate team performance
WITH team_matches AS(SELECT match_id,batting_team_clean AS team
FROM deliveries
UNION 
SELECT match_id,bowling_team_clean AS team
FROM deliveries
),
team_results AS(
    SELECT tm.team,m.match_id,m.match_status,m.winner_clean
    FROM team_matches tm
    JOIN matches m 
    ON tm.match_id=m.match_id
)
SELECT team,COUNT(*) AS total_matches,
SUM(winner_clean=team) AS wins,
SUM(match_status='No Result') AS no_result,
SUM(match_status='Tie') AS unresolved_ties,
SUM(
        match_status IN ('Completed', 'Super Over Decided')
        AND winner_clean <> team
    ) AS losses,
    ROUND(
        100.0 * SUM(winner_clean = team) /
        NULLIF(
            SUM(match_status IN ('Completed', 'Super Over Decided')),
            0
        ),
        2
    ) AS win_percentage

FROM team_results
GROUP BY team
ORDER BY win_percentage DESC;
-- Batting VS Chasing
SELECT match_id,season,batting_team_clean AS first_innings_team
FROM deliveries
WHERE innings=1
GROUP BY match_id,season,batting_team_clean
ORDER BY match_id
LIMIT 10;
-- Batting-first VS chasing Analysis
WITH first_innings AS(
    SELECT match_id,batting_team_clean AS first_innings_team
    FROM deliveries
    WHERE innings=1
    GROUP BY match_id,batting_team_clean
),
match_outcomes AS(
    SELECT 
    m.match_id,
    m.match_status,
    m.winner_clean,
    fi.first_innings_team,
    CASE 
        WHEN m.winner_clean=fi.first_innings_team THEN 'Bating First'
        ELSE  'chasing' END AS winning_strategy
    FROM matches m 
    JOIN first_innings fi
    ON m.match_id=fi.match_id
    WHERE m.match_status IN('Completed','Super Over Decided')
) 
SELECT winning_strategy,COUNT(*) AS matches_won,ROUND(100.0 * COUNT(*) /(SELECT COUNT(*) FROM match_outcomes),2) AS win_percentage
FROM match_outcomes
GROUP BY winning_strategy
ORDER BY matches_won DESC;
-- player batting performance
-- top run scorer
SELECT striker AS player,
SUM(runs_off_bat) AS total_runs,
COUNT(DISTINCT CONCAT(match_id,'-',innings)) AS batting_innings,
SUM(runs_off_bat=4) AS boundary_4s,
SUM(runs_off_bat=6) AS boundary_6s
FROM deliveries
GROUP BY striker
ORDER BY total_runs DESC
LIMIT 10;
-- Investigate the run total discrepancy
SELECT striker AS player,SUM(runs_off_bat) AS total_runs
FROM deliveries
WHERE innings IN (1,2)
GROUP BY striker
ORDER BY total_runs DESC
LIMIT 10;
-- Batting strike Rate 
-- calculate strike Rate 
SELECT striker AS player,
SUM(runs_off_bat) AS total_runs,
SUM(wides=0) AS balls_faced,
ROUND(100.0* SUM(runs_off_bat)/NULLIF(Sum(wides=0),0),2) AS strike_rate
FROM deliveries
WHERE innings IN (1,2)
GROUP BY striker
HAVING SUM(wides = 0) >= 500
ORDER BY strike_rate DESC
LIMIT 10;
-- Batting Average
SELECT striker AS player,
SUM(runs_off_bat) AS total_runs,
COUNT(DISTINCT CONCAT(match_id,'-',innings)) AS batting_innings,
SUM(player_dismissed = striker) AS dismissals,
ROUND(SUM(runs_off_bat)/NULLIF(SUM(player_dismissed=striker),0),2) AS batting_average
FROM deliveries
WHERE innings IN (1,2)
GROUP BY striker
HAVING COUNT(DISTINCT CONCAT(match_id,'-',innings))>=50
ORDER BY batting_average
LIMIT 10;
-- validate dismissals  types 
SELECT wicket_type,COUNT(*) AS dismissal_count
FROM deliveries
WHERE innings IN(1,2) AND player_dismissed IS NOT NULL
GROUP BY wicket_type 
ORDER BY dismissal_count DESC;

-- BATTING AVERAGE ANALYSIS
SELECT
    striker AS player,
    SUM(runs_off_bat) AS total_runs,
    COUNT(DISTINCT CONCAT(match_id, '-', innings)) AS batting_innings,
    SUM(
        CASE
            WHEN player_dismissed = striker
             AND wicket_type <> 'retired hurt'
            THEN 1
            ELSE 0
        END
    ) AS dismissals,
    ROUND(
        SUM(runs_off_bat) /
        NULLIF(
            SUM(
                CASE
                    WHEN player_dismissed = striker
                     AND wicket_type <> 'retired hurt'
                    THEN 1
                    ELSE 0
                END
            ), 0
        ),
        2
    ) AS batting_average
FROM deliveries
WHERE innings IN (1, 2)
GROUP BY striker
HAVING COUNT(DISTINCT CONCAT(match_id, '-', innings)) >= 50
ORDER BY batting_average DESC
LIMIT 10;
-- Bowling performance analysis
-- Top wicket taking bowlers
SELECT bowler AS player,SUM( CASE WHEN wicket_type IN('caught','bowled','lbw','caught and bowled','stumped','hit wicket') THEN 1 ELSE 0 END
) AS wickets
FROM deliveries
WHERE innings IN(1,2)
GROUP BY bowler
ORDER BY wickets DESC
LIMIT 10;
-- bowling economic rate 
SELECT
    bowler AS player,

    SUM(
        total_delivery_runs
        - byes
        - legbyes
        - penalty
    ) AS runs_conceded,

    SUM(wides = 0 AND noballs = 0) AS legal_balls,

    ROUND(
        6.0 * SUM(
            total_delivery_runs
            - byes
            - legbyes
            - penalty
        ) /
        NULLIF(SUM(wides = 0 AND noballs = 0), 0),
        2
    ) AS economy_rate

FROM deliveries
WHERE innings IN (1, 2)
GROUP BY bowler
HAVING SUM(wides = 0 AND noballs = 0) >= 300
ORDER BY economy_rate ASC
LIMIT 10;
-- BOWLING AVERAGE ANALYSIS
SELECT
    bowler AS player,

    SUM(
        total_delivery_runs
        - byes
        - legbyes
        - penalty
    ) AS runs_conceded,

    SUM(
        CASE
            WHEN wicket_type IN (
                'caught',
                'bowled',
                'lbw',
                'caught and bowled',
                'stumped',
                'hit wicket'
            )
            THEN 1
            ELSE 0
        END
    ) AS wickets,

    ROUND(
        SUM(
            total_delivery_runs
            - byes
            - legbyes
            - penalty
        ) /
        NULLIF(
            SUM(
                CASE
                    WHEN wicket_type IN (
                        'caught',
                        'bowled',
                        'lbw',
                        'caught and bowled',
                        'stumped',
                        'hit wicket'
                    )
                    THEN 1
                    ELSE 0
                END
            ), 0
        ),
        2
    ) AS bowling_average

FROM deliveries
WHERE innings IN (1, 2)
GROUP BY bowler

HAVING SUM(
    CASE
        WHEN wicket_type IN (
            'caught',
            'bowled',
            'lbw',
            'caught and bowled',
            'stumped',
            'hit wicket'
        )
        THEN 1
        ELSE 0
    END
) >= 50

ORDER BY bowling_average ASC
LIMIT 10;
-- BOWLING STRIKE RATE
SELECT
    bowler AS player,

    SUM(wides = 0 AND noballs = 0) AS legal_balls,

    SUM(
        CASE
            WHEN wicket_type IN (
                'caught',
                'bowled',
                'lbw',
                'caught and bowled',
                'stumped',
                'hit wicket'
            )
            THEN 1
            ELSE 0
        END
    ) AS wickets,

    ROUND(
        SUM(wides = 0 AND noballs = 0) /
        NULLIF(
            SUM(
                CASE
                    WHEN wicket_type IN (
                        'caught',
                        'bowled',
                        'lbw',
                        'caught and bowled',
                        'stumped',
                        'hit wicket'
                    )
                    THEN 1
                    ELSE 0
                END
            ),
            0
        ),
        2
    ) AS bowling_strike_rate

FROM deliveries
WHERE innings IN (1, 2)
GROUP BY bowler

HAVING SUM(
    CASE
        WHEN wicket_type IN (
            'caught',
            'bowled',
            'lbw',
            'caught and bowled',
            'stumped',
            'hit wicket'
        )
        THEN 1
        ELSE 0
    END
) >= 50

ORDER BY bowling_strike_rate ASC
LIMIT 10;
-- Match & venue Analysis
-- Most frequently used ipl venues
SELECT venue,COUNT(*) total_matches
FROM matches
GROUP BY venue
ORDER BY total_matches DESC
LIMIT 10;
-- venue name validation
SELECT venue,COUNT(*) AS total_matches
FROM matches
GROUP BY venue
ORDER BY venue;
-- STANDARDIZE VENUE NAMES
WITH venue_cleaning AS (
    SELECT
        match_id,
        CASE
            WHEN venue IN (
                'Arun Jaitley Stadium',
                'Arun Jaitley Stadium, Delhi',
                'Feroz Shah Kotla'
            )
            THEN 'Arun Jaitley Stadium'
            WHEN venue IN (
                'Wankhede Stadium',
                'Wankhede Stadium, Mumbai'
            )
            THEN 'Wankhede Stadium'
            WHEN venue IN (
                'M Chinnaswamy Stadium',
                'M Chinnaswamy Stadium, Bengaluru',
                'M.Chinnaswamy Stadium'
            )
            THEN 'M Chinnaswamy Stadium'
            WHEN venue IN (
                'MA Chidambaram Stadium',
                'MA Chidambaram Stadium, Chepauk',
                'MA Chidambaram Stadium, Chepauk, Chennai'
            )
            THEN 'MA Chidambaram Stadium'
            WHEN venue IN (
                'Eden Gardens',
                'Eden Gardens, Kolkata'
            )
            THEN 'Eden Gardens'
            WHEN venue IN (
                'Brabourne Stadium',
                'Brabourne Stadium, Mumbai'
            )
            THEN 'Brabourne Stadium'
            WHEN venue IN (
                'Dr DY Patil Sports Academy',
                'Dr DY Patil Sports Academy, Mumbai'
            )
            THEN 'Dr DY Patil Stadium'
            WHEN venue IN (
                'Rajiv Gandhi International Stadium',
                'Rajiv Gandhi International Stadium, Uppal',
                'Rajiv Gandhi International Stadium, Uppal, Hyderabad'
            )
            THEN 'Rajiv Gandhi International Stadium'
            WHEN venue IN (
                'Sawai Mansingh Stadium',
                'Sawai Mansingh Stadium, Jaipur'
            )
            THEN 'Sawai Mansingh Stadium'
            WHEN venue IN (
                'Punjab Cricket Association IS Bindra Stadium',
                'Punjab Cricket Association IS Bindra Stadium, Mohali',
                'Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh',
                'Punjab Cricket Association Stadium, Mohali'
            )
            THEN 'PCA Stadium, Mohali'
            WHEN venue IN (
                'Himachal Pradesh Cricket Association Stadium',
                'Himachal Pradesh Cricket Association Stadium, Dharamsala'
            )
            THEN 'HPCA Stadium, Dharamsala'
            WHEN venue IN (
                'Maharashtra Cricket Association Stadium',
                'Maharashtra Cricket Association Stadium, Pune',
                'Subrata Roy Sahara Stadium'
            )
            THEN 'MCA Stadium, Pune'

            WHEN venue IN (
                'Sheikh Zayed Stadium',
                'Zayed Cricket Stadium, Abu Dhabi'
            )
            THEN 'Sheikh Zayed Stadium, Abu Dhabi'
            WHEN venue IN (
                'Narendra Modi Stadium, Ahmedabad',
                'Sardar Patel Stadium, Motera'
            )
            THEN 'Narendra Modi Stadium, Ahmedabad'
            WHEN venue IN (
                'Shaheed Veer Narayan Singh International Stadium',
                'Shaheed Veer Narayan Singh International Stadium, Raipur'
            )
            THEN 'Shaheed Veer Narayan Singh Stadium, Raipur'
            WHEN venue IN (
                'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium',
                'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam'
            )
            THEN 'ACA-VDCA Stadium, Visakhapatnam'
            WHEN venue IN (
                'Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur',
                'Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh'
            )
            THEN 'Maharaja Yadavindra Singh Stadium, Mullanpur'
            ELSE venue
        END AS venue_clean
    FROM matches
)

SELECT
    venue_clean,
    COUNT(*) AS total_matches
FROM venue_cleaning
GROUP BY venue_clean
ORDER BY total_matches DESC;
-- venue match outcome analysis
SELECT m.match_id,m.venue,m.winner_clean,m.match_status,d.batting_team_clean AS first_innings_team
FROM matches m 
JOIN deliveries d 
ON m.match_id=d.match_id
WHERE innings=1
AND m.match_status IN('Complited',"Super over Decided")
GROUP BY m.match_id,m.venue,m.winner_clean,m.match_status,d.batting_team_clean
ORDER BY m.match_id;
-- validate match statuses
SELECT match_status,COUNT(*) AS total_matches
FROM matches
GROUP BY match_status;

SELECT COUNT(*) AS total_decided_matches
FROM matches
WHERE match_status IN('Completed',"Super Over Decided");
-- check first innings records
SELECT m.match_status,COUNT(DISTINCT m.match_id) AS matches_found
FROM matches m
JOIN deliveries d
ON m.match_id=d.match_id
WHERE d.innings=1
AND m.match_status IN('Compelted',"Super over decided")
GROUP BY m.match_status;
-- Inspect innings VALUES
SELECT innings,COUNT(*) AS delivery_records
FROM deliveries
GROUP BY innings
ORDER BY innings;
-- Check the match-to-delivery join
SELECT
    m.match_status,
    COUNT(DISTINCT m.match_id) AS matched_matches
FROM matches m
JOIN deliveries d
    ON m.match_id = d.match_id
GROUP BY m.match_status
ORDER BY m.match_status;
-- isolate the exact filter
SELECT
    m.match_status,
    COUNT(DISTINCT m.match_id) AS matches
FROM matches m
JOIN deliveries d
    ON m.match_id = d.match_id
WHERE d.innings = 1
  AND m.match_status IN ('Completed', 'Super Over Decided')
GROUP BY m.match_status;
-- Check how many matches have a regular first innings
SELECT
    m.match_status,
    COUNT(DISTINCT m.match_id) AS first_innings_matches
FROM matches m
JOIN deliveries d
    ON m.match_id = d.match_id
WHERE d.innings = 1
GROUP BY m.match_status
ORDER BY m.match_status;
-- Build the venue match-outcome dataset
SELECT
    m.match_id,
    m.venue,
    m.season,
    m.winner_clean,
    m.match_status,
    f.first_innings_team,
    CASE
        WHEN m.winner_clean = f.first_innings_team
            THEN 'Batting First'
        ELSE 'Chasing'
    END AS win_strategy
FROM matches m
JOIN (
    SELECT
        match_id,
        batting_team_clean AS first_innings_team
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id, batting_team_clean
) f
    ON m.match_id = f.match_id
WHERE m.match_status IN ('Completed', 'Super Over Decided')
ORDER BY m.match_id;
-- Venue-wise win strategy analysis
-- venue wise batting-first vs chasing wins
WITH first_innings AS (
    SELECT
        match_id,
        batting_team_clean AS first_innings_team
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id, batting_team_clean
),

venue_results AS (
    SELECT
        m.match_id,
        m.winner_clean,
        m.match_status,
        f.first_innings_team,

        CASE
            WHEN m.venue IN ('Arun Jaitley Stadium',
                             'Arun Jaitley Stadium, Delhi',
                             'Feroz Shah Kotla')
                THEN 'Arun Jaitley Stadium'

            WHEN m.venue IN ('Wankhede Stadium',
                             'Wankhede Stadium, Mumbai')
                THEN 'Wankhede Stadium'

            WHEN m.venue IN ('M Chinnaswamy Stadium',
                             'M Chinnaswamy Stadium, Bengaluru',
                             'M.Chinnaswamy Stadium')
                THEN 'M Chinnaswamy Stadium'

            WHEN m.venue IN ('MA Chidambaram Stadium',
                             'MA Chidambaram Stadium, Chepauk',
                             'MA Chidambaram Stadium, Chepauk, Chennai')
                THEN 'MA Chidambaram Stadium'

            WHEN m.venue IN ('Eden Gardens',
                             'Eden Gardens, Kolkata')
                THEN 'Eden Gardens'

            WHEN m.venue IN ('Brabourne Stadium',
                             'Brabourne Stadium, Mumbai')
                THEN 'Brabourne Stadium'

            WHEN m.venue IN ('Dr DY Patil Sports Academy',
                             'Dr DY Patil Sports Academy, Mumbai')
                THEN 'Dr DY Patil Stadium'

            WHEN m.venue IN ('Rajiv Gandhi International Stadium',
                             'Rajiv Gandhi International Stadium, Uppal',
                             'Rajiv Gandhi International Stadium, Uppal, Hyderabad')
                THEN 'Rajiv Gandhi International Stadium'

            WHEN m.venue IN ('Sawai Mansingh Stadium',
                             'Sawai Mansingh Stadium, Jaipur')
                THEN 'Sawai Mansingh Stadium'

            WHEN m.venue IN ('Punjab Cricket Association IS Bindra Stadium',
                             'Punjab Cricket Association IS Bindra Stadium, Mohali',
                             'Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh',
                             'Punjab Cricket Association Stadium, Mohali')
                THEN 'PCA Stadium, Mohali'

            WHEN m.venue IN ('Himachal Pradesh Cricket Association Stadium',
                             'Himachal Pradesh Cricket Association Stadium, Dharamsala')
                THEN 'HPCA Stadium, Dharamsala'

            WHEN m.venue IN ('Maharashtra Cricket Association Stadium',
                             'Maharashtra Cricket Association Stadium, Pune',
                             'Subrata Roy Sahara Stadium')
                THEN 'MCA Stadium, Pune'

            WHEN m.venue IN ('Narendra Modi Stadium, Ahmedabad',
                             'Sardar Patel Stadium, Motera')
                THEN 'Narendra Modi Stadium, Ahmedabad'

            WHEN m.venue IN ('Shaheed Veer Narayan Singh International Stadium',
                             'Shaheed Veer Narayan Singh International Stadium, Raipur')
                THEN 'Shaheed Veer Narayan Singh Stadium, Raipur'

            WHEN m.venue IN ('Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium',
                             'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam')
                THEN 'ACA-VDCA Stadium, Visakhapatnam'

            WHEN m.venue IN ('Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur',
                             'Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh')
                THEN 'Maharaja Yadavindra Singh Stadium, Mullanpur'

            WHEN m.venue IN ('Sheikh Zayed Stadium',
                             'Zayed Cricket Stadium, Abu Dhabi')
                THEN 'Sheikh Zayed Stadium, Abu Dhabi'

            ELSE m.venue
        END AS standardized_venue

    FROM matches m
    JOIN first_innings f
        ON m.match_id = f.match_id

    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    standardized_venue AS venue,

    COUNT(*) AS decided_matches,

    SUM(winner_clean = first_innings_team)
        AS batting_first_wins,

    SUM(winner_clean <> first_innings_team)
        AS chasing_wins,

    ROUND(
        100.0 * SUM(winner_clean = first_innings_team)
        / COUNT(*),
        2
    ) AS batting_first_win_percentage,

    ROUND(
        100.0 * SUM(winner_clean <> first_innings_team)
        / COUNT(*),
        2
    ) AS chasing_win_percentage

FROM venue_results

GROUP BY standardized_venue

HAVING COUNT(*) >= 10

ORDER BY chasing_win_percentage DESC;
-- toss decision analysis
DESCRIBE matches;

-- Import toss data
USE ipl_analytics;
CREATE TABLE toss_data (
    match_id BIGINT PRIMARY KEY,
    toss_winner VARCHAR(100),
    toss_decision VARCHAR(20),
    winner VARCHAR(100)
);
LOAD DATA LOCAL INFILE '/Users/sharadhakattalingannagari/Desktop/IPL-Cricket-Analytics/dataset/processed/toss_data.csv'
INTO TABLE toss_data
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(match_id, toss_winner, toss_decision, winner);
SELECT COUNT(*) FROM toss_data;

SET GLOBAL local_infile = 1;
SELECT COUNT(*) FROM toss_data;
-- toss analysis
SELECT
    COUNT(*) AS joined_matches,
    SUM(t.winner IS NULL OR t.winner = '') AS missing_winners,
    SUM(m.match_status = 'No Result') AS no_result_matches,
    SUM(m.match_status = 'Tie') AS tied_matches
FROM matches m
JOIN toss_data t
    ON m.match_id = t.match_id;
-- Investigate the missing winner records
SELECT
    match_id,
    toss_winner,
    toss_decision,
    winner
FROM toss_data
WHERE winner IS NULL
   OR winner = ''
   OR winner = 'NA'
LIMIT 30;

SELECT
    winner,
    COUNT(*) AS records
FROM toss_data
GROUP BY winner
ORDER BY records DESC;
-- check correct missing-winner check
SELECT
    COUNT(*) AS total_matches,
    SUM(TRIM(winner) = '') AS missing_winners,
    SUM(TRIM(winner) <> '') AS recorded_winners
FROM toss_data;
SELECT
    COUNT(*) AS total_matches,
    SUM(REGEXP_REPLACE(winner, '[[:space:]]', '') = '') AS missing_winners, -- REGEXP_REPLACE() removes all whitespace characters, including newlines, tabs, and spaces.
    SUM(REGEXP_REPLACE(winner, '[[:space:]]', '') <> '') AS recorded_winners
FROM toss_data;
-- Does winning the toss correlate with winning the match?
SELECT DISTINCT toss_winner
FROM toss_data
ORDER BY toss_winner;
SELECT
    match_id,
    CONCAT('[', toss_winner, ']') AS toss_winner,
    CONCAT('[', winner, ']') AS winner,
    HEX(toss_winner) AS toss_winner_hex,
    HEX(winner) AS winner_hex
FROM toss_data
WHERE REGEXP_REPLACE(winner, '[[:space:]]', '') <> ''
LIMIT 10;

 WITH cleaned AS (
    SELECT
        CASE
            WHEN t.toss_winner = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN t.toss_winner = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN t.toss_winner = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN t.toss_winner = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE t.toss_winner
        END AS toss_winner_clean,

        CASE
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = '' THEN NULL
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '')
        END AS match_winner_clean,

        m.match_status
    FROM matches m
    JOIN toss_data t
        ON m.match_id = t.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    COUNT(*) AS decided_matches,
    SUM(toss_winner_clean = match_winner_clean) AS toss_and_match_wins,
    SUM(toss_winner_clean <> match_winner_clean) AS toss_winner_losses,
    ROUND(
        100.0 * SUM(toss_winner_clean = match_winner_clean) / COUNT(*),
        2
    ) AS toss_win_match_win_percentage
FROM cleaned
WHERE match_winner_clean IS NOT NULL;
-- Does choosing bat or field matter?
WITH cleaned AS (
    SELECT
        t.toss_decision,

        CASE
            WHEN t.toss_winner = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN t.toss_winner = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN t.toss_winner = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN t.toss_winner = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE t.toss_winner
        END AS toss_winner_clean,

        CASE
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = '' THEN NULL
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '')
        END AS match_winner_clean

    FROM matches m
    JOIN toss_data t
        ON m.match_id = t.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    toss_decision,
    COUNT(*) AS matches,
    SUM(toss_winner_clean = match_winner_clean) AS toss_winner_match_wins,
    SUM(toss_winner_clean <> match_winner_clean) AS toss_winner_losses,
    ROUND(
        100.0 * SUM(toss_winner_clean = match_winner_clean) / COUNT(*),
        2
    ) AS match_win_percentage
FROM cleaned
WHERE match_winner_clean IS NOT NULL
GROUP BY toss_decision
ORDER BY match_win_percentage DESC;
-- Has the fielding-first advantage changed over IPL seasons?
WITH cleaned AS (
    SELECT
        m.season,
        t.toss_decision,

        CASE
            WHEN t.toss_winner = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN t.toss_winner = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN t.toss_winner = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN t.toss_winner = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE t.toss_winner
        END AS toss_winner_clean,

        CASE
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = '' THEN NULL
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Delhi Daredevils' THEN 'Delhi Capitals'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Kings XI Punjab' THEN 'Punjab Kings'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Royal Challengers Bangalore' THEN 'Royal Challengers Bengaluru'
            WHEN REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '') = 'Rising Pune Supergiant' THEN 'Rising Pune Supergiants'
            ELSE REPLACE(REPLACE(t.winner, CHAR(13), ''), CHAR(10), '')
        END AS match_winner_clean

    FROM matches m
    JOIN toss_data t
        ON m.match_id = t.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    season,
    toss_decision,
    COUNT(*) AS matches,
    SUM(toss_winner_clean = match_winner_clean) AS wins,
    ROUND(
        100.0 * SUM(toss_winner_clean = match_winner_clean) / COUNT(*),
        2
    ) AS win_percentage
FROM cleaned
WHERE match_winner_clean IS NOT NULL
GROUP BY season, toss_decision
ORDER BY season, toss_decision;
-- First innings scoring analysis
-- calculate first innings total
SELECT match_id,season,batting_team_clean AS first_innings_team,
SUM(total_delivery_runs) AS first_innings_score
FROM deliveries
WHERE innings=1
group by match_id,season,batting_team_clean
ORDER BY first_innings_score DESC;
-- Calculate scoring statistics
SELECT
    ROUND(AVG(first_innings_score), 2) AS average_score,
    MIN(first_innings_score) AS lowest_score,
    MAX(first_innings_score) AS highest_score,
    ROUND(AVG(first_innings_score) / 20, 2) AS average_score_per_over
FROM (
    SELECT
        match_id,
        SUM(total_delivery_runs) AS first_innings_score
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id
) AS first_innings;
-- Does a higher first-innings score lead to more wins?
WITH first_innings AS (
    SELECT
        match_id,
        batting_team_clean AS first_innings_team,
        SUM(total_delivery_runs) AS first_innings_score
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id, batting_team_clean
),

match_results AS (
    SELECT
        f.match_id,
        f.first_innings_team,
        f.first_innings_score,
        m.winner_clean,
        CASE
            WHEN f.first_innings_score < 150 THEN 'Below 150'
            WHEN f.first_innings_score < 180 THEN '150-179'
            WHEN f.first_innings_score < 200 THEN '180-199'
            ELSE '200+'
        END AS score_range
    FROM first_innings f
    JOIN matches m
        ON f.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    score_range,
    COUNT(*) AS matches,
    SUM(first_innings_team = winner_clean) AS wins,
    ROUND(
        100.0 * SUM(first_innings_team = winner_clean) / COUNT(*),
        2
    ) AS win_percentage
FROM match_results
GROUP BY score_range
ORDER BY
    CASE score_range
        WHEN 'Below 150' THEN 1
        WHEN '150-179' THEN 2
        WHEN '180-199' THEN 3
        WHEN '200+' THEN 4
    END;
-- first innings score distribution
WITH first_innings AS (
    SELECT
        match_id,
        SUM(total_delivery_runs) AS first_innings_score
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id
),

score_distribution AS (
    SELECT
        f.match_id,
        f.first_innings_score,
        CASE
            WHEN f.first_innings_score < 120 THEN 'Below 120'
            WHEN f.first_innings_score < 150 THEN '120-149'
            WHEN f.first_innings_score < 170 THEN '150-169'
            WHEN f.first_innings_score < 190 THEN '170-189'
            WHEN f.first_innings_score < 200 THEN '190-199'
            ELSE '200+'
        END AS score_range
    FROM first_innings f
    JOIN matches m
        ON f.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    score_range,
    COUNT(*) AS matches,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM score_distribution
GROUP BY score_range
ORDER BY
    CASE score_range
        WHEN 'Below 120' THEN 1
        WHEN '120-149' THEN 2
        WHEN '150-169' THEN 3
        WHEN '170-189' THEN 4
        WHEN '190-199' THEN 5
        WHEN '200+' THEN 6
    END;
-- first innings score vs chasing performance
WITH first_innings AS (
    SELECT
        match_id,
        batting_team_clean AS first_innings_team,
        SUM(total_delivery_runs) AS first_innings_score
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id, batting_team_clean
),

match_results AS (
    SELECT
        f.match_id,
        f.first_innings_team,
        f.first_innings_score,
        m.winner_clean,
        CASE
            WHEN f.first_innings_score < 150 THEN 'Below 150'
            WHEN f.first_innings_score < 180 THEN '150-179'
            WHEN f.first_innings_score < 200 THEN '180-199'
            ELSE '200+'
        END AS target_range
    FROM first_innings f
    JOIN matches m
        ON f.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    target_range,
    COUNT(*) AS matches,
    SUM(winner_clean <> first_innings_team) AS chase_wins,
    ROUND(
        100.0 * SUM(winner_clean <> first_innings_team) / COUNT(*),
        2
    ) AS chase_win_percentage
FROM match_results
GROUP BY target_range
ORDER BY
    CASE target_range
        WHEN 'Below 150' THEN 1
        WHEN '150-179' THEN 2
        WHEN '180-199' THEN 3
        WHEN '200+' THEN 4
    END;
-- winings margin (runs vs wickets)
-- Anlayse wins by runs
WITH innings_scores AS (
    SELECT
        match_id,
        innings,
        batting_team_clean,
        SUM(total_delivery_runs) AS total_score
    FROM deliveries
    WHERE innings IN (1, 2)
    GROUP BY match_id, innings, batting_team_clean
),

match_scores AS (
    SELECT
        i1.match_id,
        i1.batting_team_clean AS first_innings_team,
        i1.total_score AS first_innings_score,
        i2.batting_team_clean AS second_innings_team,
        i2.total_score AS second_innings_score,
        m.winner_clean
    FROM innings_scores i1
    JOIN innings_scores i2
        ON i1.match_id = i2.match_id
        AND i1.innings = 1
        AND i2.innings = 2
    JOIN matches m
        ON i1.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)

SELECT
    match_id,
    first_innings_team,
    first_innings_score,
    second_innings_team,
    second_innings_score,
    first_innings_score - second_innings_score AS victory_margin_runs
FROM match_scores
WHERE winner_clean = first_innings_team
ORDER BY victory_margin_runs DESC;
-- summarise wins by runs
WITH innings_scores AS (
    SELECT
        match_id,
        innings,
        batting_team_clean,
        SUM(total_delivery_runs) AS total_score
    FROM deliveries
    WHERE innings IN (1, 2)
    GROUP BY match_id, innings, batting_team_clean
),
match_scores AS (
    SELECT
        i1.match_id,
        i1.batting_team_clean AS first_innings_team,
        i1.total_score AS first_innings_score,
        i2.batting_team_clean AS second_innings_team,
        i2.total_score AS second_innings_score,
        m.winner_clean
    FROM innings_scores i1
    JOIN innings_scores i2
        ON i1.match_id = i2.match_id
        AND i1.innings = 1
        AND i2.innings = 2
    JOIN matches m
        ON i1.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)
SELECT
    COUNT(*) AS matches_won_by_runs,
    ROUND(AVG(first_innings_score - second_innings_score), 2) AS average_margin,
    MIN(first_innings_score - second_innings_score) AS smallest_margin,
    MAX(first_innings_score - second_innings_score) AS largest_margin
FROM match_scores
WHERE winner_clean = first_innings_team;
-- refine the query
WITH innings_scores AS (
    SELECT
        match_id,
        innings,
        batting_team_clean,
        SUM(total_delivery_runs) AS total_score
    FROM deliveries
    WHERE innings IN (1, 2)
    GROUP BY match_id, innings, batting_team_clean
),
match_scores AS (
    SELECT
        i1.match_id,
        i1.batting_team_clean AS first_innings_team,
        i1.total_score AS first_innings_score,
        i2.batting_team_clean AS second_innings_team,
        i2.total_score AS second_innings_score,
        m.winner_clean
    FROM innings_scores i1
    JOIN innings_scores i2
        ON i1.match_id = i2.match_id
        AND i1.innings = 1
        AND i2.innings = 2
    JOIN matches m
        ON i1.match_id = m.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)
SELECT
    COUNT(*) AS matches_won_by_runs,
    ROUND(AVG(first_innings_score - second_innings_score), 2) AS average_margin,
    MIN(first_innings_score - second_innings_score) AS smallest_margin,
    MAX(first_innings_score - second_innings_score) AS largest_margin
FROM match_scores
WHERE winner_clean = first_innings_team
  AND first_innings_score > second_innings_score;
-- wiinings by wickets(chasing)
  -- 
SELECT
    match_id,
    batting_team_clean,
    COUNT(*) AS delivery_records,
    SUM(
        CASE
            WHEN player_dismissed IS NOT NULL
                 AND wicket_type <> 'retired hurt'
            THEN 1
            ELSE 0
        END
    ) AS wickets_lost
FROM deliveries
WHERE innings = 2
GROUP BY match_id, batting_team_clean
ORDER BY wickets_lost DESC
LIMIT 20;
-- Inspect dismissal columns
SELECT
    match_id,
    innings,
    striker,
    player_dismissed,
    wicket_type
FROM deliveries
WHERE innings = 2
LIMIT 20;
SELECT
    wicket_type,
    COUNT(*) AS records
FROM deliveries
WHERE innings IN (1, 2)
GROUP BY wicket_type
ORDER BY records DESC;

WITH second_innings AS (
    SELECT
        match_id,
        batting_team_clean,
        SUM(total_delivery_runs) AS total_score,
        SUM(
            CASE
                WHEN player_dismissed <> ''
                     AND wicket_type <> 'retired hurt'
                THEN 1
                ELSE 0
            END
        ) AS wickets_lost
    FROM deliveries
    WHERE innings = 2
    GROUP BY match_id, batting_team_clean
)
SELECT
    COUNT(*) AS matches_won_by_chasing,
    ROUND(AVG(10 - wickets_lost), 2) AS average_wickets_remaining,
    MIN(10 - wickets_lost) AS smallest_wickets_remaining,
    MAX(10 - wickets_lost) AS largest_wickets_remaining
FROM second_innings s
JOIN matches m
    ON s.match_id = m.match_id
WHERE m.match_status IN ('Completed', 'Super Over Decided')
  AND m.winner_clean = s.batting_team_clean;
-- Winning probability by first-innings score
WITH innings_scores AS (
    SELECT
        match_id,
        innings,
        SUM(total_delivery_runs) AS total_score
    FROM deliveries
    WHERE innings IN (1, 2)
    GROUP BY match_id, innings
),
match_results AS (
    SELECT
        i1.match_id,
        i1.total_score AS first_innings_score,
        m.winner_clean,
        m.match_status,
        t.batting_team_clean AS first_innings_team
    FROM innings_scores i1
    JOIN innings_scores i2
        ON i1.match_id = i2.match_id
        AND i1.innings = 1
        AND i2.innings = 2
    JOIN matches m
        ON i1.match_id = m.match_id
    JOIN (
        SELECT match_id, batting_team_clean
        FROM deliveries
        WHERE innings = 1
        GROUP BY match_id, batting_team_clean
    ) t
        ON i1.match_id = t.match_id
    WHERE m.match_status IN ('Completed', 'Super Over Decided')
)
SELECT
    CASE
        WHEN first_innings_score < 150 THEN 'Below 150'
        WHEN first_innings_score < 180 THEN '150-179'
        WHEN first_innings_score < 200 THEN '180-199'
        ELSE '200+'
    END AS score_range,
    COUNT(*) AS matches,
    SUM(winner_clean = first_innings_team) AS defending_wins,
    ROUND(
        100.0 * SUM(winner_clean = first_innings_team) / COUNT(*),github_analytics
        2
    ) AS defending_win_percentage
FROM match_results
GROUP BY score_range
ORDER BY MIN(first_innings_score);