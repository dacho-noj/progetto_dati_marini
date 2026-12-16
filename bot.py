import os
import sqlite3
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import telebot
from bot_config import TELEGRAM_TOKEN
from config import SPOTS
from spot_evaluator import get_telegram_report

current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")

bot = telebot.TeleBot(TELEGRAM_TOKEN)

@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    bot.reply_to(
        message,
        "Ciao! Sono il tuo assistente di pesca per il Lazio.\n"
        "Comandi disponibili:\n"
        "/pesca - Bollettino mare e indice attività\n"
        "/cattura - Registra una nuova cattura"
    )

@bot.message_handler(commands=["pesca"])
def send_report(message):
    bot.reply_to(message, get_telegram_report(), parse_mode="Markdown")

# --- FLUSSO GUIDATO PER REGISTRARE UNA CATTURA ---

@bot.message_handler(commands=["cattura"])
def start_catch(message):
    spots_list = "\n".join([f"{s['id']}) {s['name']}" for s in SPOTS])
    msg = bot.reply_to(
        message,
        f"🎣 *Nuova cattura!*\nIn quale spot ti trovi? Rispondi con il numero:\n\n{spots_list}",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, process_spot_step)

def process_spot_step(message):
    try:
        spot_id = int(message.text.strip())
        valid_ids = [s["id"] for s in SPOTS]
        if spot_id not in valid_ids:
            raise ValueError
    except ValueError:
        msg = bot.reply_to(message, "❌ Numero non valido. Riprova inserendo solo il numero dello spot (es. 1):")
        bot.register_next_step_handler(msg, process_spot_step)
        return

    msg = bot.reply_to(message, "🐟 Che specie hai catturato? (es. Spigola, Sarago, Cappotto)")
    bot.register_next_step_handler(msg, process_species_step, spot_id)

def process_species_step(message, spot_id):
    species = message.text.strip()
    msg = bot.reply_to(message, "🧵 Che tecnica hai usato? (es. Spinning, Bolognese, Surfcasting)")
    bot.register_next_step_handler(msg, process_technique_step, spot_id, species)

def process_technique_step(message, spot_id, species):
    technique = message.text.strip()
    msg = bot.reply_to(message, "📝 Note aggiuntive? (es. peso, esca, oppure scrivi 'nessuna')")
    bot.register_next_step_handler(msg, save_catch_step, spot_id, species, technique)

def save_catch_step(message, spot_id, species, technique):
    notes = message.text.strip()
    now_dt = datetime.now(timezone.utc)
    catch_time_utc = now_dt.strftime("%Y-%m-%dT%H:00")
    catch_time_local = now_dt.astimezone(ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d %H:%M")

    with sqlite3.connect(path_db) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO catches (spot_id, catch_time_utc, catch_time_local, species, technique, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (spot_id, catch_time_utc, catch_time_local, species, technique, notes))

    spot_name = next((s["name"] for s in SPOTS if s["id"] == spot_id), "Spot")
    bot.reply_to(
        message,
        f"✅ *Cattura salvata nel diario!*\n"
        f"📍 {spot_name} ({catch_time_local})\n"
        f"🐟 {species} | 🧵 {technique}\n"
        f"📝 {notes}",
        parse_mode="Markdown"
    )

print("Bot avviato e in ascolto...")
bot.infinity_polling()
