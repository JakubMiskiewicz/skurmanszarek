from psychopy import visual, event, core
from pathlib import Path
from participant_info import get_info, save_results
from UI import instructions, training, main_program
from datetime import datetime
import yaml

_dir = Path(__file__).parent

# Wczytaj ustawienia z pliku konfiguracyjnego
with open(_dir / 'config.yaml') as f:
    config = yaml.safe_load(f)

# Pobierz dane uczestnika zanim otworzymy okno (myszka musi być widoczna w formularzu)
participant = get_info()
participant['start_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # godzina rozpoczęcia
trials = []  # lista wyników wszystkich prób

# Otwórz okno eksperymentu
win = visual.Window(
    fullscr=config['display']['fullscreen'],
    color=config['display']['background'],
    units='norm',       # układ współrzędnych: -1 do 1
    allowGUI=False,     # wyłącz pasek menu (lepsza precyzja czasowa)
    waitBlanking=True,  # synchronizacja z odświeżaniem monitora
)
mouse = event.Mouse(win=win)

instructions(win)                              # wyświetl instrukcje
training(win, mouse, trials, participant)      # 3 próby treningowe
main_program(win, mouse, trials, participant)  # 15 prób właściwych

save_results(participant, trials, config['data']['dir'])  # zapisz wyniki do CSV

win.close()
core.quit()
