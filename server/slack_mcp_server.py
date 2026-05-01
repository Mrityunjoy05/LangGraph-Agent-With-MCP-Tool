"""
============================================================
  Slack MCP Server  —  Built with FastMCP
  Transport : http

  Tools:
    1. send_message    → chat.postMessage
    2. delete_message  → chat.delete
============================================================
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from fastmcp import FastMCP
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

# Load .env from project root (one level above /server)
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")
SLACK_BOT_TOKEN: str = os.getenv("SLACK_BOT_TOKEN", "")

# ── Slack SDK client ─────────────────────────────────────────
slack = WebClient(token=SLACK_BOT_TOKEN)

# ── FastMCP server ───────────────────────────────────────────
mcp = FastMCP(
    name="Slack MCP Server",
    instructions=(
        "A simple MCP server to Send Messages, Delete Messages, "
        "List Channels, Create Channels, and Delete (Archive) Channels "
        "in Slack via the official Slack Web API."
    ),
)


# ════════════════════════════════════════════════════════════
#  TOOL 1 — send_message
# ════════════════════════════════════════════════════════════
@mcp.tool()
def send_message(channel: str, text: str) -> str:
    """
    Sends a text message to a Slack channel.

    HOW IT WORKS (Step by Step)
    ────────────────────────────
    Step 1 │ Accepts a channel name (e.g. #general) or channel ID
           │   (e.g. C0123456789) and the message text.
    Step 2 │ Calls Slack Web API method  chat.postMessage
           │   via the official slack-sdk Python library.
    Step 3 │ Slack returns a JSON response; we extract the
           │   timestamp (ts) which is the unique message ID
           │   you need later to delete that specific message.
    Step 4 │ Returns a human-readable success string with the ts.


    Args:
        channel : Channel name like  #general  OR its ID  C0123456789.
                  The bot must be a member of that channel.
        text    : The message content (plain text or Slack mrkdwn).

    Returns:
        Success string with channel ID and message timestamp (ts),
        or an error string.
    """
    if not SLACK_BOT_TOKEN:
        return "ERROR: SLACK_BOT_TOKEN not set. Follow README.md setup."

    try:
        response = slack.chat_postMessage(channel=channel, text=text)
        ts = response["ts"]
        ch = response["channel"]
        return (
            f"Message sent!\n"
            f"Channel   : {ch}\n"
            f"Timestamp : {ts}  ← save this to delete the message\n"
            f"Preview   : {text[:80]}{'...' if len(text) > 80 else ''}"
        )
    except SlackApiError as e:
        error = e.response.get("error", str(e))
        return f"ERROR from Slack API: {error}"
    except Exception as exc:
        return f"ERROR: {exc}"

#  TOOL 2 — delete_message

@mcp.tool()
def delete_message(channel: str, message_ts: str) -> str:
    """
    Deletes a specific message from a Slack channel.

    HOW IT WORKS (Step by Step)
    ────────────────────────────
    Step 1 │ Accepts the channel ID and the message's timestamp (ts).
           │   The ts is the unique identifier Slack uses for every
           │   message — you get it from send_message's output.
    Step 2 │ Calls Slack Web API method  chat.delete  with the
           │   channel ID and ts.
    Step 3 │ Slack deletes the message and returns {"ok": true}.
    Step 4 │ Returns a success or error string.

    Args:
        channel    : Channel ID (e.g. C0123456789).
                     Use the ID returned by send_message or list_channels.
        message_ts : The message timestamp from send_message output,
                     e.g.  "1715000000.123456"

    Returns:
        Success or error string.
    """
    if not SLACK_BOT_TOKEN:
        return "ERROR: SLACK_BOT_TOKEN not set. Follow README.md setup."

    try:
        response = slack.chat_delete(channel=channel, ts=message_ts)
        if response.get("ok"):
            return (
                f"Message deleted!\n"
                f"Channel   : {channel}\n"
                f"Timestamp : {message_ts}"
            )
        return f"Slack returned ok=false: {response}"
    except SlackApiError as e:
        error = e.response.get("error", str(e))
        # Common errors explained
        hints = {
            "cant_delete_message": "You can only delete messages sent by this bot.",
            "message_not_found": "No message with that timestamp in this channel.",
            "channel_not_found": "Channel ID is wrong or bot is not a member.",
        }
        hint = hints.get(error, "")
        return f"ERROR from Slack API: {error}" + (f"\nHint: {hint}" if hint else "")
    except Exception as exc:
        return f"ERROR: {exc}"




if __name__ == "__main__":
    print("🚀 Slack MCP Server starting (stdio)…", flush=True)
    port = int(os.environ.get("PORT", 8000))
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=port,
    )