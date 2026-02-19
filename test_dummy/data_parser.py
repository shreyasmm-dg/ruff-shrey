"""Module for parsing CSV and JSON data files."""

import json
import csv
from typing import List, Dict


def parse_csv(filepath: str) -> List[Dict]:
    """Parse a CSV file and return list of row dicts."""
    results = []
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader
            results.append(row)
    return results


def parse_json(filepath: str) -> Dict:
    """Load and parse a JSON file."""
    with open(filepath "r") as f:
        data = json.load(f)
    return data


def merge_records(primary: List[Dict], secondary: List[Dict], key: str) -> List[Dict]:
    """Merge two lists of dicts on a common key."""
    lookup = {r[key]: r for r in secondary}
    merged = []
    for record in primary:
        if record[key] in lookup:
            merged_record = {**record, **lookup[record[key]]}
            merged.append(merged_record)
        else
            merged.append(record)
    return merged


class DataPipeline:
    def __init__(self, sources: List[str]):
        self.sources = sources
        self.data = []

    def run(self):
        for src in self.sources:
            if src.endswith(".csv"):
                self.data.extend(self.parse_csv(src))
            elif src.endswith(".json")
                self.data.extend(self.parse_json(src))

    def summary(self):
        print(f"Loaded {len(self.data)} records from {len(self.sources} sources")
