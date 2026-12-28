"""
scoring.py - Points and a rank for a solved case.

    start with                                  1000
    every try used (a wrong accusation)         -150
    every hint                                   -50
    every action over the case's par              -5
    (never below 0)

The par is how many actions a careful detective needs ("par_actions" in the
case file). Searching, following a lead, sorting the wall, asking a question,
tracing a route and accusing each count as one action.

    rank   S: 900 or more    A: 750 or more    B: 550 or more    C: the rest
"""

from dsa.array import Array

START_POINTS = 1000
TRY_PENALTY = 150
HINT_PENALTY = 50
ACTION_PENALTY = 5


class ScoreLine:
    """One line of the breakdown, e.g. "2 hints" and -100."""

    def __init__(self, label, points):
        self.label = label
        self.points = points


class Score:
    def __init__(self):
        self.points = 0
        self.rank = "C"
        self.lines = Array()        # ScoreLines, in the order they were added


def score_investigation(investigation):
    """Work out the Score for a solved investigation."""
    case = investigation.case
    score = Score()
    score.lines.append(ScoreLine("Case solved", START_POINTS))
    tries_used = case.tries_allowed() - investigation.tries_left()
    if tries_used > 0:
        score.lines.append(ScoreLine(plural(tries_used, "try", "tries") + " used",
                                     -TRY_PENALTY * tries_used))
    if investigation.hints_used > 0:
        score.lines.append(ScoreLine(plural(investigation.hints_used, "hint", "hints"),
                                     -HINT_PENALTY * investigation.hints_used))
    extra = investigation.actions - case.par_actions
    if extra > 0:
        score.lines.append(ScoreLine(f"{plural(extra, 'action', 'actions')} over par ({case.par_actions})",
                                     -ACTION_PENALTY * extra))
    total = 0
    for line in score.lines:
        total += line.points
    score.points = max(0, total)
    score.rank = rank_for(score.points)
    return score


def rank_for(points):
    if points >= 900:
        return "S"
    if points >= 750:
        return "A"
    if points >= 550:
        return "B"
    return "C"


def plural(count, one, many):
    if count == 1:
        return f"1 {one}"
    return f"{count} {many}"
