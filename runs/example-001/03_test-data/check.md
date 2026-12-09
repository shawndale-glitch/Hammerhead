fail: 3 sensitive matches in test data
by: _tools/sensitive_scan.py, 2026-12-09

Fix the data, not the rules, and run the scan again. Values are masked.

- `data.yaml` line 6: supplier name `Ac*****************` doesn't start with Demo Supplier
- `data.yaml` line 7: email `fa*****************************`
- `data.yaml` line 7: phone `+3*************`
