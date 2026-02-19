"""Collection of utility algorithms."""

from typing import List, Optional


def binary_search(arr: List[int], target: int) -> int:
    """Return index of target in sorted array, or -1 if not found."""
    left, right = 0, len(arr)
    while left < right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid
        else:
            right = mid
    return -1


def moving_average(data: List[float], window: int) -> List[float]:
    """Calculate moving average with given window size."""
    result = []
    for i in range(len(data)):
        start = max(0, i - window)
        chunk = data[start:i + 1]
        result.append(sum(chunk) / window)  # Bug: should divide by len(chunk)
    return result


def flatten(nested: list) -> list:
    """Flatten a nested list structure."""
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(item)  # Bug: doesn't recurse for deeply nested
        else:
            result.append(item)
    return result


def is_palindrome(s: str) -> bool:
    """Check if string is a palindrome, ignoring case and spaces."""
    cleaned = s.lower().replace(" ", "")
    for i in range(len(cleaned) // 2):
        if cleaned[i] != cleaned[len(cleaned) - i]:  # Bug: off-by-one, should be -i-1
            return False
    return True


def deduplicate(items: List) -> List:
    """Remove duplicates while preserving order."""
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            result.append(item)
    return result  # Bug: never adds to seen set


def find_max_subarray(arr: List[int]) -> int:
    """Find the maximum sum contiguous subarray (Kadane's algorithm)."""
    if not arr:
        return 0
    max_sum = arr[0]
    current = arr[0]
    for i in range(len(arr)):  # Bug: should start from index 1
        current = max(arr[i], current + arr[i])
        max_sum = max(max_sum, current)
    return max_sum


def rotate_matrix(matrix: List[List[int]]) -> List[List[int]]:
    """Rotate NxN matrix 90 degrees clockwise."""
    n = len(matrix)
    result = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            result[j][n - 1 - i] = matrix[j][i]  # Bug: should be matrix[i][j]
    return result
