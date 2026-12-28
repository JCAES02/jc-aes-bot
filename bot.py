import os
from dotenv import load_dotenv
load_dotenv()
import discord
from discord.ext import commands
import pyttsx3
import time
import config
from datetime import timedelta
permisos = discord.Intents.default()
permisos.message_content = True
permisos.members = True
bot = commands.Bot(command_prefix="!", intents=permisos)

prohibidas = ["maldito", "pirobo", "hpta", "conchatumadre", "desgraciado", "vete al diablo", "care chimba", "gonorrea"]
ultimos_mensajes = {}
avisos = {}
silencios = {}
def limpiar(texto):
    texto = texto.lower()
    cambios = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "@": "a", "$": "s"}
    for numero, letra in cambios.items():
        texto = texto.replace(numero, letra)
    texto = texto.replace(" ", "").replace(".", "").replace("-", "").replace("_", "")
    limpio = ""
    for letra in texto:
        if not limpio or limpio[-1] != letra:
            limpio = limpio + letra
    return limpio
async def registrar(mensaje, motivo):
    registro = discord.utils.get(mensaje.guild.text_channels, name=config.CANAL_REGISTRO)
    if registro:
        await registro.send(f"{motivo}: {mensaje.author.name} en #{mensaje.channel.name} escribió: {mensaje.content}")
async def castigar(mensaje):
    if mensaje.author.guild_permissions.administrator:
        return
    autor = mensaje.author.id
    avisos[autor] = avisos.get(autor, 0) + 1
    if avisos[autor] >= 3:
        avisos[autor] = 0
        silencios[autor] = silencios.get(autor, 0) + 1
        minutos = [1, 15, 60][min(silencios[autor], 3) - 1]
        try:
            await mensaje.author.timeout(discord.utils.utcnow() + timedelta(minutes=minutos), reason="Infracciones repetidas")
            await mensaje.channel.send(f"{mensaje.author.mention}, silenciado {minutos} minutos por repetir")
            await registrar(mensaje, f"Silencio de {minutos} minutos")
        except discord.Forbidden:
            print("Sin permiso pa' silenciar a", mensaje.author.name)   
@bot.event                 
async def on_ready():
    print("Bot conectado como", bot.user)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def hola(ctx):
    await ctx.send("¡Hola, parcero! Bienvenido al directo")

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def redes(ctx):
    await ctx.send(config.REDES)
@bot.event
async def on_message(mensaje):
    if mensaje.author.bot:
        return
    if mensaje.guild is None:
        return
    es_admin = mensaje.author.guild_permissions.administrator
    ahora = time.time()
    autor = mensaje.author.id
    lista = ultimos_mensajes.get(autor, [])
    lista = [t for t in lista if ahora - t < 5]
    lista.append(ahora)
    ultimos_mensajes[autor] = lista
    if len(lista) > 5 and not es_admin:
        await mensaje.delete()
        if len(lista) == 6:
            await registrar(mensaje, "Spam")
            await mensaje.channel.send("Epa, despacio con el spam")
        return
    texto = limpiar(mensaje.content)
    for palabra in prohibidas:
        if limpiar(palabra) in texto:
            await registrar(mensaje, "Insulto")
            await mensaje.delete()
            await mensaje.channel.send("Epa, aquí no se permiten insultos")
            await castigar(mensaje)
            return
    if ("http" in texto or "www" in texto or "discordgg" in texto or ".com" in mensaje.content.lower() or ".net" in mensaje.content.lower() or ".gg/" in mensaje.content.lower() or "bit.ly" in mensaje.content.lower() or "t.me" in mensaje.content.lower() or ".es/" in mensaje.content.lower() or ".io/" in mensaje.content.lower() or ".xyz" in mensaje.content.lower() or "tinyurl" in texto) and not es_admin:
        await registrar(mensaje, "Enlace")
        await mensaje.delete()
        await mensaje.channel.send("Epa, aquí no se permiten enlaces")
        await castigar(mensaje)
        return
    if ("@everyone" in mensaje.content or "@here" in mensaje.content) and not es_admin:
        await registrar(mensaje, "Mención a todos")
        await mensaje.delete()
        await mensaje.channel.send("Epa, aquí no se menciona a todo el mundo")
        await castigar(mensaje)
        return
    if mensaje.content.startswith("!"):
        await bot.process_commands(mensaje)
        return
    if mensaje.content.strip():
        voz = pyttsx3.init()
        voz.say(mensaje.author.name + " ha dicho " + mensaje.content)
        voz.runAndWait()
@bot.event
async def on_member_join(miembro):
    canal = discord.utils.get(miembro.guild.text_channels, name=config.CANAL_BIENVENIDA)
    if canal:
        await canal.send(config.MENSAJE_BIENVENIDA.format(miembro=miembro.mention))
    registro = discord.utils.get(miembro.guild.text_channels, name=config.CANAL_REGISTRO)
    if registro:
        await registro.send(f"Entró al servidor: {miembro.name}")
@bot.event
async def on_member_remove(miembro):
    canal = discord.utils.get(miembro.guild.text_channels, name=config.CANAL_REGISTRO)
    if canal:
        await canal.send(f"Salió del servidor: {miembro.name}")
@bot.command()
@commands.has_permissions(administrator=True)
async def probar(ctx):
    await on_member_join(ctx.author)
@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def comandos(ctx):
    await ctx.send("Comandos: !hola, !redes, !comandos")
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"Epa, espera {error.retry_after:.0f} segundos")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("Epa, ese comando es solo pa' administradores")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send("Ese comando no existe. Escribe !comandos")
    else:
        print("Error:", error)
bot.run(os.getenv("TOKEN"))