# 🎭 Discord Emoji Copier Bot

A powerful Discord bot that allows you to **copy emojis from other servers** that the bot is in! Browse all servers, view their emojis, and copy them to your own server with full error handling.

## ✨ Features

### 🌐 Cross-Server Features (NEW!)
- 🗂️ **Browse All Servers**: List all servers the bot is in
- 👀 **View Server Emojis**: See emojis from any server
- 📥 **Copy from Other Servers**: Copy emojis by server ID and name
- 📦 **Bulk Server Copy**: Copy multiple emojis from another server at once

### 📋 Regular Features
- 📝 **Copy Single Emoji**: Copy any custom emoji to your server
- 📚 **Bulk Copy from Messages**: Copy multiple emojis from a message
- ℹ️ **Emoji Info**: Get detailed information about any emoji
- 📊 **List Emojis**: View all emojis in your server
- 🔒 **Permission Checks**: Built-in permission validation
- ⚠️ **Error Handling**: Comprehensive error messages
- 🎨 **Animated Support**: Works with both static and animated emojis

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- A Discord account
- A Discord server where you have admin permissions

### Step 1: Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section and click "Add Bot"
4. Under "Privileged Gateway Intents", enable:
   - ✅ **Message Content Intent** (Required)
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

### Step 3: Invite Bot to Servers

**IMPORTANT**: The bot needs to be in BOTH servers (source and target) to copy emojis!

1. Go back to [Discord Developer Portal](https://discord.com/developers/applications)
2. Select your application
3. Go to "OAuth2" → "URL Generator"
4. Select scopes:
   - ✅ `bot`
   - ✅ `applications.commands`
5. Select permissions:
   - ✅ **Manage Emojis and Stickers** (Required)
   - ✅ Send Messages
   - ✅ Embed Links
   - ✅ Read Message History
6. Copy the generated URL and open it in your browser
7. **Add the bot to ALL servers you want to copy emojis from/to**

### Step 4: Run the Bot

```bash
python bot.py
```

You should see: `EmojiCopier has connected to Discord!`

## 📖 Commands Guide

### 🌐 Browse & Discover Servers

#### List All Servers
```
!servers
!serverlist
!guilds
```
Shows all servers the bot is in with their IDs and emoji counts.

**Example Output:**
```
🌐 Servers (Page 1/1)
Total servers: 3

My Gaming Server
ID: 1234567890
Emojis: 45

Meme Central
ID: 9876543210
Emojis: 120
```

#### View Server Emojis
```
!serveremojis <server_id>
!semojis <server_id>
```
View all emojis from a specific server (up to 50 shown).

**Example**: `!serveremojis 1234567890`

### 📥 Copy from Other Servers

#### Copy Single Emoji by Name
```
!copyfromserver <server_id> <emoji_name> [new_name]
!copyserver <server_id> <emoji_name> [new_name]
!stealserver <server_id> <emoji_name> [new_name]
```
Copy a specific emoji from another server using its name.

**Examples**:
- `!copyfromserver 1234567890 cool_emoji` - Copy with same name
- `!copyfromserver 1234567890 cool_emoji my_emoji` - Copy with new name

**How to find emoji names**: Use `!serveremojis <server_id>` to see all emojis

#### Bulk Copy from Server
```
!copyallserver <server_id> [limit]
!cloneserver <server_id> [limit]
!stealallserver <server_id> [limit]
```
Copy multiple emojis from another server at once (default limit: 10).

**Example**: `!copyallserver 1234567890 20` - Copy 20 emojis

**Requires**: Administrator permission

### 📝 Regular Copy Commands

#### Copy Any Emoji (Direct)
```
!copyemoji <emoji> [name]
!steal <emoji> [name]
!clone <emoji> [name]
```
Copy an emoji by using the emoji itself (works from any message).

**Example**: `!copyemoji :custom_emoji: cool_name`

**Requires**: Manage Emojis permission

#### Copy from Message
```
!copyall [limit]
!stealall [limit]
!cloneall [limit]
```
Reply to a message containing emojis to copy them all.

**Example**: Reply to a message and type `!copyall 5`

**Requires**: Manage Emojis + Administrator permission

### ℹ️ Information Commands

#### Emoji Information
```
!emojiinfo <emoji>
!einfo <emoji>
```
Get detailed information about an emoji (ID, animated status, URL).

**Example**: `!emojiinfo :custom_emoji:`

#### List Current Server Emojis
```
!listemojis
!emojis
```
Shows all emojis in the current server with counts.

#### Help
```
!help_emoji
!ehelp
```
Displays all available commands with descriptions.

## 🎯 Usage Examples

### Scenario 1: Copy emoji from another server

1. First, list all servers to find the server ID:
   ```
   !servers
   ```

2. View emojis in that server:
   ```
   !serveremojis 1234567890
   ```

3. Copy the emoji you want:
   ```
   !copyfromserver 1234567890 pepe_laugh
   ```

### Scenario 2: Bulk copy from a server

1. Find the server ID:
   ```
   !servers
   ```

2. Copy multiple emojis:
   ```
   !copyallserver 1234567890 15
   ```

### Scenario 3: Copy emoji from a message

1. Someone posts a message with emojis
2. Reply to their message:
   ```
   !copyemoji :their_emoji:
   ```
   Or copy multiple:
   ```
   !copyall 5
   ```

## 🛡️ Permissions Required

### For the Bot:
- ✅ **Manage Emojis and Stickers** (Required for copying)
- ✅ Send Messages
- ✅ Embed Links
- ✅ Read Message History

### For Users:
- ✅ **Manage Emojis** (for copy commands)
- ✅ **Administrator** (for bulk copy commands)

## ⚠️ Error Handling

The bot includes comprehensive error handling for:
- ❌ Invalid emoji formats
- ❌ Missing permissions (bot or user)
- ❌ Emoji limit reached
- ❌ Download failures
- ❌ Invalid server IDs
- ❌ Emoji not found in server
- ❌ Bot not in source server
- ❌ Network errors
- ❌ Duplicate emoji names

## 📝 Important Notes

### Emoji Limits by Boost Level:
- **Level 0**: 50 static + 50 animated
- **Level 1**: 100 static + 100 animated
- **Level 2**: 150 static + 150 animated  
- **Level 3**: 250 static + 250 animated

### Restrictions:
- ⚠️ The bot **MUST be in both servers** (source and target) to copy emojis
- ⚠️ The bot cannot copy standard Unicode emojis (like 😀 or 👍)
- ⚠️ Only custom server emojis can be copied
- ⚠️ Emoji names must be unique within a server

## 🐛 Troubleshooting

### Bot doesn't respond
- ✅ Check if **Message Content Intent** is enabled in Developer Portal
- ✅ Verify bot has proper permissions in the server
- ✅ Check if bot is online (`python bot.py` running)

### "Bot is not in that server" error
- ✅ Make sure the bot is invited to BOTH servers
- ✅ Verify you're using the correct server ID
- ✅ Use `!servers` to see which servers the bot is in

### "Missing Permissions" error
- ✅ Ensure bot has "Manage Emojis" permission
- ✅ Ensure you have "Manage Emojis" permission
- ✅ For bulk copy, you need Administrator permission

### "Emoji limit reached" error
- ✅ Check your server's emoji slots
- ✅ Delete unused emojis
- ✅ Boost your server for more slots

### "Emoji not found" error
- ✅ Use `!serveremojis <server_id>` to see available emojis
- ✅ Check the emoji name spelling (case-sensitive)
- ✅ Make sure the emoji still exists in the source server

### "Invalid token" error
- ✅ Regenerate token in Discord Developer Portal
- ✅ Update `.env` file with new token
- ✅ Make sure no extra spaces in the token

## 🎨 Features Breakdown

### Cross-Server Browsing
- Lists all servers with emoji counts
- Pagination for many servers
- Shows server IDs for easy copying

### Server Emoji Viewer
- Displays up to 50 emojis per server
- Separates static and animated emojis
- Shows total counts

### Smart Emoji Copying
- Downloads from Discord CDN
- Validates emoji format
- Checks server emoji limits
- Supports both animated and static
- Optional custom naming

### Bulk Operations
- Copy multiple emojis at once
- Configurable limits
- Progress tracking
- Success/failure statistics
- Duplicate detection

### Error Prevention
- Permission validation before operations
- Emoji limit checking
- Duplicate name detection
- Network error handling
- Detailed error messages

## 📜 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Pull requests are welcome! Feel free to:
- 🐛 Report bugs
- ✨ Suggest new features
- 📖 Improve documentation
- 🔧 Submit fixes

## 👨‍💻 Author

Created by [aurora9161](https://github.com/aurora9161)

## 💡 Tips

1. **Add bot to multiple servers** to maximize emoji copying options
2. **Use `!servers` first** to find server IDs easily
3. **Check emoji limits** before bulk copying
4. **Use custom names** to avoid conflicts with existing emojis
5. **Test with single emoji** before bulk copying

---

⭐ If you find this bot useful, please star the repository!

🐛 Found a bug? [Open an issue](https://github.com/aurora9161/discord-emoji-copier/issues)

💬 Questions? Check the [Discussions](https://github.com/aurora9161/discord-emoji-copier/discussions)