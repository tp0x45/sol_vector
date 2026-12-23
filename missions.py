# missions.py

CAMPAIGN_MISSIONS = [
    {
        "id": "ACT1_CERES",
        "act": "ACT I",
        "title": "BELT PERIMETER SWEEP",
        "sector": "CERES",
        "kills_required": 2,
        "reward": 500,
        "briefing": [
            "Rogue Belt raiders are probing Ceres Orbital Hub's approach lanes.",
            "Launch into Ceres orbit, eliminate 2 raiders, and dock at any",
            "station to claim your bounty and unlock deep-belt contracts.",
        ],
        "debriefing": "Ceres approach lanes secured. Telemetry points toward Vesta.",
        "comms_enter": "CERES CONTROL: Hostile contacts on perimeter. Cleared to engage.",
        "comms_complete": "CERES CONTROL: Perimeter clear. Dock at any hub to collect payout.",
    },
    {
        "id": "ACT1_VESTA",
        "act": "ACT I",
        "title": "VESTA REFINERY BLOCKADE",
        "sector": "VESTA",
        "kills_required": 3,
        "reward": 850,
        "briefing": [
            "Syndicate raiders have blockaded the reaction-mass refineries at Vesta.",
            "Transit to VESTA via the orbital gate, destroy 3 raiders,",
            "and restore water-ice shipments to the inner belt.",
        ],
        "debriefing": "Vesta refinery lane reopened. Intercepted encrypted beacon logs.",
        "comms_enter": "VESTA DISPATCH: Raiders holding the refinery spur—we need cover!",
        "comms_complete": "VESTA DISPATCH: Blockade broken! Dock to claim your contract.",
    },
    {
        "id": "ACT2_EROS",
        "act": "ACT II",
        "title": "AMBUSH IN EROS LABYRINTH",
        "sector": "EROS",
        "kills_required": 3,
        "reward": 1100,
        "briefing": [
            "Decrypted logs reveal a raider staging nest inside the Eros asteroid field.",
            "Transit to EROS, neutralize 3 syndicate interceptors, and recover",
            "their transponder codes before they scatter.",
        ],
        "debriefing": "Transponder codes recovered—funding traces back to Mars orbit.",
        "comms_enter": "RAIDER-LEAD: Unmarked corvette in the rocks! Box them in!",
        "comms_complete": "TAC-NET: Transponder burst captured. Return to dock for debrief.",
    },
    {
        "id": "ACT3_MARS",
        "act": "ACT III",
        "title": "RED ORBIT INTERCEPT",
        "sector": "MARS",
        "kills_required": 3,
        "reward": 1400,
        "briefing": [
            "Mercenary wings operating out of Mars orbit are silencing whistleblowers.",
            "Transit to MARS, defeat 3 hostile craft, and deliver the Eros",
            "transponder dossier to the Solar Directorate relay.",
        ],
        "debriefing": "Dossier verified. The syndicate flagship is massing near Jupiter.",
        "comms_enter": "MARS RELAY: Incoming hostile wing—defend the orbital corridor!",
        "comms_complete": "MARS RELAY: Dossier uploaded. Proceed to dock for final orders.",
    },
    {
        "id": "ACT4_EUROPA",
        "act": "ACT IV",
        "title": "JOVIAN ICE BREAKTHROUGH",
        "sector": "EUROPA",
        "kills_required": 4,
        "reward": 2200,
        "briefing": [
            "The Belt Syndicate is choking off the outer Jovian ice stations.",
            "Burn through GANYMEDE to EUROPA, destroy 4 elite raiders, and",
            "reopen the outer Solar System transit network.",
        ],
        "debriefing": "Jovian lanes are free! You are commended as an Ace of the Sol Vector.",
        "comms_enter": "EUROPA HUB: Syndicate wing closing fast—all hands to stations!",
        "comms_complete": "EUROPA HUB: Sky is clear! Sol System transit lanes are open!",
    },
]

MISSIONS_BY_ID = {m["id"]: m for m in CAMPAIGN_MISSIONS}


class MissionManager:
    def __init__(self):
        self.active_mission_id: str | None = None
        self.progress: int = 0
        self.completed_ids: list[str] = []

    def get_active_mission(self) -> dict | None:
        if not self.active_mission_id:
            return None
        return MISSIONS_BY_ID.get(self.active_mission_id)

    def get_next_available_mission(self) -> dict | None:
        for m in CAMPAIGN_MISSIONS:
            if m["id"] not in self.completed_ids:
                return m
        return None

    def is_active_complete(self) -> bool:
        m = self.get_active_mission()
        if not m:
            return False
        return self.progress >= m["kills_required"]

    def accept_next_mission(self) -> tuple[bool, str]:
        if self.active_mission_id is not None:
            return False, "ACTIVE CONTRACT ALREADY IN PROGRESS"
        nxt = self.get_next_available_mission()
        if nxt is None:
            return False, "ALL CAMPAIGN OPERATIONS COMPLETED"
        self.active_mission_id = nxt["id"]
        self.progress = 0
        return True, f"CONTRACT ACCEPTED: {nxt['title']} ({nxt['sector']})"

    def abort_active_mission(self) -> tuple[bool, str]:
        if self.active_mission_id is None:
            return False, "NO ACTIVE CONTRACT TO ABORT"
        self.active_mission_id = None
        self.progress = 0
        return True, "CONTRACT ABORTED"

    def record_kill(self, sector_id: str) -> tuple[bool, str | None]:
        """Record an enemy kill in sector_id. Returns (just_completed, comms_msg)."""
        m = self.get_active_mission()
        if not m or m["sector"] != sector_id:
            return False, None
        was_complete = self.progress >= m["kills_required"]
        self.progress = min(m["kills_required"], self.progress + 1)
        if not was_complete and self.progress >= m["kills_required"]:
            return True, m["comms_complete"]
        return False, None

    def claim_reward(self, player) -> tuple[bool, str]:
        m = self.get_active_mission()
        if not m:
            return False, "NO ACTIVE CONTRACT"
        if self.progress < m["kills_required"]:
            return False, f"OBJECTIVE INCOMPLETE ({self.progress}/{m['kills_required']} KILLS IN {m['sector']})"
        player.credits += m["reward"]
        if m["id"] not in self.completed_ids:
            self.completed_ids.append(m["id"])
        self.active_mission_id = None
        self.progress = 0
        return True, f"CONTRACT COMPLETE (+{m['reward']} CR): {m['debriefing']}"

    def to_dict(self) -> dict:
        return {
            "active_mission_id": self.active_mission_id,
            "progress": int(self.progress),
            "completed_ids": list(self.completed_ids),
        }

    def load_from_dict(self, raw: dict | None):
        self.active_mission_id = None
        self.progress = 0
        self.completed_ids = []
        if not isinstance(raw, dict):
            return
        completed = raw.get("completed_ids", [])
        if isinstance(completed, list):
            self.completed_ids = [cid for cid in completed if cid in MISSIONS_BY_ID]
        active_id = raw.get("active_mission_id")
        if active_id in MISSIONS_BY_ID and active_id not in self.completed_ids:
            self.active_mission_id = active_id
            req = MISSIONS_BY_ID[active_id]["kills_required"]
            prog = raw.get("progress", 0)
            self.progress = max(0, min(req, int(prog))) if isinstance(prog, (int, float)) else 0
