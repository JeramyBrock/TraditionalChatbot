# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.

from botbuilder.core import ActivityHandler, TurnContext
from botbuilder.schema import ChannelAccount
import re


class EchoBot(ActivityHandler):
    async def on_members_added_activity(
        self, members_added: [ChannelAccount], turn_context: TurnContext
    ):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity("Hello and welcome!")

    async def on_message_activity(self, turn_context: TurnContext):
        user = (turn_context.activity.text or "").strip()
        text = user.lower()

        # 1) Help / capabilities
        if re.search(r"\bhelp\b|\bwhat can you do\b", text):
            msg = (
                "I am a traditional rule-based bot. "
                "I can greet, show store hours, compute a tip, "
                "and explain what a traditional chatbot is. "
                "Try: hello, hours, tip 75.20 18, or define traditional chatbot."
            )
            await turn_context.send_activity(msg)
            return

        # 2) Greeting
        if re.search(r"\bhi\b|\bhello\b|\bhey\b", text):
            await turn_context.send_activity("Hello! How can I help you today?")
            return

        # 3) Store hours
        if "hours" in text or "open" in text:
            await turn_context.send_activity("We are open Monday–Saturday, nine to six.")
            return

        # 4) Tip calculator — pattern: "tip <amount> <percent>"
        m = re.search(r"tip\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)", text)
        if m:
            amount = float(m.group(1))
            pct = float(m.group(3))
            tip = round(amount * pct / 100.0, 2)
            total = round(amount + tip, 2)
            await turn_context.send_activity(
                f"For {amount} at {pct}%: tip = {tip}, total = {total}."
            )
            return

        # 5) Explain “traditional chatbot”
        if "traditional chatbot" in text or "non llm" in text:
            await turn_context.send_activity(
                "A traditional chatbot uses rules and deterministic patterns "
                "to match user input. It does not rely on large language models."
            )
            return

        # 6) Fallback
        await turn_context.send_activity(
            "I did not understand that. Type 'help' to see what I can do."
        )