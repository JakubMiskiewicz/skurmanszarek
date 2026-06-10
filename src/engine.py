from psychopy import visual, event, core
from pathlib import Path
import random
import yaml

_dir = Path(__file__).parent

# Wczytaj ustawienia z pliku konfiguracyjnego
with open(_dir / 'config.yaml') as f:
    config = yaml.safe_load(f)

# Pobierz wartości z konfiguracji do zmiennych
LETTERS           = config['letters']['pool']
letter_max        = config['timing']['letter_max']
equation_max      = config['timing']['equation_max']
feedback_duration = config['timing']['feedback_duration']
blank_min         = config['timing']['blank_min']
blank_max         = config['timing']['blank_max']
equations         = config['equations']
text_color        = config['display']['text_color']
btn_color         = config['display']['btn_color']


def quit_program(win):
    # Zamknij okno i zakończ program
    win.close()
    core.quit()


def wait_for_release(mouse):
    # Czekaj, aż przycisk myszy zostanie puszczony.
    # Dzięki temu jedno kliknięcie nie zostanie policzone kilka razy.
    while mouse.getPressed()[0]:
        core.wait(0.01)


def draw_letter(letter_stim, letter, win, max_time):
    # Wyświetl literę — uczestnik może nacisnąć spację, aby przejść dalej
    win.mouseVisible = False
    letter_stim.text = letter
    event.clearEvents()  # wyczyść wciśnięcia klawiszy z poprzedniego ekranu
    clock = core.Clock()
    while clock.getTime() < max_time:
        letter_stim.draw()
        win.flip()
        keys = event.getKeys(keyList=['space', 'escape'])
        if 'escape' in keys:
            quit_program(win)
        if 'space' in keys:
            break


def draw_equation(eq_stim, btn_true_rect, btn_true_label,
                  btn_false_rect, btn_false_label,
                  equation, win, mouse, max_time):
    # Wyświetl równanie i przyciski PRAWDA/FAŁSZ, czekaj na kliknięcie
    win.mouseVisible = True
    mouse.setPos([0, 0])      # ustaw kursor na środku ekranu
    eq_stim.text = equation
    event.clearEvents()
    wait_for_release(mouse)   # zignoruj kliknięcie trzymane z poprzedniego ekranu
    clock = core.Clock()
    response = None

    while clock.getTime() < max_time:
        eq_stim.draw()
        btn_true_rect.draw()
        btn_true_label.draw()
        btn_false_rect.draw()
        btn_false_label.draw()
        win.flip()

        if mouse.isPressedIn(btn_true_rect):
            response = True    # kliknięto PRAWDA
            break
        if mouse.isPressedIn(btn_false_rect):
            response = False   # kliknięto FAŁSZ
            break

        if 'escape' in event.getKeys(keyList=['escape']):
            quit_program(win)

    return response


def draw_feedback(feedback_stim, correct, win):
    # Pokaż krótką informację, czy odpowiedź na równanie była poprawna
    if correct:
        feedback_stim.text  = 'Poprawnie!'
        feedback_stim.color = 'lime'
    else:
        feedback_stim.text  = 'Błąd!'
        feedback_stim.color = 'red'
    clock = core.Clock()
    while clock.getTime() < feedback_duration:
        feedback_stim.draw()
        win.flip()


def logic(n, win, mouse, show_feedback):
    # Stwórz wszystkie obiekty graficzne raz, przed pętlą (dla wydajności)
    letter_stim     = visual.TextStim(win, text='', color=text_color, height=0.4)
    eq_stim         = visual.TextStim(win, text='', color=text_color, height=0.12, pos=(0, 0.2))
    feedback_stim   = visual.TextStim(win, text='', color='white', height=0.15)
    btn_true_rect   = visual.Rect(win, width=0.35, height=0.15, pos=(-0.35, -0.5),
                                  fillColor=btn_color, lineColor=text_color)
    btn_true_label  = visual.TextStim(win, text='PRAWDA', color=text_color, height=0.08, pos=(-0.35, -0.5))
    btn_false_rect  = visual.Rect(win, width=0.35, height=0.15, pos=(0.35, -0.5),
                                  fillColor=btn_color, lineColor=text_color)
    btn_false_label = visual.TextStim(win, text='FAŁSZ', color=text_color, height=0.08, pos=(0.35, -0.5))

    correct = 0
    displayed_letters = random.sample(LETTERS, n)  # losuj n różnych liter

    for letter in displayed_letters:
        eq_text = random.choice(list(equations.keys()))  # losuj treść równania
        eq_correct = equations[eq_text]                  # odczytaj, czy równanie jest prawdziwe

        # Kolejność bodźców zgodna ze standardem OSPAN: równanie → litera
        response = draw_equation(
            eq_stim, btn_true_rect, btn_true_label,
            btn_false_rect, btn_false_label,
            eq_text, win, mouse, max_time=equation_max
        )

        # Informacja zwrotna tylko w treningu — w badaniu właściwym
        # rozpraszałaby zapamiętywanie liter (zgodnie ze standardem OSPAN)
        if show_feedback:
            draw_feedback(feedback_stim, response == eq_correct, win)

        win.flip()
        core.wait(random.uniform(blank_min, blank_max))  # krótki pusty ekran

        draw_letter(letter_stim, letter, win, max_time=letter_max)

        win.flip()
        core.wait(random.uniform(blank_min, blank_max))  # krótki pusty ekran

        if response == eq_correct:
            correct += 1

    correct_ratio = round(correct / n * 100, 1)  # procent poprawnych odpowiedzi matematycznych
    return correct_ratio, displayed_letters
