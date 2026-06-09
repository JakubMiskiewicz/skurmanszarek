from psychopy import visual, event, core, logging
from pathlib import Path
from participiant_info import get_info, save_results
from UI import instructions, training, main_program
import yaml

_dir = Path(__file__).parent
with open(_dir / 'config.yaml') as f:
    config = yaml.safe_load(f)

participant = get_info()
trials = []

win = visual.Window(
    fullscr=config['display']['fullscreen'],
    color=config['display']['background'],
    units='norm',
    allowGUI=False,
    waitBlanking=True,
)
mouse = event.Mouse(win=win)
instructions(win)
training(win, mouse, trials, participant)
main_program(win, mouse, trials, participant)

save_results(participant, trials, config['data']['dir'])

win.close()
core.quit()
