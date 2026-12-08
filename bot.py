import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
KANAL_URL = "https://t.me/marketindirimlerixx"

# 👇 SENİN GÖRSEL LİNKLERİN BURAYA EKLENDİ
SIPARIS_GORSELLERI = [
    "https://raw.githubusercontent.com/memduhkucuk7-max/marketindirimleri-bot/refs/heads/main/Screenshot_20261208_113627_Telegram.jpg",
    "https://raw.githubusercontent.com/memduhkucuk7-max/marketindirimleri-bot/refs/heads/main/Screenshot_20261208_113631_Telegram.jpg",
    "https://raw.githubusercontent.com/memduhkucuk7-max/marketindirimleri-bot/refs/heads/main/Screenshot_20261208_113634_Telegram.jpg",
    "https://raw.githubusercontent.com/memduhkucuk7-max/marketindirimleri-bot/refs/heads/main/Screenshot_20261208_113638_Telegram.jpg",
    # 5. görselin linkini buraya yapıştır (alt satırı kendi 5. görselinle değiştir)
    "https://raw.githubusercontent.com/memduhkucuk7-max/marketindirimleri-bot/refs/heads/main/Screenshot_20261208_113638_Telegram.jpg"
]

KATEGORILER = {
    "yemek": {
        "isim": "🍔 Yemek",
        "kuponlar": [
            "1) YS I Yemek'te Geçerli 450 TL'ye 400 TL İndirim I Seçili Restoranlarda Geçerli",
            "2) Trendyol I Yemek'te 550TL/400TL İndirim",
            "3) Trendyol I Getir I Yemek'te 200 TL AltLimitsiz İndirim",
            "4) Trendyol I Yemek'te 800TL/400TL İndirim",
            "5) Migros I Yemek'te 500TL/300 TL İndirim",
            "6) Migros I Yemek'te 600TL/400TL İndirim",
        ],
    },
    "market": {
        "isim": "🛒 Market",
        "kuponlar": [
            "1) YS I Market veya Mahalle'de 500 TL'ye 300 TL İndirim",
            "2) TY I Market'te Geçerli Flaş İndirimler",
            "3) MG I Hemen'de geçerli 600 TL'ye 300 TL İndirim",
            "4) MG I MONEY I Hemen'de geçerli 600'ye 200 TL İndirim",
            "5) MG I Sanalmarket'te geçerli 1250 TL'ye 300 TL İndirim",
            "6) MG I MONEY I Sanalmarket'te geçerli 1250 TL'ye 300 TL İndirim",
        ],
    },
    "ulasim": {
        "isim": "🚕 Ulaşım",
        "kuponlar": ["1) UBER I Yolculuğunuzda 450 TL İndirim"],
    },
}

def ana_menu():
    klavye = [
        [InlineKeyboardButton("🍔 Yemek", callback_data="kat_yemek")],
        [InlineKeyboardButton("🛒 Market", callback_data="kat_market")],
        [InlineKeyboardButton("🚕 Ulaşım", callback_data="kat_ulasim")],
        [InlineKeyboardButton("✅ Tamamlanmış Siparişler", callback_data="tamamlanmis_siparisler")],
    ]
    return InlineKeyboardMarkup(klavye)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hoşgeldiniz 👋\n\nLütfen indirim almak istediğiniz kategoriyi seçin:",
        reply_markup=ana_menu(),
    )

async def kategori_sec(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    kat_key = query.data.replace("kat_", "")
    kat = KATEGORILER.get(kat_key)
    if not kat:
        return
    klavye = []
    for kupon in kat["kuponlar"]:
        klavye.append([InlineKeyboardButton(kupon, callback_data="noop")])
        klavye.append([InlineKeyboardButton("👉 TIKLA", url=KANAL_URL)])
    klavye.append([InlineKeyboardButton("🔙 Ana Menü", callback_data="ana_menu")])
    await query.edit_message_text(
        f"{kat['isim']} kategorisindeki güncel kuponlar:\n\nAşağıdaki kuponun altındaki TIKLA butonuna basarak kanalımıza ulaşabilirsiniz.",
        reply_markup=InlineKeyboardMarkup(klavye),
    )

async def tamamlanmis_siparisler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("📦 Tamamlanmış siparişlerimiz aşağıdadır:")
    # Görselleri tek tek alt alta gönderir
    for link in SIPARIS_GORSELLERI:
        await query.message.reply_photo(photo=link)

async def ana_menu_don(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Hoşgeldiniz 👋\n\nLütfen indirim almak istediğiniz kategoriyi seçin:",
        reply_markup=ana_menu(),
    )

async def noop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(kategori_sec, pattern="^kat_"))
    app.add_handler(CallbackQueryHandler(tamamlanmis_siparisler, pattern="^tamamlanmis_siparisler$"))
    app.add_handler(CallbackQueryHandler(ana_menu_don, pattern="^ana_menu$"))
    app.add_handler(CallbackQueryHandler(noop, pattern="^noop$"))

    PORT = int(os.environ.get("PORT", 10000))
    RENDER_EXTERNAL_URL = os.environ.get("RENDER_EXTERNAL_URL")

    if RENDER_EXTERNAL_URL:
        webhook_url = f"{RENDER_EXTERNAL_URL}/{BOT_TOKEN}"
        logger.info(f"Webhook modunda başlatılıyor: {webhook_url}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=BOT_TOKEN,
            webhook_url=webhook_url,
            drop_pending_updates=True,
        )
    else:
        logger.info("Polling modunda başlatılıyor (yerel test).")
        app.run_polling()

if __name__ == "__main__":
    main()
