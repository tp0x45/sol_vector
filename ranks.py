# ranks.py

PILOT_RANKS = [
    (0,   "CADET"),
    (40,  "ENSIGN"),
    (110, "LIEUTENANT"),
    (220, "COMMANDER"),
    (360, "CAPTAIN"),
    (520, "SOL VECTOR ACE"),
]


def compute_pilot_score(
    kills: int = 0,
    trades_completed: int = 0,
    campaign_completed: int = 0,
    side_completed: int = 0,
) -> int:
    return (
        max(0, int(kills)) * 10
        + max(0, int(trades_completed)) * 5
        + max(0, int(campaign_completed)) * 50
        + max(0, int(side_completed)) * 25
    )


def compute_pilot_rank(
    kills: int = 0,
    trades_completed: int = 0,
    campaign_completed: int = 0,
    side_completed: int = 0,
) -> dict:
    score = compute_pilot_score(kills, trades_completed, campaign_completed, side_completed)
    rank_name = PILOT_RANKS[0][1]
    next_rank = None
    next_threshold = None

    for idx, (thresh, name) in enumerate(PILOT_RANKS):
        if score >= thresh:
            rank_name = name
            if idx + 1 < len(PILOT_RANKS):
                next_threshold, next_rank = PILOT_RANKS[idx + 1]
            else:
                next_threshold, next_rank = None, None

    # Completing all 5 campaign operations with >= 150 score also awards Sol Vector Ace
    if campaign_completed >= 5 and score >= 150:
        rank_name = PILOT_RANKS[-1][1]
        next_rank = None
        next_threshold = None

    return {
        "rank": rank_name,
        "score": score,
        "next_rank": next_rank,
        "next_threshold": next_threshold,
    }
