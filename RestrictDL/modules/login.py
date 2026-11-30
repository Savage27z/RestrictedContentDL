# Interactive credential collection intentionally disabled.
from pyrogram import filters
from RestrictDL import app

@app.on_message(filters.command(["login", "session"]))
async def login_disabled(client, message):
    await message.reply("Account login through this bot is disabled. Never send passwords or login codes to bots.")
