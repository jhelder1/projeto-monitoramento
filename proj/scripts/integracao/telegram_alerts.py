
import os
import logging
from telegram import Bot
from telegram.error import TelegramError
from dotenv import load_dotenv

load_dotenv()

class TelegramAlerter:
    def __init__(self):
        self.bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.logger = logging.getLogger(__name__)

    async def send_alert(self, message, level='info'):
        """
        Envia alerta via Telegram
        level: 'info', 'warning', 'critical'
        """
        try:
            emoji = {
                'info': 'ℹ️',
                'warning': '⚠️',
                'critical': '🚨'
            }
            formatted_message = f"{emoji.get(level, 'ℹ️')} {message}"
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=formatted_message,
                parse_mode='HTML'
            )
            return True
        except TelegramError as e:
            self.logger.error(f"Erro ao enviar alerta Telegram: {e}")
            return False
