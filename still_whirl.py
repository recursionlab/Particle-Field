import time
from queue import Queue
from threading import Thread

import torch
from src.topology.shield import KTheoryShield


class AsyncStillWhirlDaemon:
    """Decouples structural grounding (L2 resets) from the primary inference thread."""

    def __init__(self, governor, shield: KTheoryShield):
        self.governor = governor
        self.shield = shield
        self.input_queue = Queue()
        self.running = True
        self.worker_thread = Thread(target=self._process_loop, daemon=True)
        self.worker_thread.start()

    def _process_loop(self):
        while self.running:
            if not self.input_queue.empty():
                weights, tau = self.input_queue.get()
                sig_before = self.shield.get_signature(weights)

                if tau > self.governor.limit:
                    # Async grounding
                    self.governor.ground_state(weights)
                    sig_after = self.shield.get_signature(weights)

                    if not self.shield.protects(sig_before, sig_after):
                        pass
            time.sleep(0.01)

    def submit(self, weights: torch.Tensor, tau: float):
        """Submits a state and torsion value for background audit."""
        self.input_queue.put((weights, tau))

    def stop(self):
        """Stops the background daemon."""
        self.running = False
