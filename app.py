from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import os
import json
import time
import logging

# Импорт настоящего AI мозга
from ai_brain import RealAIBrain

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Создание экземпляра AI с обработкой ошибок
try:
    ai_brain = RealAIBrain()
    logger.info("🧠 НАСТОЯЩИЙ AI мозг с DeepPavlov готов к работе!")
except Exception as e:
    logger.error(f"Ошибка инициализации AI: {e}")
    # Fallback - создаем базовую версию
    class BasicAI:
        def generate_response(self, message, history=None):
            return {"text": "Система загружается. Попробуйте через минуту.", "confidence": 0.5}
        def get_status(self):
            return {
                "brain_active": False,
                "capabilities": ["Базовый режим"],
                "performance": {"conversation_length": 0}
            }
    ai_brain = BasicAI()

# HTML интерфейс
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DeepPavlov AI Chat</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh; display: flex; align-items: center; justify-content: center;
        }
        .container { 
            width: 90%; max-width: 800px; height: 85vh; background: white;
            border-radius: 15px; box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            display: flex; flex-direction: column; overflow: hidden;
        }
        .header { 
            background: linear-gradient(45deg, #4a90e2, #5ba7f7); color: white;
            padding: 20px; text-align: center; position: relative;
        }
        .status { 
            position: absolute; top: 15px; right: 20px; background: rgba(76, 175, 80, 0.3);
            padding: 5px 12px; border-radius: 15px; font-size: 12px;
        }
        .messages { 
            flex: 1; padding: 20px; overflow-y: auto; background: #f8f9fa;
        }
        .message { 
            margin-bottom: 15px; display: flex; animation: slideIn 0.3s ease-out;
        }
        @keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .message.user { justify-content: flex-end; }
        .bubble { 
            max-width: 75%; padding: 12px 18px; border-radius: 18px; word-wrap: break-word;
        }
        .message.user .bubble { 
            background: linear-gradient(45deg, #4a90e2, #5ba7f7); color: white;
        }
        .message.ai .bubble { 
            background: white; color: #333; border: 1px solid #e1e8ed;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }
        .input-area { 
            padding: 20px; background: white; border-top: 1px solid #e1e8ed;
            display: flex; gap: 10px;
        }
        input { 
            flex: 1; padding: 12px 16px; border: 2px solid #e1e8ed; border-radius: 25px;
            font-size: 16px; outline: none; transition: border-color 0.3s;
        }
        input:focus { border-color: #4a90e2; }
        button { 
            padding: 12px 24px; background: linear-gradient(45deg, #4a90e2, #5ba7f7);
            color: white; border: none; border-radius: 25px; cursor: pointer;
            transition: transform 0.2s;
        }
        button:hover { transform: scale(1.05); }
        button:disabled { opacity: 0.5; cursor: not-allowed; background: #ccc; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="status" id="status">🧠 Мыслящий AI</div>
            <h1>AI Chat</h1>
            <p>Настоящий мыслящий AI на основе DeepPavlov</p>
        </div>
        
        <div class="messages" id="messages">
            <div class="message ai">
                <div class="bubble">
                    Привет! Я настоящий мыслящий AI с собственным мозгом на основе компонентов DeepPavlov. 
                    Я анализирую эмоции, семантику и контекст для создания умных ответов!
                </div>
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="messageInput" placeholder="Напишите сообщение..." />
            <button onclick="sendMessage()" id="sendBtn">Отправить</button>
        </div>
    </div>

    <script>
        const messages = document.getElementById('messages');
        const input = document.getElementById('messageInput');
        const sendBtn = document.getElementById('sendBtn');
        const status = document.getElementById('status');
        
        function addMessage(content, isUser = false) {
            const div = document.createElement('div');
            div.className = `message ${isUser ? 'user' : 'ai'}`;
            div.innerHTML = `<div class="bubble">${content}</div>`;
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
        }
        
        async function sendMessage() {
            const message = input.value.trim();
            if (!message) return;
            
            addMessage(message, true);
            input.value = '';
            sendBtn.disabled = true;
            sendBtn.textContent = 'Думаю...';
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                
                const data = await response.json();
                
                // Показываем развернутый ответ с анализом
                let responseText = data.response;
                if (data.analysis) {
                    const emotion = data.analysis.emotion.emotion;
                    const confidence = (data.analysis.emotion.confidence * 100).toFixed(0);
                    const topic = data.analysis.topic;
                    const thinking = data.analysis.thinking_depth;
                    
                    responseText += `\n\n[🧠 Анализ: эмоция '${emotion}' (${confidence}%), тема '${topic}', глубина мышления: ${thinking}]`;
                }
                
                addMessage(responseText);
                status.textContent = `🧠 ${data.model} (${data.processing_time}ms)`;
                
            } catch (error) {
                addMessage('Ошибка: ' + error.message);
                status.textContent = '❌ Ошибка';
            }
            
            sendBtn.disabled = false;
            sendBtn.textContent = 'Отправить';
            input.focus();
        }
        
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
        
        input.focus();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({"error": "Сообщение не может быть пустым"}), 400
        
        # Генерируем ответ с помощью настоящего AI мозга
        start_time = time.time()
        result = ai_brain.generate_response(message)
        processing_time = int((time.time() - start_time) * 1000)
        
        response = {
            "response": result["text"],
            "conversation_id": f"conv_{int(time.time())}",
            "message_id": f"msg_{int(time.time())}",
            "analysis": result.get("analysis_used", {}),
            "processing_time": processing_time,
            "model": "RealAIBrain+DeepPavlov"
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Ошибка в /api/chat: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/status')
def status():
    ai_status = ai_brain.get_status()
    return jsonify({
        "ai_brain_active": ai_status["brain_active"],
        "models_loaded": ai_status["models_status"],
        "conversation_length": ai_status["performance"]["conversation_length"],
        "capabilities": ai_status["capabilities"],
        "version": "RealAIBrain+DeepPavlov v1.0"
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 Мыслящий AI Chat запущен на http://0.0.0.0:{port}")
    print(f"🧠 AI мозг активен: {ai_brain.get_status()['brain_active']}")
    print(f"🤖 Возможности: {', '.join(ai_brain.get_status()['capabilities'][:3])}...")
    print(f"📡 Сервер доступен по адресу: https://{os.environ.get('REPL_SLUG', 'your-repl')}.{os.environ.get('REPL_OWNER', 'username')}.repl.co")
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)