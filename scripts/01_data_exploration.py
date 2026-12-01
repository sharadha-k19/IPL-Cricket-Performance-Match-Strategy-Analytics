import pandas as pd

df = pd.read_csv("/Users/sharadhakattalingannagari/Downloads/ipl_csv2/335982.csv")

print(df.head())
print(df.shape)
print(df.columns)

print(df.isnull().sum())
df.info()

print(df["innings"].value_counts())
print(df["batting_team"].value_counts())
print(df["season"].unique())
print(df.duplicated().sum())
print(df["match_id"].nunique())


import os

folder_path = "/Users/sharadhakattalingannagari/Downloads/ipl_csv2"

files = os.listdir(folder_path)

print("Total files:", len(files))
print(files[:10])

delivery_files = [f for f in files if f.endswith(".csv") and not f.endswith("_info.csv")]

info_files = [f for f in files if f.endswith("_info.csv")]

print("Delivery files:", len(delivery_files))
print("Info files:", len(info_files))

delivery_ids = {f.replace(".csv", "") for f in delivery_files}

info_ids = {f.replace("_info.csv", "") for f in info_files}

missing_info = delivery_ids - info_ids
missing_delivery = info_ids - delivery_ids

print("Delivery files without info:", missing_info)
print("Info files without delivery:", missing_delivery)

print(delivery_files[:5])
print(delivery_files[-5:])

import os

folder_path = "/Users/sharadhakattalingannagari/Downloads/ipl_csv2"

for file in delivery_files[:5]:
    temp_df = pd.read_csv(os.path.join(folder_path, file))
    print(file, temp_df.shape)
    print(temp_df.columns.tolist())
    print("-" * 50)
    
expected_columns = pd.read_csv(
    os.path.join(folder_path, delivery_files[0])
).columns.tolist()

inconsistent_files = []

for file in delivery_files:
    temp_df = pd.read_csv(os.path.join(folder_path, file))

    if temp_df.columns.tolist() != expected_columns:
        inconsistent_files.append(file)

print("Total files checked:", len(delivery_files))
print("Inconsistent files:", len(inconsistent_files))
print("Files with different columns:", inconsistent_files)

all_matches = []

for file in delivery_files:
    file_path = os.path.join(folder_path, file)

    temp_df = pd.read_csv(file_path, low_memory=False)

    all_matches.append(temp_df)

ipl_df = pd.concat(all_matches, ignore_index=True)

print("Combined dataset shape:", ipl_df.shape)
print("Total unique matches:", ipl_df['match_id'].nunique())
print(ipl_df.head())

ipl_df.info()
ipl_df.isnull().sum()
ipl_df.duplicated().sum()

ipl_df['batting_team'].nunique()


print("Missing values:")
print(ipl_df.isnull().sum())

print("Duplicate rows:", ipl_df.duplicated().sum())

print("Number of batting teams:", ipl_df['batting_team'].nunique())


print(ipl_df['season'].dtype)
print(ipl_df['season'].unique())
print(ipl_df['season'].apply(type).value_counts())
ipl_df['season'] = ipl_df['season'].astype(str)
season_matches = (
    ipl_df.groupby('season')['match_id']
    .nunique()
    .sort_index()
)

print(season_matches)

consolidated_df = pd.read_csv(
    os.path.join(folder_path, "all_matches.csv"),
    low_memory=False
)

print("Consolidated file shape:", consolidated_df.shape)

print("Individual files combined:", ipl_df.shape)

print(
    "Exact duplicates in consolidated file:",
    consolidated_df.duplicated().sum()
)

print(
    "Exact duplicates in individual files:",
    ipl_df.duplicated().sum()
)

print(ipl_df.info())

print("Missing values:")
print(ipl_df.isnull().sum())

print("Duplicate rows:", ipl_df.duplicated().sum())

print("Unique matches:", ipl_df['match_id'].nunique())

print("Batting teams:", ipl_df['batting_team'].nunique())



# Load the consolidated dataset directly
ipl_df = pd.read_csv(
    os.path.join(folder_path, "all_matches.csv"),
    low_memory=False
)

# Standardize season data type
ipl_df['season'] = ipl_df['season'].astype(str)

# Verify
print("Dataset shape:", ipl_df.shape)
print("Unique matches:", ipl_df['match_id'].nunique())
print("Duplicate rows:", ipl_df.duplicated().sum())

print(ipl_df['start_date'].dtype)

print(ipl_df['non_boundary'].value_counts(dropna=False))

print(ipl_df['batting_team'].unique())

print("Total seasons:", ipl_df['season'].nunique())

print("Earliest match:", ipl_df['start_date'].min())

print("Latest match:", ipl_df['start_date'].max())

season_matches = (
    ipl_df.groupby('season')['match_id']
    .nunique()
    .sort_index()
)

print("\nMatches per season:")
print(season_matches)
# Check which matches are missing in 2024
matches_2024 = ipl_df[ipl_df['season'] == '2024']

print("2024 match count:", matches_2024['match_id'].nunique())

print("Match dates:")
print(
    matches_2024.groupby('match_id')['start_date']
    .first()
    .sort_values()
)

# check the date gaps
matches_2024=(ipl_df[ipl_df['season'] == '2024']
              .groupby('match_id')['start_date']
              .first()
              .sort_values()) 
print('total matches:',len(matches_2024))
print("\nDates with match counts:")
print(matches_2024.value_counts().sort_index())

# inspect the last matches
print(matches_2024.tail(10))

# check the dataset's actual date range
print("Earliest match:",ipl_df['start_date'].min())
print("Latest match:",ipl_df['start_date'].max())

#check data completeness and season consistency
# heck whether any match has multiple eason labels
season_consistency=(ipl_df.groupby('match_id')['season'].nunique())
print("matches with multiple season:",(season_consistency>1).sum()) #result =0

#check the number of innings per match
innings_per_match=(ipl_df.groupby('match_id')['innings'].nunique())
print(innings_per_match.value_counts().sort_index())

#check atches with unusual few deliveries
delivery_per_match=(ipl_df.groupby('match_id').size())
print(delivery_per_match.describe())

print("\nMatches with fewer than 60 delivery records:")
print(delivery_per_match[delivery_per_match<60])
#Investigate the matches with fewer than 60 deliveries
short_matches=delivery_per_match[delivery_per_match<60].index.tolist()
print('\nshort matches:',short_matches)
print(ipl_df[ipl_df['match_id'].isin(short_matches)]
      .groupby(['match_id','season','start_date','venue'])
      .agg(
          delivery_records=('ball','count'),
          innings_count=('innings','nunique'),
          batting_teams=('batting_team','nunique')
      ))
#investigate unusual innings count
unusual_innings=innings_per_match[(innings_per_match==1)|(innings_per_match>2)]
print("\nunusual innings count:",unusual_innings)

# Insepct the innings sturcture 
unusual_match_ids = unusual_innings.index

innings_details = (
    ipl_df[ipl_df['match_id'].isin(unusual_match_ids)]
    .groupby(['match_id', 'season', 'start_date', 'innings'])
    .agg(
        batting_team=('batting_team', 'first'),
        bowling_team=('bowling_team', 'first'),
        delivery_records=('ball', 'count'),
        total_runs=('runs_off_bat', 'sum'),
        extras=('extras', 'sum')
    )
    .reset_index()
)

print("\n Inings details:",innings_details.to_string(index=False))

# Insect the 6 mathces
one_innings_matches = (
    ipl_df.groupby('match_id')['innings']
    .nunique()
)

one_innings_ids = one_innings_matches[
    one_innings_matches == 1
].index

one_innings_details = (
    ipl_df[ipl_df['match_id'].isin(one_innings_ids)]
    .groupby(['match_id', 'season', 'start_date', 'venue'])
    .agg(
        batting_team=('batting_team', 'first'),
        bowling_team=('bowling_team', 'first'),
        delivery_records=('ball', 'count'),
        total_runs=('runs_off_bat', 'sum'),
        extras=('extras', 'sum')
    )
    .reset_index()
)

print("\n one innings details:",one_innings_details.to_string(index=False))

#Verify match outcomes using Cricsheet metadata
import csv
import os

info_path = os.path.join(folder_path, "501265_info.csv")

with open(info_path, 'r') as file:
    reader = csv.reader(file)

    for row in reader:
        print(row)
        
#Inspect the remaining five matches
short_info_ids = [
    829763,
    1359519,
    1473492,
    1473495,
    1527685
]

for match_id in short_info_ids:

    info_path = os.path.join(
        folder_path,
        f"{match_id}_info.csv"
    )

    print("\nMatch ID:", match_id)

    with open(info_path, 'r') as file:
        reader = csv.reader(file)

        for row in reader:
            if row[0] == 'info' and row[1] in [
                'season',
                'date',
                'outcome',
                'winner',
                'by'
            ]:
                print(row)
                
#Investigate Super Overs
super_over_matches = (
    ipl_df[ipl_df['innings'] > 2]
    ['match_id']
    .nunique()
)

print("Matches containing Super Overs:", super_over_matches)

super_over_data = ipl_df[ipl_df['innings'] > 2]

print("Super Over delivery records:", len(super_over_data))

print(
    super_over_data.groupby('innings')['match_id']
    .nunique()
)

#Create a match-level quality report
match_quality = ipl_df.groupby('match_id').agg(
    season_count=('season', 'nunique'),
    date_count=('start_date', 'nunique'),
    venue_count=('venue', 'nunique'),
    batting_teams=('batting_team', 'nunique'),
    bowling_teams=('bowling_team', 'nunique'),
    innings_count=('innings', 'nunique')
)

print(match_quality.describe())

print("Matches with multiple seasons:",
      (match_quality['season_count'] > 1).sum())

print("Matches with multiple dates:",
      (match_quality['date_count'] > 1).sum())

print("Matches with multiple venues:",
      (match_quality['venue_count'] > 1).sum())

#Validate team participation
team_validation = match_quality[
    (match_quality['batting_teams'] != 2) |
    (match_quality['bowling_teams'] != 2)
]

print("Matches requiring team validation:")
print(team_validation)

team_pairs = ipl_df.groupby('match_id').agg(
    batting_team=('batting_team', 'first'),
    bowling_team=('bowling_team', 'first')
)

same_team_matches = team_pairs[
    team_pairs['batting_team'] == team_pairs['bowling_team']
]

print("Matches where batting and bowling teams are the same:")
print(same_team_matches)

#Next validation: Missing values
missing_values = pd.DataFrame({
    'missing_count': ipl_df.isnull().sum(),
    'missing_percentage': (
        ipl_df.isnull().sum() / len(ipl_df)
    ) * 100
})

missing_values = missing_values[
    missing_values['missing_count'] > 0
].sort_values(
    by='missing_percentage',
    ascending=False
)

print(missing_values)

#Understand actual values and data types
#Wicket-related columns
print(ipl_df[
    ['wicket_type', 'player_dismissed',
     'other_wicket_type', 'other_player_dismissed']
].dtypes)

print(ipl_df['wicket_type'].value_counts(dropna=False))
#Extras-related columns
extras_columns = [
    'wides', 'noballs', 'byes',
    'legbyes', 'penalty'
]

print(ipl_df[extras_columns].dtypes)

print(ipl_df[extras_columns].isnull().sum())
#Non-boundary column
print(ipl_df['non_boundary'].value_counts(dropna=False))
#Verify the actual values
#Check extras values
extras_columns = [
    'wides', 'noballs', 'byes',
    'legbyes', 'penalty'
]

for col in extras_columns:
    print(f"\n{col}")
    print(ipl_df[col].value_counts(dropna=False).sort_index())
#Check wicket consistency
wicket_rows = ipl_df[ipl_df['wicket_type'].notna()]

print("Total wicket records:", len(wicket_rows))

print(
    "Wicket records with dismissed player:",
    wicket_rows['player_dismissed'].notna().sum()
)

print(
    "Wicket records without dismissed player:",
    wicket_rows['player_dismissed'].isna().sum()
)

print(
    "Dismissed player without wicket type:",
    (
        ipl_df['player_dismissed'].notna() &
        ipl_df['wicket_type'].isna()
    ).sum()
)
#Investigate non-boundary records
print(
    ipl_df.loc[
        ipl_df['non_boundary'].notna(),
        [
            'match_id', 'innings', 'ball',
            'striker', 'runs_off_bat',
            'extras', 'non_boundary'
        ]
    ].head(10)
)
#Check total runs consistency
extras_columns = [
    'wides', 'noballs', 'byes',
    'legbyes', 'penalty'
]

calculated_extras = ipl_df[extras_columns].fillna(0).sum(axis=1)

print("Rows with inconsistent extras:",
      (calculated_extras != ipl_df['extras']).sum())
print(
    ipl_df.loc[
        calculated_extras != ipl_df['extras'],
        [
            'match_id', 'innings', 'ball',
            'runs_off_bat', 'extras',
            'wides', 'noballs', 'byes',
            'legbyes', 'penalty'
        ]
    ].head(10)
)
#Verify total runs
scoring_columns = [
    'runs_off_bat',
    'extras'
]

print(ipl_df[scoring_columns].describe())
print("Missing runs off bat:",
      ipl_df['runs_off_bat'].isnull().sum())

print("Missing extras:",
      ipl_df['extras'].isnull().sum())

print("Negative runs off bat:",
      (ipl_df['runs_off_bat'] < 0).sum())

print("Negative extras:",
      (ipl_df['extras'] < 0).sum())
#Legal deliveries
print("Total delivery records:", len(ipl_df))

print("Wide deliveries:",
      ipl_df['wides'].notna().sum())

print("No-ball deliveries:",
      ipl_df['noballs'].notna().sum())
illegal_deliveries = (
    ipl_df['wides'].notna() |
    ipl_df['noballs'].notna()
)

print("Illegal delivery records:",
      illegal_deliveries.sum())

print("Potential legal delivery records:",
      (~illegal_deliveries).sum())
#Validate delivery-level run calculations and innings scores
ipl_df['total_delivery_runs'] = (
    ipl_df['runs_off_bat'] + ipl_df['extras']
)
innings_scores = ipl_df.groupby(
    ['match_id', 'innings', 'batting_team']
).agg(
    total_runs=('total_delivery_runs', 'sum'),
    batter_runs=('runs_off_bat', 'sum'),
    extras=('extras', 'sum'),
    delivery_records=('ball', 'count')
).reset_index()

print(innings_scores.head(10))
print(
    "Inconsistent innings scores:",
    (
        innings_scores['total_runs'] !=
        innings_scores['batter_runs'] + innings_scores['extras']
    ).sum()
)
#Investigate innings duration
innings_scores['legal_balls'] = (
    ipl_df.assign(
        legal_delivery=~(
            ipl_df['wides'].notna() |
            ipl_df['noballs'].notna()
        )
    )
    .groupby(['match_id', 'innings', 'batting_team'])
    ['legal_delivery']
    .sum()
    .values
)

print(innings_scores.head(10))
print(
    innings_scores['legal_balls'].describe()
)
#Find innings with more than 120 legal balls
unusual_innings = innings_scores[
    innings_scores['legal_balls'] > 120
]

print(unusual_innings)
short_innings = innings_scores[
    innings_scores['legal_balls'] < 60
]

print(short_innings)
#Investigating the 121-ball innings
unusual_delivery = ipl_df[
    (ipl_df['match_id'] == 419155) &
    (ipl_df['innings'] == 1)
]

print(unusual_delivery[
    ['ball', 'actual_delivery', 'runs_off_bat',
     'extras', 'wides', 'noballs']
].to_string(index=False))
#Separate regular innings from Super Overs
innings_scores['innings_type'] = innings_scores['innings'].apply(
    lambda x: 'Regular' if x <= 2 else 'Super Over'
)

print(
    innings_scores.groupby('innings_type').agg(
        innings_count=('match_id', 'count'),
        average_legal_balls=('legal_balls', 'mean'),
        minimum_legal_balls=('legal_balls', 'min'),
        maximum_legal_balls=('legal_balls', 'max')
    )
)

#Check the match metadata
info_path = os.path.join(folder_path, "419155_info.csv")

with open(info_path, 'r') as file:
    reader = csv.reader(file)

    for row in reader:
        if row[0] == 'info':
            print(row)
            
#Check the final 15 deliveries
print(
    ipl_df.loc[
        (ipl_df['match_id'] == 419155) &
        (ipl_df['innings'] == 1),
        ['ball', 'actual_delivery', 'wides', 'noballs']
    ].tail(15)
)

print(
    ipl_df.loc[
        (ipl_df['match_id'] == 419155) &
        (ipl_df['innings'] == 1) &
        (ipl_df['ball'].astype(str).str.startswith('18.')),
        ['ball', 'actual_delivery', 'runs_off_bat',
         'extras', 'wides', 'noballs', 'wicket_type']
    ]
)

cleaned_df = ipl_df.copy()

print("Original shape:", ipl_df.shape)
print("Cleaned copy shape:", cleaned_df.shape)
#Standardize team names
# Check the current team names.
print(sorted(cleaned_df['batting_team'].unique()))
#team standardization and missing-value assessment
# 1. Standardize historical team names
team_mapping = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings',
    'Royal Challengers Bangalore': 'Royal Challengers Bengaluru',
    'Rising Pune Supergiant': 'Rising Pune Supergiants'
}

cleaned_df['batting_team_clean'] = (
    cleaned_df['batting_team'].replace(team_mapping)
)

cleaned_df['bowling_team_clean'] = (
    cleaned_df['bowling_team'].replace(team_mapping)
)

# 2. Check standardized teams
print("Unique batting teams:",
      cleaned_df['batting_team_clean'].nunique())

print("\nTeam names:")
print(sorted(cleaned_df['batting_team_clean'].unique()))

# 3. Check missing values
missing_report = pd.DataFrame({
    'Missing_Count': cleaned_df.isnull().sum(),
    'Missing_Percentage': (
        cleaned_df.isnull().mean() * 100
    ).round(2)
})

print("\nMissing value report:")
print(missing_report[missing_report['Missing_Count'] > 0]
      .sort_values('Missing_Percentage', ascending=False))
# Apply missing-value handling
# Fill missing extras with zero
extras_columns = [
    'wides', 'noballs', 'byes', 'legbyes', 'penalty'
]

cleaned_df[extras_columns] = (
    cleaned_df[extras_columns].fillna(0)
)

# Remove completely empty columns
cleaned_df = cleaned_df.drop(
    columns=['other_wicket_type', 'other_player_dismissed']
)

# Convert date column
cleaned_df['start_date'] = pd.to_datetime(
    cleaned_df['start_date']
)

print("Dataset shape:", cleaned_df.shape)
print("\nMissing values remaining:")
print(cleaned_df.isnull().sum()[cleaned_df.isnull().sum() > 0])
# Validate extras
extras_check = (
    cleaned_df[extras_columns].sum(axis=1)
    == cleaned_df['extras']
)

print("Extras mismatches:", (~extras_check).sum())

print("Cleaned dataset shape:", cleaned_df.shape)

extras_check = (
    cleaned_df[extras_columns].sum(axis=1)
    == cleaned_df['extras']
)

print("Extras mismatches:", (~extras_check).sum())

import os

# Get the main project folder
project_path = os.path.dirname(os.path.dirname(__file__))

# Create processed dataset folder
output_path = os.path.join(
    project_path,
    'dataset',
    'processed'
)

os.makedirs(output_path, exist_ok=True)

# Save cleaned dataset
cleaned_df.to_csv(
    os.path.join(output_path, 'ipl_cleaned.csv'),
    index=False
)

print("Cleaned dataset saved successfully!")
cleaned_df.to_csv(
    os.path.join(output_path, 'ipl_cleaned.csv'),
    index=False
)
match_df = (
    cleaned_df.groupby('match_id')
    .agg(
        season=('season', 'first'),
        start_date=('start_date', 'first'),
        venue=('venue', 'first'),
        innings_count=('innings', 'nunique')
    )
    .reset_index()
)

print("Total unique matches:", match_df.shape[0])
print(match_df.head())

# Build the match results dataset
import glob
import csv

results = []

info_files = glob.glob(
    os.path.join(folder_path, '*_info.csv')
)

for file_path in info_files:
    match_id = int(
        os.path.basename(file_path).replace('_info.csv', '')
    )

    winner = None
    outcome = None

    with open(file_path, 'r') as file:
        reader = csv.reader(file)

        for row in reader:
            if row[0] == 'info' and row[1] == 'winner':
                winner = row[2]

            elif row[0] == 'info' and row[1] == 'outcome':
                outcome = row[2]

    results.append({
        'match_id': match_id,
        'winner': winner,
        'outcome': outcome
    })

results_df = pd.DataFrame(results)

print("Results shape:", results_df.shape)
print(results_df.head())
# validate 
print("Unique match IDs:", results_df['match_id'].nunique())

print("\nMissing winners:", results_df['winner'].isna().sum())

print("\nOutcome distribution:")
print(results_df['outcome'].value_counts(dropna=False))
# Identify tied matches
tied_matches = results_df[
    results_df['outcome'] == 'tie'
]

print("Number of tied matches:", len(tied_matches))
print(tied_matches[['match_id', 'winner', 'outcome']])

tie_id = int(tied_matches.iloc[0]['match_id'])

tie_info_path = os.path.join(
    folder_path,
    f'{tie_id}_info.csv'
)

with open(tie_info_path, 'r') as file:
    reader = csv.reader(file)

    for row in reader:
        if row[0] == 'info' and row[1] in [
            'winner', 'outcome'
        ]:
            print(row)
# Extract tie-related metadata automatically
for match_id in tied_matches['match_id']:
    info_path = os.path.join(
        folder_path,
        f'{int(match_id)}_info.csv'
    )

    print(f"\nMatch ID: {match_id}")

    with open(info_path, 'r') as file:
        reader = csv.reader(file)

        for row in reader:
            if row[0] == 'info' and row[1] in [
                'winner', 'outcome'
            ]:
                print(row)
# Calculate Super Over scores
super_over_scores = (
    cleaned_df[
        (cleaned_df['match_id'].isin(tied_matches['match_id'])) &
        (cleaned_df['innings'] > 2)
    ]
    .groupby(['match_id', 'innings', 'batting_team_clean'])
    .agg(
        super_over_runs=('total_delivery_runs', 'sum')
    )
    .reset_index()
    .sort_values(['match_id', 'innings'])
)

print(super_over_scores.to_string(index=False))
# Automatically determine Super Over winners
super_over_results = []

for match_id, group in super_over_scores.groupby('match_id'):

    group = group.sort_values('innings').reset_index(drop=True)

    winner = None

    for i in range(0, len(group) - 1, 2):

        team1 = group.iloc[i]['batting_team_clean']
        runs1 = group.iloc[i]['super_over_runs']

        team2 = group.iloc[i + 1]['batting_team_clean']
        runs2 = group.iloc[i + 1]['super_over_runs']

        if runs1 > runs2:
            winner = team1
            break

        elif runs2 > runs1:
            winner = team2
            break

    super_over_results.append({
        'match_id': match_id,
        'super_over_winner': winner
    })

super_over_winners_df = pd.DataFrame(super_over_results)

print(super_over_winners_df.to_string(index=False))
# Update the match results
results_df = results_df.merge(
    super_over_winners_df,
    on='match_id',
    how='left'
)

results_df['winner'] = results_df['winner'].fillna(
    results_df['super_over_winner']
)

results_df.drop(columns=['super_over_winner'], inplace=True)

print("Missing winners after Super Over:", results_df['winner'].isna().sum())
print(results_df[results_df['outcome'] == 'tie'])
# Create a final match result status
results_df['match_status'] = 'Completed'

# Identify matches with no result
results_df.loc[
    results_df['outcome'] == 'no result',
    'match_status'
] = 'No Result'

# Identify unresolved ties
results_df.loc[
    (results_df['outcome'] == 'tie') &
    (results_df['winner'].isna()),
    'match_status'
] = 'Tie'

# Identify ties decided by Super Over
results_df.loc[
    (results_df['outcome'] == 'tie') &
    (results_df['winner'].notna()),
    'match_status'
] = 'Super Over Decided'
# Check the results
print(results_df['match_status'].value_counts())

print("\nMissing winners:", results_df['winner'].isna().sum())

print("\nUnresolved matches:")
print(
    results_df.loc[
        results_df['match_status'] == 'Tie',
        ['match_id', 'outcome', 'match_status']
    ]
)
# Merge match results with match information
match_df = match_df.merge(
    results_df[['match_id', 'winner', 'match_status']],
    on='match_id',
    how='left'
)

print(match_df.shape)
print(match_df.head())
# Prepare team participation data
# Standardize winner names
match_df['winner_clean'] = match_df['winner'].replace(team_mapping)

# Consider only regular innings (exclude Super Overs)
regular_deliveries = cleaned_df[
    cleaned_df['innings'].isin([1, 2])
]

# Get batting teams
batting_teams = regular_deliveries[
    ['match_id', 'batting_team_clean']
].rename(columns={'batting_team_clean': 'team'})

# Get bowling teams
bowling_teams = regular_deliveries[
    ['match_id', 'bowling_team_clean']
].rename(columns={'bowling_team_clean': 'team'})

# Combine both and remove duplicates
match_teams = pd.concat(
    [batting_teams, bowling_teams]
).drop_duplicates()

print(match_teams.shape)
print(match_teams['team'].nunique())
print(match_teams.groupby('match_id')['team'].nunique().value_counts())

#Calculate team match results
team_results = match_teams.merge(
    match_df[['match_id', 'winner_clean', 'match_status']],
    on='match_id',
    how='left'
)

# Identify wins, losses, ties and no-results
team_results['wins'] = (
    team_results['team'] == team_results['winner_clean']
).astype(int)

team_results['ties'] = (
    team_results['match_status'] == 'Tie'
).astype(int)

team_results['no_results'] = (
    team_results['match_status'] == 'No Result'
).astype(int)

team_results['losses'] = (
    team_results['match_status'].isin(
        ['Completed', 'Super Over Decided']
    ) & (team_results['wins'] == 0)
).astype(int)


team_summary = (
    team_results.groupby('team')
    .agg(
        matches_played=('match_id', 'nunique'),
        wins=('wins', 'sum'),
        losses=('losses', 'sum'),
        ties=('ties', 'sum'),
        no_results=('no_results', 'sum')
    )
    .reset_index()
)

team_summary['win_percentage'] = (
    team_summary['wins'] /
    (team_summary['wins'] + team_summary['losses'] + team_summary['ties'])
    * 100
).round(2)

team_summary = team_summary.sort_values(
    'win_percentage', ascending=False
)

print(team_summary)


# save the output
team_summary.to_csv(
    os.path.join(output_path, 'team_summary.csv'),
    index=False
)

print("Team summary saved successfully!")

# Analyze team performance 
print("Highest Win Percentage:")
print(team_summary.nlargest(1, 'win_percentage')[['team', 'win_percentage']])

print("\nMost Wins:")
print(team_summary.nlargest(1, 'wins')[['team', 'wins']])

print("\nMost Matches Played:")
print(team_summary.nlargest(1, 'matches_played')[['team', 'matches_played']])
# Season-wise IPL trend analysis
season_matches = (
    match_df.groupby('season')
    .agg(total_matches=('match_id', 'nunique'))
    .reset_index()
    .sort_values('season')
)

print(season_matches)
# Create  first EDA visualization
import matplotlib.pyplot as plt

plt.figure(figsize=(14, 6))

plt.bar(
    season_matches['season'],
    season_matches['total_matches']
)

plt.title('IPL Matches Played by Season')
plt.xlabel('Season')
plt.ylabel('Total Matches')
plt.xticks(rotation=45)
plt.tight_layout()

plt.show()

# Batting first vs chasing
innings_teams = (
    cleaned_df[cleaned_df['innings'].isin([1, 2])]
    .groupby(['match_id', 'innings'])
    ['batting_team_clean']
    .first()
    .reset_index()
)
innings_teams_pivot = innings_teams.pivot(
    index='match_id',
    columns='innings',
    values='batting_team_clean'
).reset_index()

innings_teams_pivot.columns = [
    'match_id', 'team1', 'team2'
]

print(innings_teams_pivot.head())
# Identify whether the winner batted first or chased
batting_strategy = innings_teams_pivot.merge(
    match_df[['match_id', 'winner_clean', 'match_status']],
    on='match_id',
    how='left'
)

# Exclude matches without a decided winner
batting_strategy = batting_strategy[
    batting_strategy['match_status'].isin(
        ['Completed', 'Super Over Decided']
    )
].copy()

# Identify whether the winner batted first or chased
batting_strategy['win_type'] = batting_strategy.apply(
    lambda row: 'Batting First' if row['winner_clean'] == row['team1']
    else 'Chasing' if row['winner_clean'] == row['team2']
    else 'Unknown',
    axis=1
)

print(batting_strategy['win_type'].value_counts())
# Calculate win percentages
strategy_summary = (
    batting_strategy['win_type']
    .value_counts()
    .reset_index()
)

strategy_summary.columns = ['win_type', 'wins']

strategy_summary['win_percentage'] = (
    strategy_summary['wins'] /
    strategy_summary['wins'].sum() * 100
).round(2)

print(strategy_summary)

strategy_summary.to_csv(
    os.path.join(output_path, 'strategy_summary.csv'),
    index=False
)
# Toss Impact Analysis
# Extract toss information from the _info.csv files
toss_info = []

for file_path in info_files:
    match_id = int(os.path.basename(file_path).replace('_info.csv', ''))

    toss_winner = None
    toss_decision = None

    with open(file_path, 'r') as file:
        reader = csv.reader(file)

        for row in reader:
            if row[0] == 'info' and row[1] == 'toss_winner':
                toss_winner = row[2]

            elif row[0] == 'info' and row[1] == 'toss_decision':
                toss_decision = row[2]

    toss_info.append({
        'match_id': match_id,
        'toss_winner': toss_winner,
        'toss_decision': toss_decision
    })

toss_df = pd.DataFrame(toss_info)

print(toss_df.shape)
print(toss_df.head())
# Standardize toss winners and merge results
toss_df['toss_winner_clean'] = toss_df['toss_winner'].replace(team_mapping)

toss_analysis = toss_df.merge(
    match_df[['match_id', 'winner_clean', 'match_status']],
    on='match_id',
    how='left',
    validate='one_to_one'
)

toss_analysis = toss_analysis[
    toss_analysis['match_status'].isin(
        ['Completed', 'Super Over Decided']
    )
].copy()

toss_analysis['toss_winner_won_match'] = (
    toss_analysis['toss_winner_clean'] == toss_analysis['winner_clean']
)

print(toss_analysis.head())
print(toss_analysis['toss_winner_won_match'].value_counts())
# Calculate the toss impact summary
toss_summary = (
    toss_analysis['toss_winner_won_match']
    .value_counts()
    .reset_index()
)

toss_summary.columns = ['toss_result', 'matches']

toss_summary['percentage'] = (
    toss_summary['matches'] /
    toss_summary['matches'].sum() * 100
).round(2)

print(toss_summary)

toss_summary.to_csv(
    os.path.join(output_path, 'toss_summary.csv'),
    index=False
)
# One more useful toss analysis
decision_summary = (
    toss_analysis.groupby('toss_decision')
    .agg(
        tosses=('match_id', 'nunique'),
        match_wins=('toss_winner_won_match', 'sum')
    )
    .reset_index()
)

decision_summary['win_percentage'] = (
    decision_summary['match_wins'] /
    decision_summary['tosses'] * 100
).round(2)

print(decision_summary)

decision_summary.to_csv(
    os.path.join(output_path, 'decision_summary.csv'),
    index=False
)
# Player batting performance
# Calculate batter statistics
# Regular innings only
batting_df = cleaned_df[
    cleaned_df['innings'].isin([1, 2])
].copy()

# Balls faced: wides are not counted
batting_df['balls_faced'] = (
    batting_df['wides'].fillna(0) == 0
).astype(int)

# Aggregate player performance
batter_summary = (
    batting_df.groupby('striker')
    .agg(
        total_runs=('runs_off_bat', 'sum'),
        balls_faced=('balls_faced', 'sum'),
        innings=('match_id', 'count')
    )
    .reset_index()
)

# Strike rate
batter_summary['strike_rate'] = (
    batter_summary['total_runs'] /
    batter_summary['balls_faced'] * 100
).round(2)

batter_summary = batter_summary.sort_values(
    'total_runs', ascending=False
)

print(batter_summary.head(10))

batting_df = cleaned_df[
    cleaned_df['innings'].isin([1, 2])
].copy()

# Balls faced (wide deliveries excluded; no-balls count)
batting_df['balls_faced'] = (
    batting_df['wides'] == 0
).astype(int)
# Correct batter summary
batter_summary = (
    batting_df.groupby('striker')
    .agg(
        total_runs=('runs_off_bat', 'sum'),
        balls_faced=('balls_faced', 'sum'),
        batting_innings=('match_id', 'nunique')
    )
    .reset_index()
)

batter_summary['strike_rate'] = (
    batter_summary['total_runs'] /
    batter_summary['balls_faced'].replace(0, float('nan')) * 100
).round(2)

batter_summary = batter_summary.sort_values(
    'total_runs', ascending=False
)

print(batter_summary.head(10))

batting_innings = (
    batting_df.groupby('striker')
    .agg(
        total_runs=('runs_off_bat', 'sum'),
        balls_faced=('balls_faced', 'sum')
    )
    .reset_index()
)

innings_count = (
    batting_df[['striker', 'match_id', 'innings']]
    .drop_duplicates()
    .groupby('striker')
    .size()
    .reset_index(name='batting_innings')
)

batter_summary = batting_innings.merge(
    innings_count,
    on='striker',
    how='left'
)

batter_summary['strike_rate'] = (
    batter_summary['total_runs'] /
    batter_summary['balls_faced'].replace(0, float('nan')) * 100
).round(2)

batter_summary = batter_summary.sort_values(
    'total_runs', ascending=False
)

print(batter_summary.head(10))

#Recalculate strike rate
batter_summary['strike_rate'] = (
    batter_summary['total_runs'] /
    batter_summary['balls_faced'].replace(0, float('nan')) * 100
).round(2)

print(batter_summary.nlargest(10, 'total_runs'))

# Create a top 10 batter visualization
import matplotlib.pyplot as plt

top_batters = batter_summary.nlargest(10, 'total_runs').sort_values(
    'total_runs', ascending=True
)

plt.figure(figsize=(10, 6))

plt.barh(
    top_batters['striker'],
    top_batters['total_runs']
)

plt.title('Top 10 IPL Run Scorers')
plt.xlabel('Total Runs')
plt.ylabel('Batter')
plt.tight_layout()

plt.show()
# 
batter_summary.to_csv(
    os.path.join(output_path, 'batter_summary.csv'),
    index=False
)
# Calculate dismissals per batter
dismissals = (
    batting_df[batting_df['player_dismissed'].notna()]
    .groupby('player_dismissed')
    .size()
    .reset_index(name='dismissals')
)

dismissals.rename(
    columns={'player_dismissed': 'striker'},
    inplace=True
)

print(dismissals.head())
# Merge dismissals with batting summary
batter_average = batter_summary.merge(
    dismissals,
    on='striker',
    how='left'
)

batter_average['dismissals'] = (
    batter_average['dismissals'].fillna(0)
)

batter_average['batting_average'] = (
    batter_average['total_runs'] /
    batter_average['dismissals'].replace(0, float('nan'))
).round(2)

# Minimum 50 batting innings
qualified_batters = batter_average[
    batter_average['batting_innings'] >= 50
].copy()

qualified_batters = qualified_batters.sort_values(
    'batting_average', ascending=False
)

print(
    qualified_batters[
        ['striker', 'total_runs', 'batting_innings',
         'dismissals', 'batting_average']
    ].head(10)
)

# Create a batting-average chart
top_average = qualified_batters.nlargest(
    10, 'batting_average'
).sort_values('batting_average')

plt.figure(figsize=(10, 6))

plt.barh(
    top_average['striker'],
    top_average['batting_average']
)

plt.title('Top 10 IPL Batters by Batting Average')
plt.xlabel('Batting Average')
plt.ylabel('Batter')

plt.tight_layout()
plt.show()

qualified_batters.to_csv(
    os.path.join(output_path, 'batting_average_summary.csv'),
    index=False
)

# Bowling performance analysis
# Prepare bowling data
bowling_df = cleaned_df[cleaned_df['innings'].isin([1,2])].copy()

print(bowling_df['wicket_type'].value_counts(dropna=False))
# Create the wicket calculation
bowler_wicket_types = [
    'caught',
    'bowled',
    'lbw',
    'caught and bowled',
    'stumped',
    'hit wicket'
]
bowling_df['bowler_wickets'] = (
    bowling_df['wicket_type'].isin(bowler_wicket_types).astype(int)
)
# Calculate total wickets per bowler
bowler_summary = (
    bowling_df.groupby('bowler')
    .agg(
        total_wickets=('bowler_wickets','sum')
    )
    .reset_index()
)

bowler_summary = bowler_summary.sort_values(
    'total_wickets', ascending=False
)

print(bowler_summary.head(10))

# Calculate runs conceded and legal balls
# Calculate the columns
# Runs conceded by the bowler
bowling_df['bowler_runs_conceded'] = (
    bowling_df['runs_off_bat'] +
    bowling_df['wides'] +
    bowling_df['noballs']
)

# Legal balls bowled
bowling_df['legal_balls'] = (
    (bowling_df['wides'] == 0) &
    (bowling_df['noballs'] == 0)
).astype(int)
# Aggregate bowling metrics
bowler_summary = (
    bowling_df.groupby('bowler')
    .agg(
        total_wickets=('bowler_wickets','sum'),
        runs_conceded=('bowler_runs_conceded','sum'),
        legal_balls=('legal_balls','sum')
    )
    .reset_index()
)

bowler_summary['overs_bowled'] = (
    bowler_summary['legal_balls'] / 6
).round(2)

bowler_summary['economy'] = (
    bowler_summary['runs_conceded'] /
    (bowler_summary['legal_balls'] / 6)
).round(2)

bowler_summary['bowling_strike_rate'] = (
    bowler_summary['legal_balls'] /
    bowler_summary['total_wickets'].replace(0, float('nan'))
).round(2)

bowler_summary = bowler_summary.sort_values(
    'total_wickets', ascending=False
)

print(bowler_summary.head(10))
# Create a bowling performance chart
top_bowlers = (
    bowler_summary.nlargest(10, 'total_wickets')
    .sort_values('total_wickets', ascending=True)
)

plt.figure(figsize=(10, 6))
plt.barh(top_bowlers['bowler'], top_bowlers['total_wickets'])
plt.title('Top 10 IPL Wicket-Taking Bowlers')
plt.xlabel('Total Wickets')
plt.ylabel('Bowler')
plt.tight_layout()
plt.show()

bowler_summary.to_csv(
    os.path.join(output_path, 'bowler_summary.csv'),
    index=False
)
# Venue Analysis
# Calculate innings scores by venue
# Keep only regular innings and decided matches
venue_df = cleaned_df[cleaned_df['innings'].isin([1,2])].copy()

venue_df = venue_df.merge(
    match_df[['match_id', 'match_status']],
    on='match_id',
    how='left'
)

venue_df = venue_df[
    venue_df['match_status'].isin(['Completed', 'Super Over Decided'])
]

# Calculate total score for each innings
innings_scores = (
    venue_df.groupby(['match_id', 'venue', 'innings', 'batting_team_clean'])
    .agg(
        innings_score=('total_delivery_runs', 'sum')
    )
    .reset_index()
)

print(innings_scores.head())
print(innings_scores.shape)
# Analyze scoring patterns by venue
venue_summary = (
    innings_scores.groupby('venue')
    .agg(
        total_innings=('innings_score', 'count'),
        average_score=('innings_score', 'mean'),
        highest_score=('innings_score', 'max')
    )
    .reset_index()
)

venue_summary['average_score'] = venue_summary['average_score'].round(2)

venue_summary = venue_summary.sort_values(
    'average_score', ascending=False
)

print(venue_summary.head(10))
# Analyze first-innings scores by venue
first_innings = innings_scores[innings_scores['innings'] == 1]

first_innings_summary = (
    first_innings.groupby('venue')
    .agg(
        matches=('match_id', 'nunique'),
        average_first_innings_score=('innings_score', 'mean'),
        highest_first_innings_score=('innings_score', 'max')
    )
    .reset_index()
)

first_innings_summary['average_first_innings_score'] = (
    first_innings_summary['average_first_innings_score'].round(2)
)

first_innings_summary = first_innings_summary.sort_values(
    'average_first_innings_score', ascending=False
)

print(first_innings_summary.head(10))
# Analyze chasing success by venue
# Convert innings scores into first and second innings columns
venue_pivot = innings_scores.pivot(
    index='match_id',
    columns='innings',
    values='batting_team_clean'
).reset_index()

venue_pivot.columns = ['match_id', 'team1', 'team2']

# Merge match results and venue
venue_match_analysis = venue_pivot.merge(
    match_df[['match_id', 'venue', 'winner_clean', 'match_status']],
    on='match_id',
    how='left'
)

# Keep only decided matches
venue_match_analysis = venue_match_analysis[
    venue_match_analysis['match_status'].isin(
        ['Completed', 'Super Over Decided']
    )
].copy()

# Identify whether the chasing team won
venue_match_analysis['chasing_win'] = (
    venue_match_analysis['winner_clean'] == venue_match_analysis['team2']
).astype(int)

venue_match_summary = (
    venue_match_analysis.groupby('venue')
    .agg(
        matches=('match_id', 'nunique'),
        chasing_wins=('chasing_win', 'sum')
    )
    .reset_index()
)

venue_match_summary['chasing_win_percentage'] = (
    venue_match_summary['chasing_wins'] /
    venue_match_summary['matches'] * 100
).round(2)

venue_match_summary = venue_match_summary.sort_values(
    'chasing_win_percentage', ascending=False
)

print(venue_match_summary.head(10))
# Create the venue charts
# Chart 1 — Top 10 venues by average first-innings score
top_venues = (
    first_innings_summary[
        first_innings_summary['matches'] >= 10
    ]
    .nlargest(10, 'average_first_innings_score')
    .sort_values('average_first_innings_score')
)

plt.figure(figsize=(10, 6))
plt.barh(
    top_venues['venue'],
    top_venues['average_first_innings_score']
)
plt.title('Top 10 Venues by Average First-Innings Score')
plt.xlabel('Average First-Innings Score')
plt.ylabel('Venue')
plt.tight_layout()
plt.show()
# Chart 2 — Chasing success by venue
reliable_venues = venue_match_summary[
    venue_match_summary['matches'] >= 20
].nlargest(10, 'chasing_win_percentage').sort_values(
    'chasing_win_percentage'
)

plt.figure(figsize=(10, 6))
plt.barh(
    reliable_venues['venue'],
    reliable_venues['chasing_win_percentage']
)
plt.title('Top Venues by Chasing Win Percentage')
plt.xlabel('Chasing Win Percentage')
plt.ylabel('Venue')
plt.tight_layout()
plt.show()
# Save our venue analysis outputs
venue_summary.to_csv(
    os.path.join(output_path, 'venue_summary.csv'),
    index=False
)

first_innings_summary.to_csv(
    os.path.join(output_path, 'first_innings_venue_summary.csv'),
    index=False
)

venue_match_summary.to_csv(
    os.path.join(output_path, 'venue_chasing_summary.csv'),
    index=False
)


print(os.listdir(output_path))
# 1A. Export the match-level table from Python
match_df.to_csv(
    os.path.join(output_path, 'matches.csv'),
    index=False
)
# Fix matches.csv
matches_sql = match_df[
    [
        'match_id',
        'season',
        'start_date',
        'venue',
        'innings_count',
        'winner_clean',
        'match_status'
    ]
].copy()

matches_sql.to_csv(
    os.path.join(output_path, 'matches.csv'),
    index=False
)

print(matches_sql.columns.tolist())
print(matches_sql.shape)
# Fix toss_data.csv
toss_sql = toss_df[
    [
        'match_id',
        'toss_winner',
        'toss_decision',
        'toss_winner_clean'
    ]
].copy()

toss_sql.to_csv(
    os.path.join(output_path, 'toss_data.csv'),
    index=False
)

print(toss_sql.head())
print(toss_sql.shape)