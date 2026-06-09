import csv
import uuid
from datetime import datetime
from pathlib import Path
from psychopy import gui


def generate_id():
    return str(uuid.uuid4())[:8].upper()


def get_info():
    subject_id = generate_id()
    dlg = gui.Dlg(title='Dane uczestnika')
    dlg.addText(f'ID: {subject_id}')
    dlg.addField('Wiek:')
    dlg.addField('Płeć:', choices=['Mężczyzna', 'Kobieta', 'Inna'])
    data = dlg.show()
    if dlg.OK:
        return {'id': subject_id, 'age': data[0], 'gender': data[1]}
    return None


def save_results(participant, trials, data_dir='data'):
    if not trials:
        return
    Path(data_dir).mkdir(exist_ok=True)
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    path = Path(data_dir) / f"{participant['id']}_{date_str}_trials.csv"
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=trials[0].keys())
        writer.writeheader()
        writer.writerows(trials)
