import csv
import uuid
from datetime import datetime
from pathlib import Path
from psychopy import gui


def generate_id():
    # Wygeneruj losowy 8-znakowy identyfikator uczestnika
    return str(uuid.uuid4())[:8].upper()


def get_info():
    # Wyświetl formularz z prośbą o podanie danych uczestnika
    subject_id = generate_id()
    dlg = gui.Dlg(title='Dane uczestnika')
    dlg.addText(f'ID: {subject_id}')           # pokaż wygenerowane ID (tylko do odczytu)
    dlg.addField('Wiek:')
    dlg.addField('Płeć:', choices=['Mężczyzna', 'Kobieta', 'Inna'])
    data = dlg.show()
    if dlg.OK:
        return {'id': subject_id, 'age': data[0], 'gender': data[1]}
    return None  # użytkownik zamknął okno bez potwierdzenia


def save_results(participant, trials, data_dir='data'):
    # Zapisz wszystkie próby do pliku CSV w folderze data/
    if not trials:
        return
    Path(data_dir).mkdir(exist_ok=True)  # stwórz folder jeśli nie istnieje
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    path = Path(data_dir) / f"{participant['id']}_{date_str}_trials.csv"
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=trials[0].keys())
        writer.writeheader()      # zapisz nagłówki kolumn
        writer.writerows(trials)  # zapisz dane wszystkich prób
