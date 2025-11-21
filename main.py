import telebot
import requests

API_TOKEN = 'MY_TOKEN'
bot = telebot.TeleBot(API_TOKEN)

user_contexts = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я ваш Telegram бот.\n"
        "Доступные команды:\n"
        "/start - вывод всех доступных команд\n"
        "/model - выводит название используемой языковой модели\n"
        "/clear - очистить историю диалога\n"
        "Отправьте любое сообщение, и я отвечу с помощью LLM модели."
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['model'])
def send_model_name(message):
    try:
        response = requests.get('http://localhost:1234/v1/models', timeout=10)
        if response.status_code == 200:
            model_info = response.json()
            model_name = model_info['data'][0]['id']
            bot.reply_to(message, f"Используемая модель: {model_name}")
        else:
            bot.reply_to(message, 'Не удалось получить информацию о модели.')
    except:
        bot.reply_to(message, 'Ошибка подключения к LM Studio')

@bot.message_handler(commands=['clear'])
def clear_context(message):
    user_id = message.from_user.id
    user_contexts[user_id] = []
    bot.reply_to(message, "История диалога очищена!")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    
    if user_id not in user_contexts:
        user_contexts[user_id] = []
    
    user_contexts[user_id].append({"role": "user", "content": message.text})
    
    request = {
        "messages": user_contexts[user_id],
        "max_tokens": 500,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(
            'http://localhost:1234/v1/chat/completions',
            json=request,
            timeout=30
        )

        if response.status_code == 200:
            response_data = response.json()
            answer = response_data['choices'][0]['message']['content']
            
            # Добавляем ответ ассистента в историю
            user_contexts[user_id].append({"role": "assistant", "content": answer})
            
            bot.reply_to(message, answer)
        else:
            bot.reply_to(message, 'Ошибка модели')
            
    except Exception as e:
        bot.reply_to(message, 'Ошибка подключения')

if __name__ == '__main__':
    bot.polling(none_stop=True)