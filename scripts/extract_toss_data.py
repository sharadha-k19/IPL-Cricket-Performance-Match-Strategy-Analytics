import csv
import glob
import os

source_folder = os.path.expanduser("~/Downloads/ipl_csv2")
output_file = "dataset/processed/toss_data.csv"

records = []

info_files = glob.glob(os.path.join(source_folder, "*_info.csv"))

for file_path in info_files:
    match_data = {}

    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)

        for row in reader:
            if len(row) >= 3 and row[0] == "info":
                match_data[row[1]] = row[2]

    records.append({
        "match_id": match_data.get("match_id"),
        "toss_winner": match_data.get("toss_winner"),
        "toss_decision": match_data.get("toss_decision"),
        "winner": match_data.get("winner")
    })

with open(output_file, "w", newline="", encoding="utf-8") as file:
    fieldnames = ["match_id", "toss_winner", "toss_decision", "winner"]
    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(records)

print("Total metadata files:", len(info_files))
print("Records extracted:", len(records))
print("Saved to:", output_file)
