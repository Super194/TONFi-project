WELCOME = (
    "Welcome to TonFi! 🎮\n\n"
    "🚀 A Mine-To-Earn game built on Telegram.\n\n"
    "⛏ Mine GRAM, complete missions, invite friends and rent demo mining power.\n\n"
    "can be deposited or withdrawn for real money.\n\n"
    "Tap Start App 👇"
)
INFO = (
    "ℹ️ TonFi is a mining project.\n\n"
    "• GRAM is a game currency without real value.\n"
    "• Deposits, withdrawals, payouts.\n"
    "• Invite friends to unlock bonuses (3 levels)."
)


def keyboard(webapp_url):
    return {"inline_keyboard": [
        [{"text": "🔥 Start App 🔥", "web_app": {"url": webapp_url}}],
        [{"text": "ℹ️ Information", "callback_data": "info"}],
    ]}
