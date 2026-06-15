#!/usr/bin/env python3
"""
QRFT Chat Integration - How to use in real chat interfaces
"""

from qrft_fast import FastPhaseTracker


class QRFTChatAssistant:
    """Drop-in phase awareness for any chat system."""

    def __init__(self):
        self.tracker = FastPhaseTracker()
        self.conversation_history = []

    def process_message(self, user_message: str) -> dict:
        """Process incoming message and return phase insights."""
        # Update phase tracking
        phase = self.tracker.update_concept(user_message)

        # Check tensions with recent context
        tensions = []
        for prev_msg in self.conversation_history[-5:]:  # Last 5 messages
            t = self.tracker.compute_tension(user_message, prev_msg)
            if t > 0.15:  # Significant tension threshold
                tensions.append({"with": prev_msg[:50], "tension": t})

        # Get coherence of recent conversation
        recent_msgs = [user_message] + self.conversation_history[-3:]
        coherence = self.tracker.get_coherence(recent_msgs)

        # Store for next iteration
        self.conversation_history.append(user_message)

        return {
            "phase": phase,
            "tensions": tensions,
            "coherence": coherence,
            "total_tension": self.tracker.total_tension,
        }

    def get_response_modifier(self, insights: dict) -> str:
        """Generate response modifier based on phase state."""
        if insights["coherence"] < 0.3:
            return "[High tension detected - exploring multiple perspectives]"
        if insights["total_tension"] > 0.5:
            return "[Active contradiction field - holding competing ideas]"
        return "[Coherent discussion]"


# Demo: Simulated chat session
def demo_chat_session():
    assistant = QRFTChatAssistant()

    chat = [
        "What's the Fermi Paradox?",
        "So we should see aliens but we don't?",
        "Could it be that we're in a simulation?",
        "That seems too convenient - what about the Great Filter?",
        "But if it's a simulation, that would explain the silence...",
    ]


    for msg in chat:
        insights = assistant.process_message(msg)
        assistant.get_response_modifier(insights)


        if insights["tensions"]:
            for _t in insights["tensions"]:
                pass


if __name__ == "__main__":
    demo_chat_session()
