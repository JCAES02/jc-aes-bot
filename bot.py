import os
from dotenv import load_dotenv
load_dotenv()
import discord
from discord.ext import commands
import pyttsx3
permisos = discord.Intents.default()
permisos.message_content = True
permisos.members = True
bot = commands.Bot(command_prefix="!", intents=permisos)

prohibidas = ["maldito", "pirobo", "hpta"]  

@bot.event
async def on_ready():
    print("Bot conectado como", bot.user)

@bot.command()
async def hola(ctx):
    await ctx.send("¡Hola, parcero! Bienvenido al directo")

@bot.command()
async def redes(ctx):
    await ctx.send("TikTok: @jc.aes.26 - Kick: JC_AES")
@bot.event
async def on_message(mensaje):
    if mensaje.author == bot.user:
        return
    if mensaje.content.startswith("!"):
        await bot.process_commands(mensaje)
        return
    texto = mensaje.content.lower()
    for palabra in prohibidas:
        if palabra in texto:
            await mensaje.delete()
            await mensaje.channel.send("Epa, aquí no se permiten insultos")
            return
    if ("http://" in texto or "https://" in texto or "discord.gg" in texto) and not mensaje.author.guild_permissions.administrator:
        await mensaje.delete()
        await mensaje.channel.send("Epa, aquí no se permiten enlaces")
        return
    voz = pyttsx3.init()
    voz.say(mensaje.author.name + " ha dicho " + mensaje.content)
    voz.runAndWait()
    await bot.process_commands(mensaje)
@bot.event
async def on_member_join(miembro):
        canal = discord.utils.get(miembro.guild.text_channels, name="general")
        if canal:
            await canal.send(f"¡Bienvenido, {miembro.mention}! Ponte cómodo, parcero")
@bot.command()
async def probar(ctx):
    await on_member_join(ctx.author)
@bot.command()
async def comandos(ctx):
    await ctx.send("Comandos: !hola, !redes, !comandos")
bot.run(os.getenv("TOKEN"))