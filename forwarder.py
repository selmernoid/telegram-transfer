#!/usr/bin/env python3
"""
Telegram Message Forwarder
Automatically forwards messages from specified sources to a destination chat.
"""

import os
import asyncio
import logging
from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.tl.types import Channel, User, Chat

# Configure logging
logging.basicConfig(
    format='[%(asctime)s] %(levelname)s - %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Configuration
API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
PHONE_NUMBER = os.getenv('PHONE_NUMBER')
SOURCE_CHATS = os.getenv('SOURCE_CHATS', '').split(',')
DESTINATION_CHAT = os.getenv('DESTINATION_CHAT')
SESSION_NAME = os.getenv('SESSION_NAME', 'forwarder')

# Validate configuration
if not all([API_ID, API_HASH, PHONE_NUMBER]):
    raise ValueError("Missing required credentials: API_ID, API_HASH, or PHONE_NUMBER")

if not SOURCE_CHATS or SOURCE_CHATS == ['']:
    raise ValueError("SOURCE_CHATS not configured")

if not DESTINATION_CHAT:
    raise ValueError("DESTINATION_CHAT not configured")

# Clean up source chats
SOURCE_CHATS = [chat.strip() for chat in SOURCE_CHATS if chat.strip()]

logger.info(f"Initializing Telegram Forwarder")
logger.info(f"Source chats: {SOURCE_CHATS}")
logger.info(f"Destination: {DESTINATION_CHAT}")


async def get_entity_id(client, entity_identifier):
    """Convert username or ID to entity ID"""
    try:
        entity = await client.get_entity(entity_identifier)
        return entity.id
    except Exception as e:
        logger.error(f"Error getting entity {entity_identifier}: {e}")
        return None


async def main():
    """Main function to run the forwarder"""

    # Create the client
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

    await client.start(phone=PHONE_NUMBER)
    logger.info("Client started successfully")

    # Get authenticated user info
    me = await client.get_me()
    logger.info(f"Logged in as: {me.first_name} (@{me.username})")

    # Resolve source chat IDs
    source_chat_ids = []
    for source in SOURCE_CHATS:
        # Try to parse as integer ID
        try:
            if source.startswith('-') or source.isdigit():
                chat_id = int(source)
            else:
                chat_id = await get_entity_id(client, source)

            if chat_id:
                source_chat_ids.append(chat_id)
                try:
                    entity = await client.get_entity(chat_id)
                    chat_name = getattr(entity, 'title', None) or getattr(entity, 'first_name', str(chat_id))
                    logger.info(f"Monitoring: {chat_name} (ID: {chat_id})")
                except:
                    logger.info(f"Monitoring chat ID: {chat_id}")
        except ValueError:
            # It's a username
            chat_id = await get_entity_id(client, source)
            if chat_id:
                source_chat_ids.append(chat_id)
                try:
                    entity = await client.get_entity(chat_id)
                    chat_name = getattr(entity, 'title', None) or getattr(entity, 'first_name', str(chat_id))
                    logger.info(f"Monitoring: {chat_name} (ID: {chat_id})")
                except:
                    logger.info(f"Monitoring chat ID: {chat_id}")

    if not source_chat_ids:
        logger.error("No valid source chats found!")
        return

    # Resolve destination chat
    try:
        if DESTINATION_CHAT.startswith('-') or DESTINATION_CHAT.isdigit():
            destination_id = int(DESTINATION_CHAT)
        else:
            destination_id = await get_entity_id(client, DESTINATION_CHAT)

        dest_entity = await client.get_entity(destination_id)
        dest_name = getattr(dest_entity, 'title', None) or getattr(dest_entity, 'first_name', str(destination_id))
        logger.info(f"Forwarding to: {dest_name} (ID: {destination_id})")
    except Exception as e:
        logger.error(f"Error resolving destination chat: {e}")
        return

    # Event handler for new messages
    @client.on(events.NewMessage(chats=source_chat_ids))
    async def handler(event):
        try:
            # Get chat info
            chat = await event.get_chat()
            chat_name = getattr(chat, 'title', None) or getattr(chat, 'first_name', 'Unknown')

            # Get message info
            message_text = event.message.text or '[Media/Other]'
            preview = message_text[:50] + '...' if len(message_text) > 50 else message_text

            logger.info(f"New message from {chat_name}: {preview}")

            # Forward the message
            await client.forward_messages(
                entity=destination_id,
                messages=event.message,
                from_peer=event.chat_id
            )

            logger.info(f"Message forwarded successfully")

        except Exception as e:
            logger.error(f"Error forwarding message: {e}")

    logger.info("Forwarder is running... Press Ctrl+C to stop")

    # Keep the client running
    await client.run_until_disconnected()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Forwarder stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
