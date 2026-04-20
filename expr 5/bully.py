# bully_algorithm.py

class Process:
    def __init__(self, pid):
        self.pid = pid
        self.alive = True

    def __str__(self):
        return f"Process {self.pid}"

# ── Setup ──────────────────────────────────────────────
# Create 5 processes with IDs 1–5
processes = [Process(i) for i in range(1, 6)]

# Initial coordinator is the one with highest PID
coordinator = max(processes, key=lambda p: p.pid)
print("=" * 40)
print(f"Initial Coordinator: {coordinator}")
print("=" * 40)

# ── Simulate coordinator failure ───────────────────────
coordinator.alive = False
print(f"\n{coordinator} has FAILED! Election needed.\n")

# ── Bully Election Algorithm ───────────────────────────
def bully_election(initiator):
    """
    Bully Algorithm steps:
    1. A process notices the coordinator is down and starts an election
    2. It sends ELECTION messages to all processes with higher PIDs
    3. If no response (no higher alive process) → it wins
    4. If a higher process responds with OK → that higher process takes over
    5. Winner sends COORDINATOR message to all processes
    """
    print(f"{initiator} initiates election")
    print("-" * 40)

    # Find all alive processes with higher PID
    higher = [p for p in processes if p.pid > initiator.pid and p.alive]

    if not higher:
        # No higher process alive — this process wins
        print(f"{initiator} finds no higher active process")
        print(f"✓ {initiator} declares itself the new Coordinator!")
        # Announce to all alive processes
        print(f"\n{initiator} sends COORDINATOR message to all alive processes:")
        for p in processes:
            if p.alive and p != initiator:
                print(f"  → Notifies {p}")
        return initiator

    # Send ELECTION messages to all higher processes
    print(f"{initiator} sends ELECTION message to:")
    for p in higher:
        print(f"  → {p} (alive: {p.alive})")

    # Higher processes respond with OK and start their own elections
    print(f"\nHigher processes respond with OK to {initiator}")
    print(f"{initiator} steps down.\n")

    # The highest alive process among them takes over
    next_candidate = max(higher, key=lambda p: p.pid)
    return bully_election(next_candidate)

# ── Find who notices the failure and starts election ───
# In practice, any alive process can start — we pick the lowest alive one
alive_processes = [p for p in processes if p.alive]
initiator = min(alive_processes, key=lambda p: p.pid)
print(f"{initiator} detects coordinator failure, starting election...\n")

new_coordinator = bully_election(initiator)

print("=" * 40)
print(f"Final Coordinator: {new_coordinator}")
print("=" * 40)

# ── Show final state ───────────────────────────────────
print("\nFinal Process Status:")
for p in processes:
    status = "FAILED" if not p.alive else ("COORDINATOR" if p == new_coordinator else "alive")
    print(f"  {p} → {status}")