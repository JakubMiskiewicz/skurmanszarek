from psychopy import visual, core, event
from pathlib import Path
import random
import yaml
from engine import logic, quit_program, wait_for_release

_dir = Path(__file__).parent

# Wczytaj konfigurację i tekst instrukcji
with open(_dir / 'config.yaml') as f:
    config = yaml.safe_load(f)
with open(_dir / 'instructions.txt') as f:
    instructions_text = f.read()


def wait_for_space(win):
    # Czekaj, aż uczestnik naciśnie spację; escape kończy program
    keys = event.waitKeys(keyList=['space', 'escape'])
    if 'escape' in keys:
        quit_program(win)


def instructions(win):
    # Wyświetl kolejne strony instrukcji; strony są oddzielone przez ---
    pages = instructions_text.split('---')

    stim = visual.TextStim(
        win, text='',
        color=config['display']['text_color'],
        height=config['display']['text_height'],
        wrapWidth=1.6, alignText='center', pos=(0, 0.1)
    )
    counter = visual.TextStim(
        win, text='', color='gray',
        height=config['display']['text_height'] * 0.7,
        pos=(0, -0.82)
    )

    win.mouseVisible = False
    for i, page in enumerate(pages):
        stim.text = page.strip()                  # tekst bieżącej strony
        counter.text = f'{i + 1} / {len(pages)}'  # numer strony / liczba stron
        event.clearEvents()                       # wyczyść wciśnięcia z poprzedniej strony
        stim.draw()
        counter.draw()
        win.flip()
        wait_for_space(win)


def break_screen(win):
    # Ekran przerwy między próbami; można pominąć spacją
    stim = visual.TextStim(
        win,
        text='Przerwa! Naciśnij spację, aby kontynuować.',
        color=config['display']['text_color'],
        height=config['display']['text_height'],
        wrapWidth=1.5,
    )
    win.mouseVisible = False
    clock = core.Clock()
    event.clearEvents()
    # Pętla trwa maksymalnie break_max sekund, spacja kończy ją wcześniej
    while clock.getTime() < config['timing']['break_max']:
        stim.draw()
        win.flip()
        keys = event.getKeys(keyList=['space', 'escape'])
        if 'escape' in keys:
            quit_program(win)
        if 'space' in keys:
            break


def recall_screen(win, mouse, displayed_letters, correct_ratio):
    # Ekran przypominania — uczestnik klika zapamiętane litery w kolejności
    pool         = config['letters']['pool']
    color_normal = config['display']['btn_color']
    color_chosen = config['display']['btn_selected']

    # Oblicz pozycje 12 przycisków w siatce: 3 rzędy po 4 kolumny
    positions = []
    for row in range(3):
        for col in range(4):
            x = -0.39 + col * 0.26   # pierwsza kolumna na -0.39, kolejne co 0.26 w prawo
            y = 0.31 - row * 0.21    # pierwszy rząd na 0.31, kolejne co 0.21 niżej
            positions.append((x, y))

    # Stwórz przycisk (prostokąt + napis) dla każdej litery z puli
    btn_rects  = []
    btn_labels = []
    for i in range(len(pool)):
        btn_rects.append(visual.Rect(win, width=0.22, height=0.17, pos=positions[i],
                                     fillColor=color_normal, lineColor='white'))
        btn_labels.append(visual.TextStim(win, text=pool[i], color='white',
                                          height=0.1, pos=positions[i], bold=True))

    # Pozostałe napisy i przyciski na ekranie
    title         = visual.TextStim(win, text='Wskaż zapamiętane litery w kolejności',
                                    color='white', height=0.07, pos=(0, 0.78))
    math_text     = visual.TextStim(win, text=f'Matematyka: {correct_ratio}%',
                                    color='lime', height=0.06, pos=(0.72, 0.92))
    selected_text = visual.TextStim(win, text='—', color='yellow', height=0.09,
                                    pos=(0, -0.38), bold=True)
    status        = visual.TextStim(win, text='', color='gray', height=0.06, pos=(0, -0.55))

    undo_rect     = visual.Rect(win, width=0.3,  height=0.12, pos=(-0.55, -0.78),
                                fillColor='brown', lineColor='white')
    undo_label    = visual.TextStim(win, text='Cofnij',    color='white', height=0.07, pos=(-0.55, -0.78))
    confirm_rect  = visual.Rect(win, width=0.35, height=0.12, pos=(0.55, -0.78),
                                fillColor='darkgreen', lineColor='white')
    confirm_label = visual.TextStim(win, text='Zatwierdź', color='white', height=0.07, pos=(0.55, -0.78))

    n = len(displayed_letters)   # tyle liter uczestnik ma wskazać
    selected = []                # litery wybrane przez uczestnika, w kolejności klikania
    win.mouseVisible = True
    mouse.setPos([0, 0])
    event.clearEvents()
    wait_for_release(mouse)      # zignoruj kliknięcie trzymane z poprzedniego ekranu

    while True:
        # --- KROK 1: narysuj cały ekran ---
        title.draw()
        math_text.draw()

        for i in range(len(pool)):
            # Wybrana litera ma inny kolor niż pozostałe
            if pool[i] in selected:
                btn_rects[i].fillColor = color_chosen
            else:
                btn_rects[i].fillColor = color_normal
            btn_rects[i].draw()
            btn_labels[i].draw()

        # Pokaż dotychczas wybrane litery pod siatką
        if selected:
            selected_text.text = '  →  '.join(selected)
        else:
            selected_text.text = '—'
        selected_text.draw()

        status.text = f'Wybrano: {len(selected)}/{n}'
        status.draw()

        undo_rect.draw()
        undo_label.draw()
        if selected:             # "Zatwierdź" pojawia się dopiero po wybraniu pierwszej litery
            confirm_rect.draw()
            confirm_label.draw()

        win.flip()

        # --- KROK 2: sprawdź, czy coś kliknięto ---
        if mouse.isPressedIn(undo_rect) and selected:
            selected.pop()               # usuń ostatnio wybraną literę
            wait_for_release(mouse)
        elif mouse.isPressedIn(confirm_rect) and selected:
            break                        # zatwierdź wybór i zakończ
        else:
            for i in range(len(pool)):
                if mouse.isPressedIn(btn_rects[i]):
                    # Dodaj literę, jeśli nie była jeszcze wybrana i jest miejsce
                    if pool[i] not in selected and len(selected) < n:
                        selected.append(pool[i])
                    wait_for_release(mouse)
                    break

        if 'escape' in event.getKeys(keyList=['escape']):
            quit_program(win)

    recalled = selected  # litery w kolejności wskazanej przez uczestnika

    # Policz, ile liter trafiło na właściwą pozycję
    correct_positions = 0
    for i in range(len(displayed_letters)):
        if i < len(recalled) and recalled[i] == displayed_letters[i]:
            correct_positions += 1
    memory_accuracy = round(correct_positions / len(displayed_letters) * 100, 1)

    return recalled, memory_accuracy


def training_complete_screen(win):
    # Ekran po zakończeniu treningu
    stim = visual.TextStim(
        win,
        text='Trening zakończony!\n\nWyniki treningu nie są wliczane do Twojego wyniku.\n\nNaciśnij SPACJĘ, aby rozpocząć właściwe badanie.',
        color=config['display']['text_color'],
        height=config['display']['text_height'],
        wrapWidth=1.6, alignText='center',
    )
    win.mouseVisible = False
    event.clearEvents()
    stim.draw()
    win.flip()
    wait_for_space(win)


def run_trial(win, mouse, trials, participant, trial_num, n, practice):
    # Jedna pełna próba: równania z literami → przypominanie → zapis wyniku → przerwa
    # Feedback po równaniach pokazujemy tylko w próbach treningowych
    math_pct, displayed_letters = logic(n, win, mouse, show_feedback=practice)
    recalled, memory_pct = recall_screen(win, mouse, displayed_letters, math_pct)
    trials.append({
        'id': participant['id'],          # identyfikator uczestnika
        'age': participant['age'],        # wiek
        'gender': participant['gender'],  # płeć
        'trial': trial_num,               # numer próby
        'practice': practice,             # czy to próba treningowa
        'n': n,                           # liczba liter w próbie
        'math_pct': math_pct,             # % poprawnych odpowiedzi matematycznych
        'memory_pct': memory_pct,         # % liter na właściwej pozycji
        'counted': math_pct >= config['scoring']['math_threshold'],  # czy próba jest zaliczona
        'displayed': ' '.join(displayed_letters),  # litery pokazane uczestnikowi
        'recalled': ' '.join(recalled),            # litery wskazane przez uczestnika
    })
    break_screen(win)


def training(win, mouse, trials, participant):
    # 3 próby treningowe z losową liczbą liter (3–7)
    for trial_num in range(1, 4):
        n = random.randint(3, 7)
        run_trial(win, mouse, trials, participant, trial_num, n, practice=True)
    training_complete_screen(win)


def main_program(win, mouse, trials, participant):
    # 15 prób właściwych: każdy rozmiar (3–7) pojawia się 3 razy, w losowej kolejności
    sizes = [3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7]
    random.shuffle(sizes)
    for trial_num, n in enumerate(sizes, start=1):
        run_trial(win, mouse, trials, participant, trial_num, n, practice=False)
