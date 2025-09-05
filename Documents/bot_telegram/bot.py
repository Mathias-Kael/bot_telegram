import sys, asyncio, logging, os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

load_dotenv()

# ======= CONFIG =======
TOKEN = os.getenv("TELEGRAM_TOKEN")
AGENCIA = "SubAgencia 201-103"

# Fix Windows event loop
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

logging.basicConfig(level=logging.INFO)

# ======= CALLBACK DATA (constantes) =======
CB_MENU = "menu"
CB_RES = "res"          # Últimos resultados
CB_RES_PREVIA = "res_prev"
CB_RES_PRIM_MAT = "res_prim_mat"
CB_RES_MAT_TRAD = "res_mat_trad"
CB_RES_MAT_PLUS = "res_mat_plus"
CB_RES_VESP = "res_vesp"
CB_RES_NOC_TRAD = "res_noc_trad"
CB_RES_NOC_PLUS = "res_noc_plus"

CB_HORARIOS = "hrs"
CB_CRONOGRAMA = "cronograma"
CB_POZOS = "pozos"
CB_EXTRA = "extra"
CB_TABLAS = "tablas"
CB_BACK = "back"

# ======= UI =======
def main_menu_kb():
    """Devuelve el teclado del menú principal."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎯 Últimos resultados", callback_data=CB_RES)],
        [InlineKeyboardButton("⏰ Horarios de apuestas", callback_data=CB_HORARIOS)],
        [InlineKeyboardButton("📅 Cronograma completo", callback_data=CB_CRONOGRAMA)],
        [InlineKeyboardButton("💰 Pozos actuales", callback_data=CB_POZOS)],
        [InlineKeyboardButton("🎉 Sorteos extraordinarios", callback_data=CB_EXTRA)],
        [InlineKeyboardButton("📋 Tablas de pagos", callback_data=CB_TABLAS)],
        [InlineKeyboardButton("💬 Contacte por Whatsapp", url="https://wa.me/543765029479")],
    ])

def resultados_menu_kb():
    """Devuelve el teclado del submenú de resultados."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌅 La Previa (10:30)", callback_data=CB_RES_PREVIA)],
        [InlineKeyboardButton("🌤️ Primera Matutina (12:15)", callback_data=CB_RES_PRIM_MAT)],
        [InlineKeyboardButton("☀️ Matutina Tradicional (15:00)", callback_data=CB_RES_MAT_TRAD)],
        [InlineKeyboardButton("☀️ Matutina Plus (15:00)", callback_data=CB_RES_MAT_PLUS)],
        [InlineKeyboardButton("🌇 Vespertina (18:00)", callback_data=CB_RES_VESP)],
        [InlineKeyboardButton("🌙 Nocturna Tradicional (21:15)", callback_data=CB_RES_NOC_TRAD)],
        [InlineKeyboardButton("🌙 Nocturna Plus (21:15)", callback_data=CB_RES_NOC_PLUS)],
        [InlineKeyboardButton("↩️ Volver al menú", callback_data=CB_BACK)],
    ])

# ======= HANDLERS =======
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú principal."""
    text = f"👋 ¡Hola! Soy el asistente de {AGENCIA}\n¿En qué te puedo ayudar hoy?"
    
    # Determina si se debe enviar un nuevo mensaje o reemplazar uno existente
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu_kb())
    elif update.callback_query:
        # Reemplaza el mensaje actual borrándolo y enviando uno nuevo
        await update.callback_query.message.delete()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu_kb())

async def on_button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Manejador para todos los botones de callback."""
    q = update.callback_query
    data = q.data
    await q.answer() # Confirmar que se recibió el callback

    # --- MENÚ PRINCIPAL ---
    if data == CB_HORARIOS:
        txt = (
            "⏰ *Horarios de Apuestas – SubAgencia 201-103*\n\n"
            "🌅 La Previa → sortea 10:30 ⏳ cierre 10:15\n"
            "🌤️ Primera Matutina → sortea 12:15 ⏳ cierre 12:00\n"
            "☀️ Matutina Tradicional → sortea 15:00 ⏳ cierre 14:45\n"
            "☀️ Matutina Plus → sortea 15:00 ⏳ cierre 14:45\n"
            "🌇 Vespertina → sortea 18:00 ⏳ cierre 17:45\n"
            "🌙 Nocturna Tradicional → sortea 21:15 ⏳ cierre 21:00\n"
            "🌙 Nocturna Plus → sortea 21:15 ⏳ cierre 21:00\n\n"
            "¿Querés recibir el *cronograma completo* de este mes?"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Sí, mostrar cronograma", callback_data=CB_CRONOGRAMA)],
            [InlineKeyboardButton("↩️ Volver al menú", callback_data=CB_BACK)],
        ])
        await q.message.delete()
        await q.message.reply_text(txt, reply_markup=kb, parse_mode="Markdown")

    elif data == CB_CRONOGRAMA:
        try:
            with open("cronograma.jpeg", "rb") as f:
                await q.message.delete()
                await q.message.reply_photo(
                    photo=f,
                    caption="📅 Cronograma completo (mes actual)",
                    reply_markup=main_menu_kb()
                )
        except FileNotFoundError:
            await q.message.delete()
            await q.message.reply_text(
                "⚠️ No se pudo encontrar el archivo `cronograma.jpeg`.",
                reply_markup=main_menu_kb()
            )

    elif data == CB_TABLAS:
        try:
            with open("tabla_pagos.jpeg", "rb") as f:
                await q.message.delete()
                await q.message.reply_photo(
                    photo=f,
                    caption="📋 Tabla de pagos oficial",
                    reply_markup=main_menu_kb()
                )
        except FileNotFoundError:
            await q.message.delete()
            await q.message.reply_text(
                "⚠️ No se pudo encontrar el archivo `tabla_pagos.jpeg`.",
                reply_markup=main_menu_kb()
            )

    elif data == CB_POZOS:
        await q.message.delete()
        await q.message.reply_text(
            "💰 Pozos (demo): Poceada $100M, Quini 6 $4500M",
            reply_markup=main_menu_kb()
        )

    elif data == CB_EXTRA:
        await q.message.delete()
        await q.message.reply_text(
            "🎉 Extra (demo): Matutina Extra paga x700",
            reply_markup=main_menu_kb()
        )

    # --- SUB-MENÚS Y VOLVER ---
    elif data == CB_RES:
        await q.message.delete()
        await q.message.reply_text(
            "Elegí el sorteo a consultar:",
            reply_markup=resultados_menu_kb()
        )

    elif data == CB_BACK or data == CB_MENU:
        await start(update, ctx)

    # --- RESULTADOS (LINKS) ---
    else:
        respuestas_resultados = {
            CB_RES_PREVIA:       "📊 La Previa: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-la-previa/",
            CB_RES_PRIM_MAT:     "📊 Primera Matutina: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-primera-matutina/",
            CB_RES_MAT_TRAD:     "📊 Matutina Tradicional: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-matutina/",
            CB_RES_MAT_PLUS:     "📊 Matutina Plus: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-matutina-plus/",
            CB_RES_VESP:         "📊 Vespertina: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-vespertina/",
            CB_RES_NOC_TRAD:     "📊 Nocturna Tradicional: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-nocturna/",
            CB_RES_NOC_PLUS:     "📊 Nocturna Plus: \nhttps://www.loteriademisiones.com.ar/portal/juegos/quiniela-nocturna-plus/",
        }
        msg = respuestas_resultados.get(data)
        await q.message.delete()
        if msg:
            await q.message.reply_text(msg, reply_markup=resultados_menu_kb())
        else:
            # Si no se reconoce el callback, vuelve al menú principal
            await q.message.reply_text("🤖 Opción no reconocida.", reply_markup=main_menu_kb())


# ======= BOOT =======
if __name__ == "__main__":
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    print("🚀 Bot corriendo. /start para probar.")
    app.run_polling()