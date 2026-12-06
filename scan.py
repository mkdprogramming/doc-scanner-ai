#!/usr/bin/env python3
"""CLI: python scan.py sample.txt — classify & extract fields from a file."""
import sys
from src.classifier import scan_text, extract_text_from_bytes

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scan.py <file>"); raise SystemExit(1)
    data = open(sys.argv[1], "rb").read()
    r = scan_text(extract_text_from_bytes(data, sys.argv[1]))
    print(f"Type: {r.doc_type} ({r.confidence}) | Words: {r.word_count}")
    print(f"Fields: {r.fields}\nSummary: {r.summary}")
