# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

import re
from botbuilder.core import ActivityHandler, TurnContext
from botbuilder.schema import ChannelAccount


class EchoBot(ActivityHandler):
    def __init__(self, text_analytics):
        super().__init__()
        self.text_analytics = text_analytics

    async def on_members_added_activity(
        self, members_added: [ChannelAccount], turn_context: TurnContext
    ):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity("Hello and welcome!")

    async def on_message_activity(self, turn_context: TurnContext):
        user = (turn_context.activity.text or "").strip()
        text = user.lower()

        # ---- 1) HELP ----
        if re.search(r"\bhelp\b|\bwhat can you do\b", text):
            msg = (
                "I am a rule-based bot with sentiment analysis.\n"
                "I can greet, show hours, compute a tip,\n"
                "explain traditional chatbots, and detect sentiment.\n"
                "Try:\n"
                "  hello\n"
                "  hours\n"
                "  tip 75.20 18\n"
                "  define traditional chatbot\n"
                "  I love this (sentiment)"
            )
            await turn_context.send_activity(msg)
            return

        # ---- 2) GREETING ----
        if re.search(r"\bhi\b|\bhello\b|\bhey\b", text):
            await turn_context.send_activity("Hello! How can I help you today?")
            return

        # ---- 3) Store hours ----
        if "hours" in text or "open" in text:
            await turn_context.send_activity("We are open Monday–Saturday, nine to six.")
            return

        # ---- 4) TIP CALCULATOR ----
        m = re.search(r"tip\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)", text)
        if m:
            amount = float(m.group(1))
            pct = float(m.group(3))
            tip = round(amount * pct / 100, 2)
            total = round(amount + tip, 2)
            await turn_context.send_activity(
                f"For {amount} at {pct}%: tip = {tip}, total = {total}."
            )
            return

        # ---- 5) Explain traditional chatbot ----
        if "traditional chatbot" in text or "non llm" in text:
            await turn_context.send_activity(
                "A traditional chatbot uses rules, patterns, and keywords.\n"
                "It does NOT rely on large language models."
            )
            return

        # ---- 6) Fallback → Sentiment analysis ----
        await turn_context.send_activity(
            "I did not understand that. Let me analyze your sentiment…"
        )

        try:
            result = self.text_analytics.analyze_sentiment([turn_context.activity.text])
            sent = result[0].sentiment
            score = result[0].confidence_scores

            await turn_context.send_activity(
                f"Sentiment: {sent}\n"
                f"Scores → pos={score.positive:.2f}, "
                f"neu={score.neutral:.2f}, neg={score.negative:.2f}"
            )

        except Exception as e:
            await turn_context.send_activity(
                f"Sentiment analysis failed: {str(e)}"
            )