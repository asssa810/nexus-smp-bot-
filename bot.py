import os
import discord
from discord import app_commands
from discord.ext import commands

# 1. Setup Intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- CONFIGURATION ---
TOKEN = os.getenv("DISCORD_TOKEN", "YOUR_BOT_TOKEN")
SERVER_NAME = "Nexus SMP"
SERVER_IP = "NexusSmpPlay.xyz"

# Your Nexus SMP Channel IDs
WELCOME_CHANNEL_ID = 1575624320233898154
RULES_CHANNEL_ID = 1575797054138089562
STAFF_MOVEMENTS_CHANNEL_ID = 1575823636491804743

# Colors matching your Nexus SMP logo
NEXUS_CYAN = discord.Color.from_rgb(0, 229, 255)
NEXUS_PURPLE = discord.Color.from_rgb(157, 78, 221)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user} for {SERVER_NAME}!")


# --- FEATURE 1: AUTO-REPLY TO "IP" ---
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.content.strip().lower() == "ip":
        await message.reply(f"IP: `{SERVER_IP}`")

    await bot.process_commands(message)


# --- FEATURE 2: WELCOME MESSAGE ON MEMBER JOIN ---
@bot.event
async def on_member_join(member):
    welcome_channel = bot.get_channel(WELCOME_CHANNEL_ID)
    if not welcome_channel:
        return

    embed = discord.Embed(
        title=f"✦ WELCOME TO {SERVER_NAME.upper()}",
        description=(
            f"Welcome, {member.mention}!\n\n"
            f"Start here: <#{RULES_CHANNEL_ID}>"
        ),
        color=NEXUS_CYAN,
        timestamp=discord.utils.utcnow()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_footer(
        text=f"Member #{member.guild.member_count} • {SERVER_NAME}",
        icon_url=member.guild.icon.url if member.guild.icon else None
    )

    await welcome_channel.send(content=member.mention, embed=embed)


# --- FEATURE 3: /PROMOTE COMMAND WITH EMBED ---
@bot.tree.command(name="promote", description="Promote a staff member and log it")
@app_commands.checks.has_permissions(manage_roles=True)
async def promote(
    interaction: discord.Interaction,
    member: discord.Member,
    new_role: discord.Role,
    reason: str
):
    await member.add_roles(new_role)

    embed = discord.Embed(
        title="⬆️ Staff Promotion",
        color=NEXUS_PURPLE,
        timestamp=discord.utils.utcnow()
    )
    if interaction.guild.icon:
        embed.set_thumbnail(url=interaction.guild.icon.url)

    embed.add_field(name="Member", value=member.mention, inline=False)
    embed.add_field(name="New Role", value=new_role.mention, inline=False)
    embed.add_field(name="Promoted By", value=interaction.user.mention, inline=False)
    embed.add_field(name="Reason", value=reason, inline=False)
    embed.set_footer(text=f"{SERVER_NAME} Moderation")

    log_channel = bot.get_channel(STAFF_MOVEMENTS_CHANNEL_ID)
    if log_channel:
        await log_channel.send(content=member.mention, embed=embed)
        await interaction.response.send_message(
            f"Promoted {member.mention} to {new_role.mention}!",
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "Error: Could not find the staff-movements channel.",
            ephemeral=True
        )


bot.run(TOKEN)
