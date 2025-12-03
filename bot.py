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

@bot.command(name='servers', aliases=['serverlist', 'guilds'])
async def list_servers(ctx):
    """
    List all servers the bot is in
    Usage: !servers
    """
    try:
        guilds = bot.guilds
        
        if not guilds:
            await ctx.send('❌ Bot is not in any servers!')
            return
        
        # Create pages if there are many servers
        servers_per_page = 10
        pages = [guilds[i:i + servers_per_page] for i in range(0, len(guilds), servers_per_page)]
        
        for page_num, page in enumerate(pages, 1):
            embed = discord.Embed(
                title=f'🌐 Servers (Page {page_num}/{len(pages)})',
                description=f'Total servers: {len(guilds)}',
                color=discord.Color.blue()
            )
            
            for guild in page:
                emoji_count = len(guild.emojis)
                embed.add_field(
                    name=f'{guild.name}',
                    value=f'ID: `{guild.id}`\nEmojis: {emoji_count}',
                    inline=True
                )
            
            embed.set_footer(text='Use !serveremojis <server_id> to view emojis')
            await ctx.send(embed=embed)
        
        logger.info(f'{ctx.author} listed all servers')
        
    except Exception as e:
        await ctx.send(f'❌ Error: {str(e)}')
        logger.error(f'Error in list_servers: {e}', exc_info=True)

@bot.command(name='serveremojis', aliases=['semojis', 'servere'])
async def server_emojis(ctx, server_id: int = None):
    """
    View all emojis from a specific server
    Usage: !serveremojis <server_id>
    Example: !serveremojis 1234567890
    """
    try:
        # If no server ID provided, show current server
        if server_id is None:
            server_id = ctx.guild.id
        
        # Find the guild
        guild = bot.get_guild(server_id)
        
        if not guild:
            await ctx.send('❌ Bot is not in that server or invalid server ID!')
            return
        
        emojis = guild.emojis
        
        if not emojis:
            await ctx.send(f'❌ {guild.name} has no custom emojis!')
            return
        
        # Separate static and animated
        static_emojis = [e for e in emojis if not e.animated]
        animated_emojis = [e for e in emojis if e.animated]
        
        embed = discord.Embed(
            title=f'😀 {guild.name} Emojis',
            description=f'Server ID: `{guild.id}`\nTotal: {len(emojis)} | Static: {len(static_emojis)} | Animated: {len(animated_emojis)}',
            color=discord.Color.green()
        )
        
        # Show emojis (limit to prevent message too long)
        if static_emojis:
            static_text = ' '.join([str(e) for e in static_emojis[:50]])
            if len(static_emojis) > 50:
                static_text += f'\n... and {len(static_emojis) - 50} more'
            embed.add_field(name='Static Emojis', value=static_text, inline=False)
        
        if animated_emojis:
            animated_text = ' '.join([str(e) for e in animated_emojis[:50]])
            if len(animated_emojis) > 50:
                animated_text += f'\n... and {len(animated_emojis) - 50} more'
            embed.add_field(name='Animated Emojis', value=animated_text, inline=False)
        
        embed.set_footer(text='Use !copyemoji <emoji> or !copyfromserver <server_id> <emoji_name>')
        
        await ctx.send(embed=embed)
        logger.info(f'{ctx.author} viewed emojis from {guild.name}')
        
    except ValueError:
        await ctx.send('❌ Invalid server ID! Server ID must be a number.')
    except Exception as e:
        await ctx.send(f'❌ Error: {str(e)}')
        logger.error(f'Error in server_emojis: {e}', exc_info=True)

@bot.command(name='copyfromserver', aliases=['copyserver', 'stealserver'])
@commands.has_permissions(manage_emojis=True)
@commands.bot_has_permissions(manage_emojis=True)
async def copy_from_server(ctx, server_id: int, emoji_name: str, new_name: str = None):
    """
    Copy an emoji from another server by name
    Usage: !copyfromserver <server_id> <emoji_name> [new_name]
    Example: !copyfromserver 1234567890 cool_emoji my_emoji
    """
    try:
        # Find source server
        source_guild = bot.get_guild(server_id)
        
        if not source_guild:
            await ctx.send('❌ Bot is not in that server or invalid server ID!')
            return
        
        # Find emoji in source server
        emoji = discord.utils.get(source_guild.emojis, name=emoji_name)
        
        if not emoji:
            await ctx.send(f'❌ Emoji `{emoji_name}` not found in {source_guild.name}!')
            await ctx.send('💡 Tip: Use !serveremojis <server_id> to see available emojis')
            return
        
        # Use new name if provided, otherwise keep original
        final_name = new_name if new_name else emoji.name
        
        await ctx.send(f'🔄 Copying emoji `{emoji.name}` from **{source_guild.name}**...')
        
        # Download emoji
        emoji_bytes = await emoji.read()
        
        # Check emoji slots
        emoji_limit = ctx.guild.emoji_limit
        current_emojis = len([e for e in ctx.guild.emojis if e.animated == emoji.animated])
        
        if current_emojis >= emoji_limit:
            await ctx.send(f'❌ Your server has reached the emoji limit ({emoji_limit})!')
            return
        
        # Create emoji in target server
        new_emoji = await ctx.guild.create_custom_emoji(
            name=final_name,
            image=emoji_bytes,
            reason=f'Copied from {source_guild.name} by {ctx.author}'
        )
        
        embed = discord.Embed(
            title='✅ Emoji Copied Successfully!',
            color=discord.Color.green()
        )
        embed.add_field(name='Emoji', value=str(new_emoji), inline=True)
        embed.add_field(name='Name', value=f'`{new_emoji.name}`', inline=True)
        embed.add_field(name='From Server', value=source_guild.name, inline=True)
        embed.add_field(name='Animated', value='Yes' if emoji.animated else 'No', inline=True)
        
        await ctx.send(embed=embed)
        logger.info(f'{ctx.author} copied emoji {new_emoji.name} from {source_guild.name} to {ctx.guild.name}')
        
    except discord.Forbidden:
        await ctx.send('❌ I don\'t have permission to manage emojis in this server!')
    except discord.HTTPException as e:
        await ctx.send(f'❌ Failed to create emoji: {str(e)}')
        logger.error(f'HTTPException: {e}')
    except ValueError:
        await ctx.send('❌ Invalid server ID! Server ID must be a number.')
    except Exception as e:
        await ctx.send(f'❌ An error occurred: {str(e)}')
        logger.error(f'Error in copy_from_server: {e}', exc_info=True)

@bot.command(name='copyallserver', aliases=['cloneserver', 'stealallserver'])
@commands.has_permissions(manage_emojis=True, administrator=True)
@commands.bot_has_permissions(manage_emojis=True)
async def copy_all_from_server(ctx, server_id: int, limit: int = 10):
    """
    Copy multiple emojis from another server
    Usage: !copyallserver <server_id> [limit]
    Example: !copyallserver 1234567890 5
    """
    try:
        # Find source server
        source_guild = bot.get_guild(server_id)
        
        if not source_guild:
            await ctx.send('❌ Bot is not in that server or invalid server ID!')
            return
        
        emojis = source_guild.emojis
        
        if not emojis:
            await ctx.send(f'❌ {source_guild.name} has no custom emojis!')
            return
        
        # Limit number of emojis to copy
        emojis_to_copy = emojis[:limit]
        
        await ctx.send(f'🔄 Copying {len(emojis_to_copy)} emoji(s) from **{source_guild.name}**...')
        
        success_count = 0
        fail_count = 0
        failed_names = []
        
        for emoji in emojis_to_copy:
            try:
                # Check if emoji already exists
                existing = discord.utils.get(ctx.guild.emojis, name=emoji.name)
                if existing:
                    failed_names.append(f'{emoji.name} (already exists)')
                    fail_count += 1
                    continue
                
                # Download and create emoji
                emoji_bytes = await emoji.read()
                await ctx.guild.create_custom_emoji(
                    name=emoji.name,
                    image=emoji_bytes,
                    reason=f'Bulk copied from {source_guild.name} by {ctx.author}'
                )
                success_count += 1
                
            except discord.HTTPException as e:
                failed_names.append(f'{emoji.name} ({str(e)[:30]})')
                fail_count += 1
                logger.error(f'Failed to copy {emoji.name}: {e}')
            except Exception as e:
                failed_names.append(f'{emoji.name} (error)')
                fail_count += 1
                logger.error(f'Error copying {emoji.name}: {e}')
        
        # Result embed
        embed = discord.Embed(
            title='📊 Bulk Copy Results',
            color=discord.Color.green() if success_count > 0 else discord.Color.red()
        )
        embed.add_field(name='✅ Successful', value=str(success_count), inline=True)
        embed.add_field(name='❌ Failed', value=str(fail_count), inline=True)
        embed.add_field(name='Source Server', value=source_guild.name, inline=False)
        
        if failed_names and len(failed_names) <= 10:
            embed.add_field(
                name='Failed Emojis',
                value='\n'.join(failed_names),
                inline=False
            )
        
        await ctx.send(embed=embed)
        logger.info(f'{ctx.author} bulk copied {success_count} emojis from {source_guild.name}')
        
    except ValueError:
        await ctx.send('❌ Invalid server ID! Server ID must be a number.')
    except Exception as e:
        await ctx.send(f'❌ An error occurred: {str(e)}')
        logger.error(f'Error in copy_all_from_server: {e}', exc_info=True)

@bot.command(name='copyemoji', aliases=['steal', 'clone'])
@commands.has_permissions(manage_emojis=True)
@commands.bot_has_permissions(manage_emojis=True)
async def copy_emoji(ctx, emoji: str, name: str = None):
    """
    Copy an emoji to your server (works with emoji from any server)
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
        description='Copy emojis from other servers the bot is in!',
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name='📋 Browse Servers',
        value='`!servers` - List all servers bot is in\n`!serveremojis <id>` - View emojis from a server',
        inline=False
    )
    
    embed.add_field(
        name='📥 Copy from Other Servers',
        value='`!copyfromserver <server_id> <emoji_name> [new_name]`\n`!copyallserver <server_id> [limit]`',
        inline=False
    )
    
    embed.add_field(
        name='📝 Regular Copy Commands',
        value='`!copyemoji <emoji> [name]` - Copy any emoji\n`!copyall [limit]` - Copy from message (reply)',
        inline=False
    )
    
    embed.add_field(
        name='ℹ️ Info Commands',
        value='`!emojiinfo <emoji>` - Get emoji details\n`!listemojis` - List current server emojis',
        inline=False
    )
    
    embed.set_footer(text='Requires "Manage Emojis" permission | Bot must be in both servers')
    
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