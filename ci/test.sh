#!/bin/bash
set -euo pipefail
mkdir -p reports
for project in pipes voyage start; do
    node --test --test-reporter=junit "work/$project/test.cjs" > "reports/$project.xml" || { cat "reports/$project.xml"; exit 1; }
done
for project in mars waid; do
    python -m pytest -q "work/$project/test_project.py" --junitxml="reports/$project.xml"
done
(cd work/hundredandfour && python -m unittest)
python -m pytest -q ci/test_browser.py --junitxml=reports/browser.xml
