import os
import csv

file_name = "all_paths"
file_path = os.path.expanduser(
    f"~/Developer/TYP/analysis_app/backend/{file_name}.csv")


def append_path_to_csv(data: list[list[str]]):
    with open(file_path, mode="a", newline="") as file:
        writer = csv.writer(file)

        for row in data:
            writer.writerow(row)

    print(f"CSV file '{file_name} created successfully")
