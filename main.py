import os
import json
import asyncio
import logging
import signal
import sys

from decouple import config as getenv

from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.types import MessageMediaDocument, MessageMediaPhoto


# =====================
# Setup Logging
# =====================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(getenv("LOG_FILE"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# =====================
# Telegram API credentials (from https://my.telegram.org)
# =====================
api_id = int(getenv("API_ID"))
api_hash = getenv("API_HASH")

# =====================
# Channel username or ID
# =====================
channel_username = getenv("SOURCE_CHANNEL")

# =====================
# Output JSON file
# =====================
OUTPUT_FILE = getenv("OUTPUT_FILE")
STATE_FILE = getenv("STATE_FILE")


# ---------------------
# Start Client
# ---------------------
client = TelegramClient("session", api_id, api_hash)

# ---------------------
# Helpers
# ---------------------
def load_state():
    """Load last processed message ID from state.json"""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("last_id", 0)
    return 0


def save_state(last_id):
    """Save last processed message ID to state.json"""
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"last_id": last_id}, f)


def save_records(records):
    """Append new records to JSON file safely"""
    existing = []
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            try:
                existing = json.load(f)
            except json.JSONDecodeError:
                existing = []

    existing.extend(records)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=4, ensure_ascii=False)


async def save_channel_messages():
    """Fetch and save messages with retry/resume support"""
    last_id = load_state()
    records = []

    logger.info(f"📡 Fetching messages from {channel_username}, starting after ID {last_id}")

    try:
        async for msg in client.iter_messages(channel_username, reverse=True, min_id=last_id, limit=120):
            try:
                record = {
                    "id": msg.id,
                    "date": str(msg.date),
                    "text": msg.message or "",
                    "file_name": None,
                    "file_size": None,
                    "mime_type": None,
                    "file_type": None,
                }

                if isinstance(msg.media, MessageMediaDocument) and msg.file:
                    record["file_name"] = msg.file.name
                    record["file_size"] = msg.file.size
                    record["mime_type"] = msg.file.mime_type
                    record["file_type"] = "document"

                elif isinstance(msg.media, MessageMediaPhoto):
                    record["file_type"] = "photo"

                if msg.media or msg.message:
                    records.append(record)
                    save_records([record])  # save immediately for safety
                    save_state(msg.id)      # update state file
                    logger.info(f"✅ Stored message {msg.id} | {record['file_type']}")

                await asyncio.sleep(1.5)

            except FloodWaitError as e:
                logger.warning(f"⚠️ Flood wait {e.seconds} sec. Sleeping...")
                await asyncio.sleep(e.seconds + 5)
                continue

            except Exception as e:
                logger.error(f"❌ Error processing message {msg.id}: {e}")
                await asyncio.sleep(10)
                continue

    except Exception as e:
        logger.critical(f"🚨 Unexpected error: {e}", exc_info=True)
        await asyncio.sleep(60)
        await save_channel_messages()

    logger.info(f"🎉 Finished fetching. Last ID saved: {load_state()}")


# ---------------------
# Graceful Shutdown
# ---------------------
def shutdown(sig, frame):
    logger.info("🛑 Gracefully shutting down...")
    client.disconnect()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)


# ---------------------
# Run Client
# ---------------------
    
try:
    with client:
        client.loop.run_until_complete(save_channel_messages())
except KeyboardInterrupt:
    logger.info("🛑 Script stopped by user.")
    