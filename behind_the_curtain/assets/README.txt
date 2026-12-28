Images the game looks for (PNG). Any missing image is replaced by a plain
placeholder, so the game always runs.

backgrounds/main_menu.png     1280 x 720   detective desk, lamp and evidence board
backgrounds/case_select.png   1280 x 720   office with a desk for the case folders
backgrounds/desk.png          1280 x 720   dark wood desk behind the other screens
backgrounds/evidence_board.png 1280 x 720  cork board on the left (about 860 x 672),
                                           dark wall on the right for the side panel

Sounds (sounds/), made for this game. The game is silent without them:
sounds/click.wav  clue.wav  hint.wav  wrong.wav  solved.wav  paper.wav
sounds/music.ogg              the quiet background loop

Optional, named in the case files (cases/*.json):
suspects/<name>.png           portrait, about 180 x 220 (e.g. suspects/clara_voss.png)
evidence/<name>.png           clue photo, about 552 x 250 (e.g. evidence/empty_case.png)
Without them, suspects get a silhouette with their initials and clues get a
simple drawing for their kind (photo, map, document, record). Witness
photos use the same suspects/ folder.
