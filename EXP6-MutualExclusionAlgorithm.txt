# ricart_agrawala.py
import threading
import time
import random

N = 3  # Number of processes

class Process:
    def __init__(self, pid):
        self.pid = pid
        self.clock = 0
        self.requesting = False
        self.reply_count = 0
        self.request_timestamp = 0
        self.deferred = []          # Processes whose replies we deferred
        self.lock = threading.Lock()

    def request_cs(self):
        # Increment clock and mark as requesting
        with self.lock:
            self.clock += 1
            self.request_timestamp = self.clock
            self.requesting = True
            self.reply_count = 0

        print(f"Process {self.pid} requesting CS at timestamp {self.request_timestamp}")

        # Broadcast REQUEST to all other processes
        for p in processes:
            if p.pid != self.pid:
                p.receive_request(self.pid, self.request_timestamp)

        # Wait until all N-1 replies received
        while True:
            with self.lock:
                if self.reply_count >= N - 1:
                    break
            time.sleep(0.05)

        self.enter_cs()

    def receive_request(self, from_pid, timestamp):
        """
        KEY FIX: Core Ricart-Agrawala logic
        Reply immediately if:
          - We are NOT requesting CS, OR
          - We are requesting but their timestamp is smaller (they have priority)
          - Tie-break: smaller PID wins
        Otherwise DEFER the reply until we exit CS
        """
        with self.lock:
            # Update Lamport clock
            self.clock = max(self.clock, timestamp) + 1

            our_priority = (self.request_timestamp, self.pid)
            their_priority = (timestamp, from_pid)

            should_defer = (
                self.requesting and
                our_priority < their_priority  # We have higher priority
            )

        if should_defer:
            # Defer reply — add to queue, send after we exit CS
            with self.lock:
                self.deferred.append(from_pid)
            print(f"Process {self.pid} DEFERS reply to Process {from_pid} "
                  f"(our ts={self.request_timestamp} < their ts={timestamp})")
        else:
            # Reply immediately
            print(f"Process {self.pid} sends REPLY to Process {from_pid}")
            processes[from_pid - 1].receive_reply()

    def receive_reply(self):
        with self.lock:
            self.reply_count += 1

    def enter_cs(self):
        print(f"\n{'='*40}")
        print(f"Process {self.pid} ENTERING Critical Section")
        print(f"{'='*40}\n")
        time.sleep(1)  # Simulate work in CS
        self.exit_cs()

    def exit_cs(self):
        print(f"\n{'='*40}")
        print(f"Process {self.pid} EXITING Critical Section")
        print(f"{'='*40}\n")

        with self.lock:
            self.requesting = False
            deferred_copy = list(self.deferred)
            self.deferred.clear()

        # KEY FIX: Send all deferred replies now that we've exited CS
        for pid in deferred_copy:
            print(f"Process {self.pid} sends deferred REPLY to Process {pid}")
            processes[pid - 1].receive_reply()


# Create processes
processes = [Process(i + 1) for i in range(N)]

# Simulate all processes requesting CS with slight delay
threads = []
for p in processes:
    t = threading.Thread(target=p.request_cs)
    threads.append(t)
    t.start()
    time.sleep(random.uniform(0.1, 0.4))  # Stagger requests slightly

for t in threads:
    t.join()

print("All processes done. Mutual exclusion maintained.")