import asyncio
import random
import aiohttp
from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9105557260:AAHdf_FrbjPjAjrg1o_rs_mkPRXdmqKmBo4"
CHANNEL_ID = "-1005720129292"  # Например: -1001234567890
# =============================================

DISCLAIMER = "\n\n<i>it's is demo text, not real send!</i>"

GRAM_MASTER_RAW = "0:b8ef4f77a17e5785bd31ba4da50abd91852f2b8febee57ad5ae16d941f93986f"

GRAM_ACTIVE_ACCOUNTS = [
    "EQB3ncyBUTjZUA5EnFKR5_EnOMI9V1tTEAAPaiU71gc4TiUt",
    "EQDa4VOnTYlLvDJ0gZjNYm5PXfSmmtL6Vs6A_CZEtXCNICq_",
    "EQC47093oX5Xhb0xuk2lCr2RhS8rj-vul61u4W2UH5ORmG_O"
]


def get_weighted_amount(min_small: int, max_small: int, min_large: int, max_large: int) -> int:
    category = random.choices(["small", "large"], weights=[5, 1], k=1)[0]
    if category == "small":
        return random.randint(min_small, max_small)
    return random.randint(min_large, max_large)


def generate_digits(length: int) -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(length))


async def fetch_real_gram_tx() -> tuple[str, str, str] | None:
    small_txs = []
    large_txs = []
    headers = {"Accept": "application/json"}

    async with aiohttp.ClientSession(headers=headers) as session:
        for account in GRAM_ACTIVE_ACCOUNTS:
            url = "/".join([
                "https:/",
                "tonapi.io",
                "v2",
                "accounts",
                account,
                "events?limit=100"
            ])
            try:
                async with session.get(url, timeout=12) as resp:
                    if resp.status != 200:
                        print(f"[TON API] Статус {resp.status} для {account[:8]}...")
                        continue

                    data = await resp.json()
                    events = data.get("events", [])

                    for ev in events:
                        ev_id = ev.get("event_id")
                        if not ev_id:
                            continue

                        for action in ev.get("actions", []):
                            act_type = action.get("type")

                            if act_type == "JettonTransfer":
                                transfer = action.get("JettonTransfer") or {}
                                jetton = transfer.get("jetton") or {}
                                if jetton.get("address") == GRAM_MASTER_RAW:
                                    raw_amt = transfer.get("amount")
                                    decimals = int(jetton.get("decimals", 9))
                                    if raw_amt:
                                        gram_val = int(raw_amt) / (10 ** decimals)
                                        if 2 <= gram_val <= 200:
                                            fmt = f"{gram_val:.2f}".rstrip("0").rstrip(".")
                                            if gram_val <= 20:
                                                small_txs.append((fmt, ev_id))
                                            else:
                                                large_txs.append((fmt, ev_id))

                            elif act_type == "JettonSwap":
                                swap = action.get("JettonSwap") or {}
                                j_in = swap.get("jetton_master_in") or {}
                                j_out = swap.get("jetton_master_out") or {}

                                raw_amt = None
                                decimals = 9
                                if j_in.get("address") == GRAM_MASTER_RAW:
                                    raw_amt = swap.get("amount_in")
                                    decimals = int(j_in.get("decimals", 9))
                                elif j_out.get("address") == GRAM_MASTER_RAW:
                                    raw_amt = swap.get("amount_out")
                                    decimals = int(j_out.get("decimals", 9))

                                if raw_amt:
                                    gram_val = int(raw_amt) / (10 ** decimals)
                                    if 2 <= gram_val <= 200:
                                        fmt = f"{gram_val:.2f}".rstrip("0").rstrip(".")
                                        if gram_val <= 20:
                                            small_txs.append((fmt, ev_id))
                                        else:
                                            large_txs.append((fmt, ev_id))

            except Exception as e:
                print(f"[TON API ERROR] {e}")

            if len(small_txs) >= 5:
                break

    chosen = None
    if small_txs and large_txs:
        pool = random.choices([small_txs, large_txs], weights=[5, 1], k=1)[0]
        chosen = random.choice(pool)
    elif small_txs:
        chosen = random.choice(small_txs)
    elif large_txs:
        chosen = random.choice(large_txs)

    if chosen:
        amount_str, ev_id = chosen
        link = "/".join(["https:/", "tonviewer.com", "transaction", ev_id])
        short_hash = f"{ev_id[:8]}...{ev_id[-8:]}"
        return amount_str, short_hash, link

    return None


async def deposit_worker(bot: Bot):
    while True:
        try:
            user_id = generate_digits(12)
            amount = get_weighted_amount(5, 16, 17, 120)

            text = (
                f"📥 <b>GRAM Deposit Received</b>\n\n"
                f"<blockquote>👤 <b>User:</b> <code>{user_id}</code>\n"
                f"💰 <b>Amount:</b> {amount} GRAM</blockquote>\n\n"
                f"🚀 Mining speed increased\n"
                f"💎 Balance successfully updated"
                f"{DISCLAIMER}"
            )

            await bot.send_message(
                chat_id=CHANNEL_ID,
                text=text,
                disable_web_page_preview=True
            )
            print(f"[DEPOSIT] User: {user_id} | Amount: {amount} GRAM")

        except Exception as e:
            print(f"[DEPOSIT ERROR] {e}")

        await asyncio.sleep(random.randint(5 * 60, 15 * 60))


async def send_withdrawal_completed(bot: Bot, payout_id: str, user_id: str, amount: str, tx_hash: str, link: str):
    await asyncio.sleep(random.randint(5 * 60, 10 * 60))

    try:
        text = (
            f"✅ <b>GRAM Withdrawal Completed</b>\n\n"
            f"<blockquote>🧾 <b>Payout ID:</b> #{payout_id}\n"
            f"👤 <b>User:</b> <code>{user_id}</code></blockquote>\n\n"
            f"<blockquote>💰 <b>Amount:</b> {amount} GRAM\n"
            f"🔑 <b>TX Hash:</b> <code>{tx_hash}</code></blockquote>\n\n"
            f"🔎 <b>View Transaction:</b>\n"
            f"{link}\n\n"
            f"🚀 Processing Complete\n"
            f"💎 Payment by TonFi"
            f"{DISCLAIMER}"
        )

        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=text,
            disable_web_page_preview=True
        )
        print(f"[WITHDRAW COMPLETED] ID: #{payout_id} | User: {user_id} | Amount: {amount} GRAM")

    except Exception as e:
        print(f"[WITHDRAW COMPLETED ERROR] {e}")


async def withdraw_worker(bot: Bot):
    while True:
        try:
            tx_data = await fetch_real_gram_tx()

            if tx_data:
                amount, tx_hash, link = tx_data
                payout_id = generate_digits(6)
                user_id = generate_digits(12)

                text = (
                    f"⏳ <b>Withdrawal Request Created</b>\n\n"
                    f"<blockquote>🧾 <b>Payout ID:</b> #{payout_id}\n"
                    f"👤 <b>User:</b> <code>{user_id}</code></blockquote>\n\n"
                    f"💰 <b>Amount:</b> {amount} GRAM\n\n"
                    f"⚡ Awaiting blockchain confirmation..."
                    f"{DISCLAIMER}"
                )

                await bot.send_message(
                    chat_id=CHANNEL_ID,
                    text=text,
                    disable_web_page_preview=True
                )
                print(f"[WITHDRAW REQUEST] ID: #{payout_id} | User: {user_id} | Amount: {amount} GRAM | Link: {link}")

                asyncio.create_task(
                    send_withdrawal_completed(bot, payout_id, user_id, amount, tx_hash, link)
                )
            else:
                print("[WITHDRAW SKIP] Не найдено свежих переводов GRAM 2-200, повтор через минуту...")
                await asyncio.sleep(60)
                continue

        except Exception as e:
            print(f"[WITHDRAW REQUEST ERROR] {e}")

        await asyncio.sleep(random.randint(5 * 60, 15 * 60))


async def main():
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    print("Бот запущен. Генерация депозитов и выводов GRAM активна...")
    await asyncio.gather(
        deposit_worker(bot),
        withdraw_worker(bot)
    )


if __name__ == "__main__":
    asyncio.run(main())
