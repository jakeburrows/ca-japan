# Refresh the Japan MM/SMB forecast explorer

Do not use Snowflake. Read Salesforce in the browser.

## Sign in

1. Open https://meltwater.my.salesforce.com/ on the desktop Chrome that keeps this session (profile `/tmp/chrome-sf-profile` on the agent machine, remote debugging port 9222).
2. If the session is still valid, Salesforce Lightning opens. The CA Bookings report is https://meltwater.lightning.force.com/lightning/r/Report/00OPH00000BEWMg2AP/view
3. If it asks you to log in, click **Log in with Meltwater SSO**. The Microsoft account is `jake.burrows@meltwater.com`.
4. Approve the prompt in the **Microsoft Authenticator** app. Hand Jake the desktop for that step. Do not type a password or a one-time code.
5. The Chrome profile does not survive a new machine. When the session is gone, repeat the SSO and authenticator handoff.

## What to pull

Team owners: Yuji Sasaki, Younkyung Jeon, Norihide Kaseda, Gabriel Pradipta David Galvano, Ayumi Mantoku, Jake Burrows. Exclude renewal opportunities.

- Open Q4 2026: close date 1 Oct–31 Dec 2026, stages Qualified, Evaluate, and Commit. Value is `ACV__c`. Category is Forecast Category. Jake's director calls in `assess.py` stay as they are.
- Open Q1 2027: close date 1 Jan–31 Mar 2027, same stages.
- First demos: Salesforce report `00OPH00000BEWMg2AP` (CA Bookings), created date from 1 Sep through today, including inbound. The page hides inbound until the toggle is on.
- SQLs: opportunities whose qualified date (`Demo_Stage_Date__c`) is in that window, credited to the owner at qualification.
- Opportunities created since 1 Sep, current owner.
- Closed Won: only add a booked row when a new win appears. The 3 Dec read had no new win, so the booked list stayed at the 1 Dec quota-credit rows.

Rebuild with the scripts in the handoff (`sf_to_rows.py`, `refresh.py`, `q1.py`, `activity_from_tables.py`, `model.py`, `build_html.py`). Copy the full page to `pipeline-dashboard/index.html` with the Export CSV button and its click handler removed. Push to `main` so GitHub Pages republishes https://jakeburrows.github.io/ca-japan/
