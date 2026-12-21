"""Fictional office policies. Only preset answers are accepted."""
from datetime import datetime

QUESTIONS = {
    'Patient': {'Caller': ['Patient', 'Caregiver'], 'Reason': ['Follow-up', 'Appointment']},
    'Lab': {'Report': ['Final result', 'Corrected result'], 'Source': ['Lab A', 'Lab B']},
    'Pharmacy': {'Request': ['Refill', 'Clarification']},
    'Office': {'Department': ['Scheduling', 'Administration']},
    'Billing': {'Inquiry': ['Statement', 'Payment']},
    'Records': {'Document': ['Referral', 'Record copy']},
}
for topic in ('Patient','Lab','Pharmacy'):
    QUESTIONS[topic]['Urgent'] = ['Yes','No']


def evaluate(db, data, save=False):
    site, topic, stamp, answers = (data[k] for k in ('site','topic','stamp','answers'))
    office = db.execute('SELECT * FROM clinics WHERE name=?',(site,)).fetchone()
    moment = datetime.strptime(stamp,'%Y-%m-%d %H:%M')
    if not office or moment.year != 2027 or stamp != moment.isoformat(' ',timespec='minutes'):
        raise ValueError
    fields = QUESTIONS[topic]
    if not isinstance(answers,dict) or answers.keys()!=fields.keys() or any(
            answers[k] not in choices for k,choices in fields.items()):
        raise ValueError
    holiday = db.execute('SELECT label FROM holidays WHERE day=?',(stamp[:10],)).fetchone()
    staffed = not holiday and moment.weekday()<5 and 8<=moment.hour<17
    period = holiday[0] if holiday else ('Weekend' if moment.weekday()>4 else
                                       'Office hours' if staffed else 'After hours')
    roster = [dict(r) for r in db.execute(
        'SELECT * FROM shifts WHERE clinic=? AND start<=? AND stop>? ORDER BY priority',
        (site,stamp,stamp))]
    dial = ''
    trace = [f'{site} · {moment:%A %H:%M} · {period}']
    if 'Urgent' not in fields:
        target = topic+' queue'
        prompt = 'Confirm the department and record the request.'
    elif staffed:
        target = site+' office'
        dial = office['phone']
        prompt = 'Let the caller know you will connect them with the office.'
    elif answers['Urgent']=='No':
        target = 'Next business day'
        prompt = 'Explain that the office will review the message on its next business day.'
    else:
        lowest_priority = min((r['priority'] for r in roster), default=None)
        primary = [r for r in roster if r['priority']==lowest_priority]
        trace.append(f"Urgent · {len(primary)} active primary assignments")
        if len(primary)==1:
            target, dial = primary[0]['provider'], primary[0]['phone']
            prompt = 'Advise the caller that the message will go to the on-call provider.'
        elif len(primary)==0:
            target = 'Supervisor review'
            prompt = 'Verify missing coverage with a supervisor before proceeding with caller.'
        else:
            target = 'Supervisor review'
            prompt = 'Conflicting on-call assignments detected. Contact a supervisor to correct the schedule.'
    trace.append(prompt)
    summary = ' · '.join([stamp,site,topic]+[f'{k} — {answers[k]}' for k in fields])
    summary += ' → '+target+(' · '+dial if dial else '')
    with db:
        saved = db.execute('INSERT INTO messages(summary) VALUES(?)',(summary,)).lastrowid if save else None
    history = [r[0] for r in db.execute('SELECT summary FROM messages ORDER BY id DESC LIMIT 5')]
    return dict(target=target,dial=dial,trace=trace,summary=summary,office=dict(office),
                roster=roster,saved=saved,history=history)
