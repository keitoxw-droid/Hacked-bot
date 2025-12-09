import discord
from discord.ext import commands
from PIL import Image
import imagehash
import aiohttp
import io
import os

# Le token est maintenant récupéré depuis les variables d'environnement !
TOKEN = os.environ['TOKEN']

# --- Chargement des images bannies ---
BANNED_HASHES = []

if os.path.isdir("banned_images"):
    for filename in os.listdir("banned_images"):
        if filename.lower().endswith((".png", ".jpg", ".jpeg")):
            img = Image.open(f"banned_images/{filename}")
            img_hash = imagehash.phash(img)
            BANNED_HASHES.append(img_hash)
else:
    print(⚠️ Le dossier 'banned_images' est introuvable !")

# --- Bot ---
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- Comparaison du pHash ---
def is_banned_image(img: Image.Image):
    img_hash = imagehash.phash(img)
    for banned_hash in BANNED_HASHES:
        distance = img_hash - banned_hash
        if distance < 5:  # tolérance
            return True
    return False

# --- Détection ---
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.attachments:
        for attachment in message.attachments:
            if attachment.content_type and attachment.content_type.startswith("image"):
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.get(attachment.url) as resp:
                            img_bytes = await resp.read()

                    img = Image.open(io.BytesIO(img_bytes))

                    if is_banned_image(img):
                        await message.author.ban(reason="Image interdite détectée")
                        await message.channel.send(f"🔨 **{message.author} a été banni (image détectée)**")
                        return

                except Exception as e:
                    print("Erreur :", e)

    await bot.process_commands(message)

bot.run(TOKEN)
