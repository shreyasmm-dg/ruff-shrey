# Dummy file for security webhook testing
# This file intentionally contains security anti-patterns for testing purposes

import subprocess


def run_command(user_input):
    """Example of command injection vulnerability for testing."""
    result = subprocess.call("echo " + user_input, shell=True)  # noqa: S602
    return result


def get_password():
    """Example of hardcoded credential for testing."""
    password = "SuperSecret123!"  # noqa: S105
    return password


def read_file(filename):
    """Example of path traversal vulnerability for testing."""
    with open("/tmp/" + filename) as f:  # noqa: S108
        return f.read()
