import json
import os
import re

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT_DIR, 'universities', 'stellenbosch', 'data.json')

def fix_data():
    with open(DATA_PATH, 'r') as f:
        data = json.load(f)

    for faculty, courses in data.items():
        for course in courses:
            reqs = course.get('required_subjects', [])
            for i, req in enumerate(reqs):
                if req.get('level') == "" and req.get('percentage') == "":
                    # Check if there is a percentage embedded in the subject itself
                    subj = req.get('subject', '')
                    m = re.search(r'(\d+)%', subj)
                    if m:
                        req['percentage'] = m.group(1)

    with open(DATA_PATH, 'w') as f:
        json.dump(data, f, indent=4)

if __name__ == '__main__':
    fix_data()
