HRUMKA PREMIUM — стартовый Telegram-бот

Что умеет:
- /start — приветствие
- /profile — профиль, баланс и статус виртуальной Premium
- /premium — статус виртуальной Premium
- /stars — баланс виртуальных звёзд
- /grant USER_ID КОЛИЧЕСТВО — админ-команда начисления звёзд
- /grantpremium USER_ID ДНЕЙ — админ-команда выдачи виртуальной Premium

ВАЖНО:
Это внутренняя система виртуальных наград. Она НЕ выдаёт настоящую Telegram Premium
и НЕ создаёт настоящие Telegram Stars.

Запуск:
1. Установить Python 3.11 или новее.
2. Выполнить: pip install -r requirements.txt
3. Задать переменные окружения BOT_TOKEN и ADMIN_ID.
4. Запустить: python bot.py

Безопасность:
- Никогда не публикуй BOT_TOKEN и не отправляй его в чаты.
- Если токен попадал на скриншот или кому-то отправлялся, отзови его через BotFather
  командой /revoke и используй новый.
- ADMIN_ID — твой числовой Telegram user ID, не username.
