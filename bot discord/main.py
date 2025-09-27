import discord
from discord.ext import commands
import asyncio

TOKEN = "MTQxODI0NDgwMDA5NTg0NjYyMw.Gu0sUF.-HadFyUchuVoC_WlL-sYpxYMIXxRYWNGmu_m84"

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    synced = await bot.tree.sync()
    print(f"✅ {bot.user} sudah online! {len(synced)} command berhasil disinkronkan.")

async def main():
    async with bot:
        await bot.load_extension("syntax_command")  # load semua command dari syntax_command.py
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
