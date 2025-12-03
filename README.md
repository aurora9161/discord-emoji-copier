# 🎭 Discord Emoji Copier Bot

A powerful Discord bot that allows you to copy emojis from other servers to your own server with full error handling and permission checks.

## ✨ Features

- 📋 **Copy Single Emoji**: Copy any custom emoji to your server
- 📚 **Bulk Copy**: Copy multiple emojis from a single message
- ℹ️ **Emoji Info**: Get detailed information about any emoji
- 📊 **List Emojis**: View all emojis in your server
- 🔒 **Permission Checks**: Built-in permission validation
- ⚠️ **Error Handling**: Comprehensive error messages
- 🎨 **Animated Support**: Works with both static and animated emojis

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- A Discord account
- A Discord server where you have admin permissions

### Step 1: Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section and click "Add Bot"
4. Under "Privileged Gateway Intents", enable:
   - ✅ Message Content Intent
   - ✅ Server Members Intent (optional)
   - ✅ Presence Intent (optional)
5. Click "Reset Token" and copy your bot token (keep it secret!)

### Step 2: Install the Bot

1. Clone this repository:
```bash
git clone https://github.com/aurora9161/discord-emoji-copier.git
cd discord-emoji-copier
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Edit `.env` and add your bot token:
```env
DISCORD_TOKEN=your_actual_bot_token_here
```

### Step 3: Invite Bot to Your Server

1. Go back to [Discord Developer Portal](https://discord.com/developers/applications)
2. Select your application
3. Go to "OAuth2" → "URL Generator"
4. Select scopes:
   - ✅ `bot`
   - ✅ `applications.commands`
5. Select permissions:
   - ✅ Manage Emojis and Stickers
   - ✅ Send Messages
   - ✅ Embed Links
   - ✅ Read Message History
6. Copy the generated URL and open it in your browser
7. Select your server and authorize the bot

### Step 4: Run the Bot

```bash
python bot.py
```

You should see: `[BOT_NAME] has connected to Discord!`

## 📖 Commands

### Copy Single Emoji
```
!copyemoji <emoji> [name]
!steal <emoji> [name]
!clone <emoji> [name]
```
**Example**: `!copyemoji :custom_emoji: cool_name`

**Requires**: Manage Emojis permission

### Copy Multiple Emojis
```
!copyall [limit]
!stealall [limit]
!cloneall [limit]
```
**Usage**: Reply to a message containing emojis with this command

**Example**: Reply to a message and type `!copyall 5`

**Requires**: Manage Emojis + Administrator permission

### Emoji Information
```
!emojiinfo <emoji>
!einfo <emoji>
```
**Example**: `!emojiinfo :custom_emoji:`

### List Server Emojis
```
!listemojis
!emojis
```
Shows all emojis in the current server with counts

### Help
```
!help_emoji
!ehelp
```
Displays all available commands

## 🛡️ Permissions Required

**For the bot**:
- Manage Emojis and Stickers
- Send Messages
- Embed Links
- Read Message History

**For users**:
- Manage Emojis (for copy commands)
- Administrator (for bulk copy)

## ⚠️ Error Handling

The bot includes comprehensive error handling for:
- ❌ Invalid emoji formats
- ❌ Missing permissions
- ❌ Emoji limit reached
- ❌ Download failures
- ❌ Invalid tokens
- ❌ Network errors

## 🎨 Features Breakdown

### Single Emoji Copy
- Validates emoji format
- Checks server emoji limits
- Downloads emoji from Discord CDN
- Supports both animated and static emojis
- Custom naming support

### Bulk Copy
- Extracts all emojis from a referenced message
- Configurable limit (default: 10)
- Progress tracking
- Success/failure statistics

### Emoji Info
- Shows emoji ID
- Displays animation status
- Provides direct CDN URL
- Beautiful embed display

## 📝 Notes

- Emoji limits vary by server boost level:
  - Level 0: 50 static + 50 animated
  - Level 1: 100 static + 100 animated
  - Level 2: 150 static + 150 animated
  - Level 3: 250 static + 250 animated

- The bot cannot copy standard Unicode emojis (like 😀 or 👍)
- Only custom server emojis can be copied

## 🐛 Troubleshooting

**Bot doesn't respond**:
- Check if Message Content Intent is enabled
- Verify bot has proper permissions
- Check if bot is online

**"Missing Permissions" error**:
- Ensure bot has "Manage Emojis" permission
- Ensure you have "Manage Emojis" permission

**"Emoji limit reached" error**:
- Check your server's emoji slots
- Delete unused emojis or boost your server

**"Invalid token" error**:
- Regenerate token in Discord Developer Portal
- Update `.env` file with new token

## 📜 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Pull requests are welcome! Feel free to:
- Report bugs
- Suggest new features
- Improve documentation

## 👨‍💻 Author

Created by [aurora9161](https://github.com/aurora9161)

---

⭐ If you find this bot useful, please star the repository!

🐛 Found a bug? [Open an issue](https://github.com/aurora9161/discord-emoji-copier/issues)