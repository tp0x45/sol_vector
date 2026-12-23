# missions.py

CAMPAIGN_MISSIONS = [
    {
        "id": "ACT1_CERES",
        "act": "ACT I",
        "kind": "combat",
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
        "kind": "combat",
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
        "kind": "combat",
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
        "kind": "combat",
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
        "kind": "combat",
        "title": "JOVIAN ICE BREAKTHROUGH",
        "sector": "EUROPA",
        "kills_required": 4,
        "reward": 2200,
        "briefing": [
            "The Belt Syndicate is choking off the outer Jovian ice stations.",
            "Burn through GANYMEDE to EUROPA, destroy 4 elite hostiles, and",
            "reopen the outer Solar System transit network.",
        ],
        "debriefing": "Jovian lanes are free! You are commended as an Ace of the Sol Vector.",
        "comms_enter": "EUROPA HUB: Syndicate wing closing fast—all hands to stations!",
        "comms_complete": "EUROPA HUB: Sky is clear! Sol System transit lanes are open!",
    },
]

MISSIONS_BY_ID = {m["id"]: m for m in CAMPAIGN_MISSIONS}


def build_side_contract(sector_id: str, seed: int = 0) -> dict:
    """Build a repeatable local side contract (Escort Freighter or Gunship Bounty)."""
    if seed % 2 == 0:
        return {
            "id": f"SIDE_ESCORT_{sector_id}_{seed}",
            "act": "CONTRACT",
            "kind": "escort",
            "title": f"{sector_id} CONVOY ESCORT",
            "sector": sector_id,
            "kills_required": 1,
            "reward": 750,
            "briefing": [
                f"A loaded Cargo Hauler is departing {sector_id} station for the transit gate.",
                "Launch and escort the freighter until it reaches the gate safely.",
                "Protect it from Syndicate raiders along the corridor!",
            ],
            "debriefing": "Convoy reached the transit beacon intact. Shipping guild thanks you.",
            "comms_enter": "CONVOY-1: Escort confirmed. Burning for the transit gate—stay close!",
            "comms_complete": "CONVOY-1: Entering transit gate now! Dock at hub to collect payout.",
            "comms_failed": "CONVOY-1: Hull breach! Cargo lost—escort contract failed.",
        }
    return {
        "id": f"SIDE_BOUNTY_{sector_id}_{seed}",
        "act": "BOUNTY",
        "kind": "bounty",
        "title": f"{sector_id} GUNSHIP INTERCEPT",
        "sector": sector_id,
        "kills_required": 2,
        "reward": 950,
        "briefing": [
            f"Syndicate heavy gunships have been spotted raiding lanes near {sector_id}.",
            "Launch into orbit, eliminate 2 hostile vessels (including a Gunship),",
            "and dock at any station to collect the Directorate bounty.",
        ],
        "debriefing": "Heavy hostile threat neutralized. Bounty credited.",
        "comms_enter": "SECTOR CONTROL: Heavy gunship signature detected on long-range scan.",
        "comms_complete": "SECTOR CONTROL: Targets confirmed destroyed. Return to dock for payout.",
    }


class MissionManager:
    def __init__(self):
        self.active_mission: dict | None = None
        self.progress: int = 0
        self.failed: bool = False
        self.completed_ids: list[str] = []
        self.side_completed_count: int = 0

    def get_active_mission(self) -> dict | None:
        return self.active_mission

    def get_next_available_mission(self) -> dict | None:
        for m in CAMPAIGN_MISSIONS:
            if m["id"] not in self.completed_ids:
                return m
        return None

    def get_local_side_contract(self, sector_id: str) -> dict:
        return build_side_contract(sector_id, seed=self.side_completed_count)

    def is_active_complete(self) -> bool:
        m = self.active_mission
        if not m or self.failed:
            return False
        return self.progress >= m["kills_required"]

    def accept_next_mission(self) -> tuple[bool, str]:
        if self.active_mission is not None:
            return False, "ACTIVE CONTRACT ALREADY IN PROGRESS"
        nxt = self.get_next_available_mission()
        if nxt is None:
            return False, "ALL CAMPAIGN OPERATIONS COMPLETED"
        self.active_mission = dict(nxt)
        self.progress = 0
        self.failed = False
        return True, f"CAMPAIGN ACCEPTED: {nxt['title']} ({nxt['sector']})"

    def accept_side_contract(self, sector_id: str) -> tuple[bool, str]:
        if self.active_mission is not None:
            return False, "ACTIVE CONTRACT ALREADY IN PROGRESS"
        c = self.get_local_side_contract(sector_id)
        self.active_mission = c
        self.progress = 0
        self.failed = False
        return True, f"SIDE CONTRACT ACCEPTED: {c['title']}"

    def abort_active_mission(self) -> tuple[bool, str]:
        if self.active_mission is None:
            return False, "NO ACTIVE CONTRACT TO ABORT"
        self.active_mission = None
        self.progress = 0
        self.failed = False
        return True, "CONTRACT ABORTED"

    def record_kill(self, sector_id: str) -> tuple[bool, str | None]:
        """Record an enemy kill in sector_id. Returns (just_completed, comms_msg)."""
        m = self.active_mission
        if not m or self.failed or m["sector"] != sector_id or m.get("kind") == "escort":
            return False, None
        was_complete = self.progress >= m["kills_required"]
        self.progress = min(m["kills_required"], self.progress + 1)
        if not was_complete and self.progress >= m["kills_required"]:
            return True, m["comms_complete"]
        return False, None

    def complete_escort(self) -> tuple[bool, str | None]:
        m = self.active_mission
        if not m or self.failed or m.get("kind") != "escort":
            return False, None
        if self.progress < m["kills_required"]:
            self.progress = m["kills_required"]
            return True, m["comms_complete"]
        return False, None

    def fail_escort(self) -> tuple[bool, str | None]:
        m = self.active_mission
        if not m or self.failed or m.get("kind") != "escort":
            return False, None
        self.failed = True
        return True, m.get("comms_failed", "ESCORT FAILED")

    def claim_reward(self, player) -> tuple[bool, str]:
        m = self.active_mission
        if not m:
            return False, "NO ACTIVE CONTRACT"
        if self.failed:
            self.active_mission = None
            self.progress = 0
            self.failed = False
            return True, "FAILED CONTRACT CLEARED FROM LOG"
        if self.progress < m["kills_required"]:
            return False, f"OBJECTIVE INCOMPLETE ({self.progress}/{m['kills_required']} IN {m['sector']})"
        player.credits += m["reward"]
        if m["id"] in MISSIONS_BY_ID:
            if m["id"] not in self.completed_ids:
                self.completed_ids.append(m["id"])
        else:
            self.side_completed_count += 1
        self.active_mission = None
        self.progress = 0
        self.failed = False
        return True, f"CONTRACT COMPLETE (+{m['reward']} CR): {m['debriefing']}"

    def to_dict(self) -> dict:
        return {
            "active_mission": self.active_mission,
            "active_mission_id": self.active_mission["id"] if self.active_mission else None,
            "progress": int(self.progress),
            "failed": bool(self.failed),
            "completed_ids": list(self.completed_ids),
            "side_completed_count": int(self.side_completed_count),
        }

    def load_from_dict(self, raw: dict | None):
        self.active_mission = None
        self.progress = 0
        self.failed = False
        self.completed_ids = []
        self.side_completed_count = 0
        if not isinstance(raw, dict):
            return
        completed = raw.get("completed_ids", [])
        if isinstance(completed, list):
            self.completed_ids = [cid for cid in completed if cid in MISSIONS_BY_ID]
        sc = raw.get("side_completed_count", 0)
        if isinstance(sc, int) and sc >= 0:
            self.side_completed_count = sc

        active_obj = raw.get("active_mission")
        active_id = raw.get("active_mission_id")
        if isinstance(active_obj, dict) and "id" in active_obj and "kills_required" in active_obj:
            if active_obj["id"] not in self.completed_ids:
                self.active_mission = dict(active_obj)
        elif active_id in MISSIONS_BY_ID and active_id not in self.completed_ids:
            self.active_mission = dict(MISSIONS_BY_ID[active_id])

        if self.active_mission is not None:
            req = self.active_mission["kills_required"]
            prog = raw.get("progress", 0)
            self.progress = max(0, min(req, int(prog))) if isinstance(prog, (int, float)) else 0
            self.failed = bool(raw.get("failed", False))
