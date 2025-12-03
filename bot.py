import discord
from discord.ext import commands
import aiohttp
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('EmojiCopier')

# Bot setup with intents
intents = discord.Intents.default()
intents.message_content = True
intents.emojis_and_stickers = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    logger.info(f'{bot.user} has connected to Discord!')
    logger.info(f'Bot is in {len(bot.guilds)} guilds')
    try:
        synced = await bot.tree.sync()
        logger.info(f'Synced {len(synced)} slash commands')
    except Exception as e:
        logger.error(f'Failed to sync commands: {e}')

@bot.event
async def on_command_error(ctx, error):
    """Global error handler"""
    if isinstance(error, commands.MissingPermissions):
        await ctx.send('❌ You don\'t have permission to use this command!')
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.send('❌ I don\'t have the required permissions to execute this command!')
    elif isinstance(error, commands.CommandInvokeError):
        await ctx.send(f'❌ An error occurred: {str(error.original)}')
    else:
        logger.error(f'Unhandled error: {error}')
        await ctx.send(f'❌ An unexpected error occurred: {str(error)}')

@bot.command(name='copyemoji', aliases=['steal', 'clone'])
@commands.has_permissions(manage_emojis=True)
@commands.bot_has_permissions(manage_emojis=True)
async def copy_emoji(ctx, emoji: str, name: str = None):
    """
    Copy an emoji to your server
    Usage: !copyemoji <emoji> [name]
    Example: !copyemoji :custom_emoji: cool_emoji
    """
    try:
        # Parse emoji
        if emoji.startswith('<') and emoji.endswith('>'):
            # Custom emoji format: <:name:id> or <a:name:id>
            animated = emoji.startswith('<a:')
            emoji_id = emoji.split(':')[-1].rstrip('>')
            
            if not name:
                # Extract name from emoji
                name = emoji.split(':')[1]
            
            # Validate emoji ID
            if not emoji_id.isdigit():
                await ctx.send('❌ Invalid emoji format! Use a custom emoji.')
                return
            
            # Construct emoji URL
            extension = 'gif' if animated else 'png'
            emoji_url = f'https://cdn.discordapp.com/emojis/{emoji_id}.{extension}'
            
            await ctx.send(f'🔄 Copying emoji `{name}`...')
            
            # Download emoji
            async with aiohttp.ClientSession() as session:
                async with session.get(emoji_url) as resp:
                    if resp.status != 200:
                        await ctx.send('❌ Failed to download emoji. It might not exist!')
                        return
                    
                    emoji_bytes = await resp.read()
            
            # Check emoji slots
            emoji_limit = ctx.guild.emoji_limit
            current_emojis = len([e for e in ctx.guild.emojis if e.animated == animated])
            
            if current_emojis >= emoji_limit:
                await ctx.send(f'❌ Server has reached the emoji limit ({emoji_limit})!')
                return
            
            # Create emoji
            new_emoji = await ctx.guild.create_custom_emoji(
                name=name,
                image=emoji_bytes,
                reason=f'Copied by {ctx.author} using emoji copier bot'
            )
            
            await ctx.send(f'✅ Successfully copied emoji {new_emoji}! Name: `{new_emoji.name}`')
            logger.info(f'Emoji {new_emoji.name} copied to {ctx.guild.name} by {ctx.author}')
            
        else:
            await ctx.send('❌ Please provide a custom emoji (not a standard Unicode emoji)!')
            
    except discord.Forbidden:
        await ctx.send('❌ I don\'t have permission to manage emojis in this server!')
    except discord.HTTPException as e:
        await ctx.send(f'❌ Failed to create emoji: {str(e)}')
        logger.error(f'HTTPException: {e}')
    except Exception as e:
        await ctx.send(f'❌ An error occurred: {str(e)}')
        logger.error(f'Error in copy_emoji: {e}', exc_info=True)

@bot.command(name='copyall', aliases=['stealall', 'cloneall'])
@commands.has_permissions(manage_emojis=True, administrator=True)
@commands.bot_has_permissions(manage_emojis=True)
async def copy_all_emojis(ctx, limit: int = 10):
    """
    Copy multiple emojis from a message (replies to a message with emojis)
    Usage: Reply to a message with !copyall [limit]
    Example: !copyall 5
    """
    if not ctx.message.reference:
        await ctx.send('❌ Please reply to a message containing emojis!')
        return
    
    try:
        # Get referenced message
        referenced_msg = await ctx.channel.fetch_message(ctx.message.reference.message_id)
        
        # Extract custom emojis from message
        import re
        emoji_pattern = r'<a?:\w+:\d+>'
        emojis = re.findall(emoji_pattern, referenced_msg.content)
        
        if not emojis:
            await ctx.send('❌ No custom emojis found in the referenced message!')
            return
        
        # Limit number of emojis
        emojis = emojis[:limit]
        
        await ctx.send(f'🔄 Found {len(emojis)} emoji(s). Starting copy process...')
        
        success_count = 0
        fail_count = 0
        
        for emoji in emojis:
            try:
                animated = emoji.startswith('<a:')
                emoji_name = emoji.split(':')[1]
                emoji_id = emoji.split(':')[-1].rstrip('>')
                
                extension = 'gif' if animated else 'png'
                emoji_url = f'https://cdn.discordapp.com/emojis/{emoji_id}.{extension}'
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(emoji_url) as resp:
                        if resp.status != 200:
                            fail_count += 1
                            continue
                        emoji_bytes = await resp.read()
                
                await ctx.guild.create_custom_emoji(
                    name=emoji_name,
                    image=emoji_bytes,
                    reason=f'Bulk copied by {ctx.author}'
                )
                success_count += 1
                
            except Exception as e:
                logger.error(f'Failed to copy emoji {emoji}: {e}')
                fail_count += 1
        
        await ctx.send(f'✅ Copied {success_count} emoji(s) successfully! Failed: {fail_count}')
        
    except Exception as e:
        await ctx.send(f'❌ An error occurred: {str(e)}')
        logger.error(f'Error in copy_all_emojis: {e}', exc_info=True)

@bot.command(name='emojiinfo', aliases=['einfo'])
async def emoji_info(ctx, emoji: str):
    """
    Get information about an emoji
    Usage: !emojiinfo <emoji>
    """
    try:
        if emoji.startswith('<') and emoji.endswith('>'):
            animated = emoji.startswith('<a:')
            emoji_name = emoji.split(':')[1]
            emoji_id = emoji.split(':')[-1].rstrip('>')
            
            extension = 'gif' if animated else 'png'
            emoji_url = f'https://cdn.discordapp.com/emojis/{emoji_id}.{extension}'
            
            embed = discord.Embed(
                title=f'Emoji Info: {emoji_name}',
                color=discord.Color.blue()
            )
            embed.add_field(name='ID', value=emoji_id, inline=True)
            embed.add_field(name='Animated', value='Yes' if animated else 'No', inline=True)
            embed.add_field(name='URL', value=f'[Click here]({emoji_url})', inline=False)
            embed.set_thumbnail(url=emoji_url)
            
            await ctx.send(embed=embed)
        else:
            await ctx.send('❌ Please provide a custom emoji!')
            
    except Exception as e:
        await ctx.send(f'❌ Error: {str(e)}')

@bot.command(name='listemojis', aliases=['emojis'])
async def list_emojis(ctx):
    """
    List all emojis in the current server
    Usage: !listemojis
    """
    try:
        emojis = ctx.guild.emojis
        
        if not emojis:
            await ctx.send('❌ This server has no custom emojis!')
            return
        
        static_emojis = [e for e in emojis if not e.animated]
        animated_emojis = [e for e in emojis if e.animated]
        
        embed = discord.Embed(
            title=f'{ctx.guild.name} Emojis',
            description=f'Total: {len(emojis)} | Static: {len(static_emojis)} | Animated: {len(animated_emojis)}',
            color=discord.Color.green()
        )
        
        if static_emojis:
            static_text = ' '.join([str(e) for e in static_emojis[:25]])
            embed.add_field(name='Static Emojis', value=static_text, inline=False)
        
        if animated_emojis:
            animated_text = ' '.join([str(e) for e in animated_emojis[:25]])
            embed.add_field(name='Animated Emojis', value=animated_text, inline=False)
        
        embed.set_footer(text=f'Emoji limit: {ctx.guild.emoji_limit}')
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send(f'❌ Error: {str(e)}')

@bot.command(name='help_emoji', aliases=['ehelp'])
async def help_emoji(ctx):
    """
    Show help message for emoji commands
    """
    embed = discord.Embed(
        title='🎭 Emoji Copier Bot - Help',
        description='Copy emojis from other servers easily!',
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name='!copyemoji <emoji> [name]',
        value='Copy a single emoji\nAliases: !steal, !clone',
        inline=False
    )
    embed.add_field(
        name='!copyall [limit]',
        value='Copy multiple emojis (reply to a message)\nAliases: !stealall, !cloneall',
        inline=False
    )
    embed.add_field(
        name='!emojiinfo <emoji>',
        value='Get information about an emoji\nAlias: !einfo',
        inline=False
    )
    embed.add_field(
        name='!listemojis',
        value='List all server emojis\nAlias: !emojis',
        inline=False
    )
    
    embed.set_footer(text='Requires "Manage Emojis" permission')
    
    await ctx.send(embed=embed)

# Run the bot
if __name__ == '__main__':
    TOKEN = os.getenv('DISCORD_TOKEN')
    
    if not TOKEN:
        logger.error('DISCORD_TOKEN not found in environment variables!')
        print('Error: Please set DISCORD_TOKEN in .env file')
    else:
        try:
            bot.run(TOKEN)
        except discord.LoginFailure:
            logger.error('Invalid token provided!')
        except Exception as e:
            logger.error(f'Failed to start bot: {e}')