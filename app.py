from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# ⚠️ استبدل هذا بالتوكن الجديد بعد إلغاء القديم
TOKEN = "8220757434:AAERBH3Psxt20SIRmmm6BIF3pPidFaXnuu8"
TELEGRAM_API = f"https://api.telegram.org/bot{TOKEN}"

def send_message(chat_id, text):
    """إرسال رسالة إلى مستخدم Telegram"""
    url = f"{TELEGRAM_API}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print(f"Error sending message: {e}")
        return None

@app.route('/')
def home():
    return "✅ البوت يعمل! Bot is running."

@app.route('/payment-callback', methods=['POST'])
def payment_callback():
    """استقبال إشعارات الدفع"""
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    status = data.get('status')
    chat_id = data.get('customer_chat_id')
    amount = data.get('amount')
    currency = data.get('currency')
    
    if status == 'success' and chat_id:
        message = f"""✅ <b>تم استلام الدفع بنجاح!</b>

💰 المبلغ: <code>{amount} {currency}</code>
📅 حالة العملية: ناجحة

شكراً لثقتك بنا! 🙏"""
        
        send_message(chat_id, message)
        return jsonify({"status": "sent", "chat_id": chat_id}), 200
    
    return jsonify({"status": "ignored"}), 200

@app.route('/send-test', methods=['GET'])
def send_test():
    """إرسال رسالة تجريبية"""
    chat_id = request.args.get('chat_id')
    if not chat_id:
        return jsonify({"error": "chat_id required"}), 400
    
    message = "🧪 هذه رسالة تجريبية من البوت!"
    result = send_message(chat_id, message)
    return jsonify(result)

@app.route('/set-webhook', methods=['GET'])
def set_webhook():
    """تفعيل webhook للبوت"""
    # استخدم ngrok للحصول على رابط عام
    webhook_url = request.args.get('url')
    if not webhook_url:
        return jsonify({"error": "Please provide ?url=YOUR_URL"}), 400
    
    url = f"{TELEGRAM_API}/setWebhook"
    payload = {"url": webhook_url}
    response = requests.post(url, json=payload)
    return jsonify(response.json())

@app.route('/webhook', methods=['POST'])
def telegram_webhook():
    """استقبال تحديثات Telegram"""
    data = request.get_json()
    
    if 'message' in data:
        chat_id = data['message']['chat']['id']
        text = data['message'].get('text', '')
        
        if text == '/start':
            reply = """👋 <b>مرحباً بك في بوت الدفع!</b>

يمكنك استخدام:
• إرسال رقم حسابك للدفع
• /help للمساعدة"""
            send_message(chat_id, reply)
        
        elif text == '/help':
            reply = """📖 <b>طريقة الاستخدام:</b>

1. أرسل رقم حسابك
2. ستصلك صفحة الدفع
3. بعد الدفع، ستصلك رسالة تأكيد"""
            send_message(chat_id, reply)
        
        else:
            reply = f"""📋 <b>تفاصيل الطلب:</b>

رقم الحساب: <code>{text}</code>
المبلغ: 20 شيكل

<a href='https://your-payment-page.com/pay?account={text}'>🔗 اضغط هنا للدفع</a>"""
            send_message(chat_id, reply)
    
    return "OK"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)