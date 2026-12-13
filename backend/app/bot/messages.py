WELCOME = (
    "Welcome to TONFi! 🤝\n\n"
    "🚀 Discover the revolutionary Mine-To-Earn app built on Telegram!\n\n"
    "Experience limitless opportunities for cloud mining Toncoin. Our infrastructure, "
    "powered by TON blockchain, ensures optimized transactions and reduced transfer fees.\n\n"
    "Complete missions, invite friends, rent additional mining power to earn even more.\n\n"
    "Don't miss the opportunity to increase your income and strive for financial independence with us! ⚡️💰🚀\n\n"
    "Tap Start App 👇"
)
INFO_URL = "https://telegra.ph/FAQ-Information---TONIFi-App-12-13"
PROOF_URL = "https://t.me/TonFiPayment"


def keyboard(webapp_url):
    return {"inline_keyboard": [
        [{"text": "🔥 Start App 🔥", "web_app": {"url": webapp_url}}],
        [{"text": "✅ Proof-of-Payment ✅", "url": PROOF_URL}],
        [{"text": "📘 Information 📘", "url": INFO_URL}],
    ]}
