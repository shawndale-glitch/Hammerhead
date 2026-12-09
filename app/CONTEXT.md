# app - the application under test

[paydesk.py](paydesk.py) is PayDesk, a fictional accounts-payable API with three releases built in (1.0.0, 1.1.0, 1.1.1). Release 1.1.0 ships a real defect for the pipeline to find. The execution stage starts it in-process; nothing else in the pipeline reads it.

To try it by hand: `python app/paydesk.py --release 1.1.0`, then `curl -X POST localhost:8765/api/invoices -d '{"amount": 6120}'`.
