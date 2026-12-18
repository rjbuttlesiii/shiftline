# Shiftline

**An interactive healthcare call routing simulator** · Python 3.10+ · SQLite · JavaScript

A clinic closes at 5 p.m. An agent is taking an urgent call. Which number should appear, and what should the agent do if the schedule is ambiguous?

Shiftline shows the answer alongside the questions, office hours and shift assignments that produced it. All contacts and policies are fictional. The app makes no calls and sends no messages.

## Try it in one minute

Extract the project and double-click **Start.cmd** on Windows, or run `python app.py` in the project directory. Open the printed local address if the browser doesn't start automatically. No packages or accounts are needed.

| Select | Expected destination | What changed |
| --- | --- | --- |
| Office open | Harbor office | Monday, January 4 at 4:59 p.m. |
| After hours | Dr. Vale | Same call at 5:00 p.m. |
| Next rotation | Dr. Reed | Same weekday and time, one week later |
| Missing coverage | Supervisor review | Grove has no active primary for this date |

Save each simulated message to compare the last five decisions. Switch from **Weekend lab** to **Billing** to see the questions change. Open **Office information** to inspect clinic details. Stop the server with Ctrl+C to clear the session.

## Why the schedule stays in the background

In my Amtelco work, agents could look at a schedule, but the workflow usually supplied the number they needed. Shiftline recreates that interaction. The agent sees the destination first and can expand the underlying roster to verify it.

The demo checks department-specific queues first, then staffing hours, then urgency. Only urgent after-hours calls require a unique primary provider. A shift includes its starting minute and excludes its ending minute. If two primary assignments overlap, the app withholds the number. Backup contacts are shown for reference.

## How it works

1. [The form](clinic.html) rebuilds its questions when the call type changes.
2. [The local server](app.py) accepts a preview or save request. Both paths recalculate the decision.
3. [The rules](clinic.py) validate the answers against the selected call type and query [SQLite](schema.sql) for office details, closures and coverage.
4. The agent sees a prompt and a message preview. Only a save writes the summary to the session log.

Run `python -m unittest -v` from the project directory. [Clinic tests](test_clinic.py) check routing, form validation, coverage conflicts and saved history. [IT tests](test_routing.py) exercise the separate IT routing lab.

## Scope and authorship

This AI-assisted educational reconstruction draws on Robert Buttles’s professional experience designing and testing Amtelco workflows. AI generated the demonstration code and tests. The Python implementation, sample data and policies are specific to this project. No employer exports or real patient records are included.

The app is a local simulation for one user. Tabs share the same temporary database. Use fictional scenarios only.

## Optional IT routing lab

Select **IT routing lab** to explore a different rule set. The diagram and screenshot below refer to that lab.

![Decision diagram](workflow.png)

The first screen classifies a fictional IT request. Billing skips the impact question. For other requests a weekday desk opens at 08:00 and closes at 17:00 local time. January 1 and December 24 are the two simulated 2027 closures. The roster uses the month remainder after division by two to alternate teams. All times are local to the simulated office.

| Try this preset | Expected result | Reason |
|---|---|---|
| Before close | Harbor service desk | Monday at 16:59 |
| At closing | Beacon team | 17:00 is outside the staffed interval |
| Weekend | Beacon team | Saturday is unstaffed |
| Holiday | Beacon team | The closure overrides Friday hours |
| Next month | Summit team | February uses the even roster |
| Missing coverage | Supervisor review | Grove Access has no even-month assignment |

![Two saved IT calls one minute apart](preview.png)
