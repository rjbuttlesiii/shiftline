"""Fictional IT support desk. All times are simulated local wall times."""
from datetime import datetime
from pathlib import Path
import sqlite3


def database():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
    return db


def route(db, site, topic, impact, date, time, save=False):
    if site not in ("Harbor", "Grove") or topic not in ("Access", "Network", "Billing"):
        raise ValueError("Choose a listed office and request.")
    if impact not in ("Individual", "Office"):
        raise ValueError("Choose a listed impact.")
    stamp = f"{date} {time}"
    moment = datetime.strptime(stamp, "%Y-%m-%d %H:%M")
    if moment.isoformat(" ", timespec="minutes") != stamp or moment.year != 2027:
        raise ValueError("Choose a date in 2027 and a valid time.")
    trace = []
    if topic == "Billing":
        trace.append(["Billing request", "Billing uses a dedicated queue at all hours."])
        target = "Billing queue"
        action = "Show the billing request form."
        impact = "N/A"
    else:
        holiday = db.execute("SELECT label FROM holidays WHERE day = ?", (date,)).fetchone()
        weekday = moment.weekday() < 5
        staffed = weekday and not holiday and 8 <= moment.hour < 17
        trace.append([topic + " support", site + " office · " + impact + " impact"])
        trace.append([holiday["label"] if holiday else moment.strftime("%A"),
                      "Holiday closure" if holiday else "Workday" if weekday else "Weekend closure"])
        trace.append(["Desk open" if staffed else "Desk closed",
                      time + " · Mon–Fri 08:00 to 17:00, excluding holidays"])
        if staffed:
            target = site + " service desk"
            action = "Show the live support transfer prompt."
        elif impact == "Individual":
            target = "Callback queue"
            action = "Offer a callback on the next staffed day."
        else:
            # January = 1; the two fictional teams alternate each month.
            slot = moment.month % 2
            row = db.execute(
                "SELECT team FROM coverage WHERE site=? AND topic=? AND slot=?",
                (site, topic, slot)
            ).fetchone()
            trace.append(["Office-wide issue", "Look up " + moment.strftime("%B") +
                          " coverage for " + site + " / " + topic + "."])
            if row:
                target = row["team"]
                trace.append(["Coverage found", "The monthly roster returned one team."])
                action = "Display the on-call handoff prompt."
            else:
                target = "Supervisor review"
                trace.append(["No coverage found", "Do not guess a destination."])
                action = "Show the missing coverage warning and request manual review."
    ident = None
    if save:
        with db:
            ident = db.execute(
                "INSERT INTO log(stamp,site,topic,impact,target) VALUES(?,?,?,?,?)",
                (stamp, site, topic, impact, target)
            ).lastrowid
    return dict(target=target, action=action, trace=trace, saved=ident,
                history=[dict(r) for r in db.execute("SELECT * FROM log ORDER BY id DESC LIMIT 5")])
