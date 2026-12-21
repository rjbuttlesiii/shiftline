# Shiftline

**Healthcare call routing simulator** · Python 3.10+ · SQLite · JavaScript

At 4:59 p.m., an urgent call goes to the clinic. At 5:00 p.m., it goes to the on-call provider. What happens if the first slot on the schedule is empty, or two providers share the same rank?

Shiftline lets you change the call time, inspect the active roster and see why the routing decision changed. It uses fictional contacts and policies. It never places calls or sends messages.

## Run locally

With Python 3.10 or newer installed, open a terminal in the project folder and run:

```shell
python app.py
```

On Windows, you can also double-click **Start.cmd**. If the browser doesn't open automatically, use the local address printed in the terminal. No third-party packages or accounts are required.

### Try the clinic presets

| Preset | Expected destination | Why |
| --- | --- | --- |
| Office open | Harbor office | Monday, January 4, 2027 at 4:59 p.m. is within office hours. |
| After hours | Dr. Vale | The same urgent call arrives at 5:00 p.m., when the office closes. |
| Next rotation | Dr. Reed | The call arrives one week later, after the roster changes. |
| Missing coverage | Supervisor review | Grove has no active shift on February 6 at 11:00 a.m. |

Save the first two calls to compare their summaries. Switch from **Weekend lab** to **Billing** to see how the questions change. Expand **Office information** to inspect the clinic details.

The five most recent saved decisions are visible in the session history. Browser tabs share one temporary database. Press Ctrl+C in the terminal to stop the server and clear the session. Use fictional data only.

## How on-call priority works

In my work with Amtelco, a gap in a numbered schedule could cause an escalation to skip people who were still available. I used that problem to design a smaller exercise for Shiftline. Given the active shifts at one point in time, which provider should the operator see?

Office, billing and records requests go to their department queues. Patient, lab and pharmacy calls go to the office during staffed hours. Outside those hours, nonurgent calls wait until the next business day. Urgent calls use the following rule.

**Find the smallest active priority number and count how many assignments share it.** The number must identify exactly one assignment before Shiftline recommends a contact.

| Active priorities | Decision | Reason |
| --- | --- | --- |
| 1, 2 | Select priority 1 | One assignment has the lowest number. |
| 2, 4 | Select priority 2 | A gap at rank 1 does not block coverage. |
| 2, 2, 4 | Supervisor review | Two assignments tie at the best available rank. |
| None | Supervisor review | The clinic has no active coverage. |

Both review paths leave the destination phone number blank. The final prompt tells the operator whether coverage is missing or assignments conflict. The roster labels ranks above 1 as **Backup**, even when one of those providers is the selected destination.

Each preview or save evaluates one simulated timestamp. Shifts include their start time and exclude their end time. Shiftline does not track unanswered attempts or automatically advance through an escalation chain.

## Code guide

- [clinic.html](clinic.html) builds the questions for each call type and displays the destination, roster and decision trace.
- [app.py](app.py) serves the local interface and recalculates the decision for previews and saves.
- [clinic.py](clinic.py) validates answers, checks office hours and resolves the active priority. Only a save writes a message summary.
- [schema.sql](schema.sql) defines the SQLite tables and loads fictional clinics, shifts, closures and IT coverage.

## Tests

Run the full suite from the project directory:

```shell
python -m unittest -v
```

The 16 tests cover [clinic routing](test_clinic.py) and the [IT lab](test_routing.py). To run just the three priority and coverage tests:

```shell
python -m unittest -v test_clinic.ClinicTests.test_missing_priority_one test_clinic.ClinicTests.test_conflicting_priorities test_clinic.ClinicTests.test_empty_schedule
```

| Test | What it verifies |
| --- | --- |
| `test_missing_priority_one` | A lone priority 2 provider supplies the expected phone number. |
| `test_conflicting_priorities` | Two overlapping priority 2 shifts produce supervisor review with a blank number. |
| `test_empty_schedule` | An empty roster produces supervisor review, a blank number and a missing-coverage explanation. |
| `test_exact_shift_change_on_closed_day` | At a weekend handoff, the selected provider changes from Dr. Vale at 7:59 a.m. to Dr. Reed at 8:00 a.m. |

**Why the conflict test uses different start times.** SQLite requires each combination of clinic, start time and priority to be unique. Two otherwise identical assignments starting at midnight failed during setup. Starting the second shift at 1:00 a.m. lets both records coexist and overlap at 11:00 a.m., so the test reaches the routing decision.

## Scope and authorship

I’m Robert Buttles. I based this educational simulation on my experience designing and testing Amtelco workflows. AI generated the initial demonstration code and tests. With AI guidance, I [changed the priority rule and added three regression tests](https://github.com/rjbuttlesiii/shiftline/commit/efa312aac85e8a3d4939ec1f092dbf2b39a7b326), corrected the overlapping-shift test data and ran the suite locally. The project contains no employer exports or patient records.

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
