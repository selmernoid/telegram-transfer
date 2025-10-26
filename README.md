# Telegram Message Forwarder

Automatically forward messages from specific Telegram users and channels to a destination chat using Telethon.

## Features

- Forward messages from multiple sources (users, groups, channels)
- Support for both public and private chats
- Docker support for easy deployment
- Session persistence
- Real-time message forwarding
- Comprehensive logging

## Prerequisites

- Python 3.11+ (if running without Docker)
- Docker and Docker Compose (for containerized deployment)
- Telegram API credentials (API ID and API Hash)

## Getting Telegram API Credentials

1. Go to https://my.telegram.org
2. Log in with your phone number
3. Click on "API development tools"
4. Create a new application
5. Save your `API_ID` and `API_HASH`

## Setup

### 1. Clone or Download

Download this project to your local machine.

### 2. Configure Environment

Copy the example environment file and edit it with your credentials:

```bash
cp .env.example .env
```

Edit `.env` and fill in your details:

```env
API_ID=your_api_id
API_HASH=your_api_hash
PHONE_NUMBER=+1234567890

# Source chats (comma-separated)
# Can be: usernames (@username), chat IDs (123456), or channel IDs (-100123456789)
SOURCE_CHATS=@sourceuser,@sourcechannel,-100123456789

# Destination chat
# Can be: username (@username), chat ID, or 'me' for Saved Messages
DESTINATION_CHAT=me
```

### 3. Getting Chat IDs

To find chat/channel IDs:

**Method 1: Using the bot**
1. Forward a message from the chat to @userinfobot
2. It will show you the chat ID

**Method 2: Using web Telegram**
1. Open https://web.telegram.org
2. Open the chat/channel
3. Look at the URL: `https://web.telegram.org/k/#-1001234567890`
4. The number after `#` is the chat ID

**For usernames:**
- Just use `@username` format (e.g., `@channelname`)

## Usage

### Running with Docker (Recommended)

#### First Run (Authentication)

On the first run, you need to authenticate:

```bash
docker-compose run --rm telegram-forwarder
```

You'll be prompted to:
1. Enter the code sent to your Telegram account
2. If you have 2FA enabled, enter your password

After successful authentication, the session will be saved in the `sessions/` folder.

#### Run in Background

After authentication, start the forwarder in detached mode:

```bash
docker-compose up -d
```

#### View Logs

```bash
docker-compose logs -f
```

#### Stop the Forwarder

```bash
docker-compose down
```

### Running without Docker

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### First Run (Authentication)

```bash
python forwarder.py
```

Enter the authentication code when prompted.

#### Run in Background (Linux/Mac)

```bash
nohup python forwarder.py > forwarder.log 2>&1 &
```

## Configuration Examples

### Forward from a single user to yourself

```env
SOURCE_CHATS=@username
DESTINATION_CHAT=me
```

### Forward from multiple channels to a group

```env
SOURCE_CHATS=@channel1,@channel2,-100123456789
DESTINATION_CHAT=-100987654321
```

### Forward from specific users to a private chat

```env
SOURCE_CHATS=123456789,987654321
DESTINATION_CHAT=555555555
```

## Project Structure

```
telegram-transfer/
├── forwarder.py          # Main application
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker image definition
├── docker-compose.yml   # Docker Compose configuration
├── .env.example         # Environment variables template
├── .env                 # Your configuration (not in git)
├── .gitignore          # Git ignore rules
├── sessions/           # Session files (created automatically)
└── README.md           # This file
```

## Troubleshooting

### "No valid source chats found"

- Check that your SOURCE_CHATS are correct
- Verify chat IDs and usernames
- Ensure you have access to these chats

### "Error resolving destination chat"

- Verify the destination chat ID/username
- Make sure you have permission to send messages there
- Use `me` to forward to your Saved Messages

### Authentication Issues

- Delete the session file and re-authenticate:
  ```bash
  rm -rf sessions/*.session*
  docker-compose run --rm telegram-forwarder
  ```

### Session Expired

- Stop the container
- Delete session files
- Run authentication again

## Security Notes

- Keep your `.env` file secure and never commit it to version control
- Session files contain authentication data - protect them
- The `.gitignore` file is configured to exclude sensitive files

## License

MIT License - Feel free to use and modify as needed.
