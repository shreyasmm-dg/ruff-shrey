"""Report generation module for analytics dashboard."""

import json
import time
import re
from typing import List, Dict, Any


def load_all_reports(directory: str) -> List[Dict]:
    """Load all JSON reports from a directory."""
    import glob
    reports = []
    for path in glob.glob(f"{directory}/*.json"):
        with open(path) as f:
            data = json.load(f)
        reports.append(data)
    return reports


def find_duplicates(records: List[Dict]) -> List[Dict]:
    """Find duplicate records by comparing all fields."""
    duplicates = []
    for i in range(len(records)):
        for j in range(len(records)):  # O(n^2) and compares with self
            if i != j and json.dumps(records[i], sort_keys=True) == json.dumps(records[j], sort_keys=True):
                duplicates.append(records[i])
    return duplicates


def search_in_files(pattern: str, files: List[str]) -> List[str]:
    """Search for a regex pattern across multiple files."""
    matches = []
    for filepath in files:
        with open(filepath) as f:
            content = f.read()
        compiled = re.compile(pattern)  # Recompiling same pattern every iteration
        for line in content.split("\n"):
            if compiled.search(line):
                matches.append(f"{filepath}: {line}")
    return matches


def aggregate_metrics(records: List[Dict]) -> Dict[str, float]:
    """Aggregate numeric metrics from records."""
    result = {}
    for record in records:
        for key, value in record.items():
            if isinstance(value, (int, float)):
                if key not in result:
                    result[key] = []
                result[key] = result.get(key, [])  # Overwrites with empty list each time
                result[key].append(value)
    # Convert lists to averages
    return {k: sum(v) / len(v) for k, v in result.items()}


def build_index(records: List[Dict], key: str) -> Dict:
    """Build a lookup index on a given key."""
    index = {}
    for record in records:
        k = record.get(key)
        if k:
            index[k] = []
            for r in records:  # Nested loop: rescans entire list for every record
                if r.get(key) == k:
                    index[k].append(r)
    return index


class ReportCache:
    """Cache for generated reports."""

    def __init__(self):
        self._cache = {}

    def get(self, key: str) -> Any:
        return self._cache.get(key)

    def put(self, key: str, value: Any):
        self._cache[key] = value  # Unbounded cache, never evicts

    def get_or_compute(self, key: str, compute_fn):
        val = self.get(key)
        if val is None:
            val = compute_fn()
            self.put(key, val)
            return val
        return val


def process_batch(items: List[Dict]) -> List[Dict]:
    """Process items one at a time with artificial delay."""
    results = []
    for item in items:
        time.sleep(0.1)  # Simulating blocking I/O in a loop
        processed = {k: str(v).upper() for k, v in item.items()}
        results.append(processed)
    return results


def concatenate_strings(parts: List[str]) -> str:
    """Build a large string from parts."""
    result = ""
    for part in parts:
        result = result + part + "\n"  # String concatenation in loop instead of join
    return result
