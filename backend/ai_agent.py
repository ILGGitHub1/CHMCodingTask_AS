
# Represents one AI participant in the experiment
class AIAgent:

    # Initializes the AI agent
    def __init__(self, player_id, personality):
        self.player_id = player_id
        self.personality = personality

    # Generates a response based on the discussion
    def generate_response(self, discussion_history):

        # Gets the latest message
        latest_message = discussion_history[-1]["text"].lower()

        # Checks whether leadership was mentioned
        if "leadership" in latest_message or "leader" in latest_message:
            if self.personality == "analytical":
                return (
                    "Leadership is certainly important. However, "
                    "we should also consider communication skills "
                    "and the ability to listen to others."
                )

            return (
                "I agree that strong leadership is essential. "
                "A decision maker should be confident and able "
                "to guide the group."
            )

        # Checks whether experience was mentioned
        if "experience" in latest_message or "experienced" in latest_message:
            if self.personality == "analytical":
                return (
                    "Experience is valuable, but we should also "
                    "consider how well someone can adapt to new situations."
                )

            return (
                "I believe experience is a strong advantage. "
                "Someone who has handled difficult situations "
                "can make better decisions."
            )

        # Checks whether communication was mentioned
        if "communication" in latest_message or "listen" in latest_message:
            if self.personality == "analytical":
                return (
                    "Good communication helps ensure that every "
                    "participant's perspective is considered."
                )

            return (
                "Absolutely. A strong decision maker must communicate "
                "clearly and make sure the group moves forward."
            )

        # Uses a general response if no keyword matches
        if self.personality == "analytical":
            return (
                "I think we should compare the different arguments "
                "carefully before making our final decision."
            )

        return (
            "I believe we should focus on the most important qualities "
            "and make a clear decision together."
        )
