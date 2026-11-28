#!/usr/bin/env python3
"""Fake run command for tests: writes the run do-string into a marker file.

Usage: fake_run.py <marker_path> <do_string> [<result_path> <result_content>]
"""
import sys, os

marker = sys.argv[1]
content = sys.argv[2]
with open(marker, "w", encoding="utf-8") as f:
    f.write(content)

if len(sys.argv) >= 5:
    result_path = sys.argv[3]
    result_content = sys.argv[4]
    with open(result_path, "w", encoding="utf-8") as f:
        f.write(result_content)
