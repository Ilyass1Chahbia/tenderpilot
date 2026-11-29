import argparse, json, re, sys

parser = argparse.ArgumentParser()
parser.add_argument("case_number", type=int)
args = parser.parse_args()

with open("evaluation_cases.json", encoding="utf-8") as file:
    cases = json.load(file)

if not 1 <= args.case_number <= len(cases):
    parser.error(f"Choose a case number from 1 to {len(cases)}.")

case = cases[args.case_number - 1]
expected_page = case["expected_page"]
expected_pages = set() if expected_page is None else {expected_page}

answer = sys.stdin.read()
cited_pages = {
    int(page) for page in re.findall(r"\[Source \d+, page (\d+)\]", answer)
}

print("Expected pages:", sorted(expected_pages))
print("Cited pages:", sorted(cited_pages))

if cited_pages == expected_pages:
    print("PASS")
else:
    raise SystemExit("FAIL: missing or incorrect page citation.")