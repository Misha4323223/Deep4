#!/usr/bin/env python3
"""
Стартер для комплексной AI системы
Запускает одновременно Python Flask (AI Brain) и TypeScript Express (API)
"""

import subprocess
import sys
import time
import signal
import os
from threading import Thread

class AISystemStarter:
    def __init__(self):
        self.flask_process = None
        self.node_process = None
        
    def start_flask_server(self):
        """Запуск Python Flask AI Brain сервера"""
        print("🧠 Запускаю Python AI Brain сервер...")
        try:
            self.flask_process = subprocess.Popen([
                sys.executable, "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
            universal_newlines=True, bufsize=1)
            
            # Читаем и показываем вывод Flask
            for line in self.flask_process.stdout:
                print(f"[Python AI] {line.strip()}")
                if "Мыслящий AI Chat запущен" in line:
                    print("✅ Python AI Brain готов!")
                    break
        except Exception as e:
            print(f"❌ Ошибка запуска Python AI: {e}")
    
    def start_node_server(self):
        """Запуск TypeScript Express API сервера"""
        print("🔗 Запускаю TypeScript API сервер...")
        try:
            # Ждем немного, чтобы Flask успел запуститься
            time.sleep(2)
            
            self.node_process = subprocess.Popen([
                "npm", "run", "dev"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            universal_newlines=True, bufsize=1)
            
            # Читаем и показываем вывод Node
            for line in self.node_process.stdout:
                print(f"[TypeScript] {line.strip()}")
                if "AI Chat API Server запущен" in line:
                    print("✅ TypeScript API готов!")
                    break
        except Exception as e:
            print(f"❌ Ошибка запуска TypeScript API: {e}")
    
    def start_system(self):
        """Запуск полной AI системы"""
        print("🚀 Запускаю комплексную AI систему...")
        print("   Python AI Brain (порт 5000) + TypeScript API (порт 3001)")
        
        # Запускаем серверы в отдельных потоках
        flask_thread = Thread(target=self.start_flask_server, daemon=True)
        node_thread = Thread(target=self.start_node_server, daemon=True)
        
        flask_thread.start()
        node_thread.start()
        
        # Ждем запуска
        flask_thread.join(timeout=10)
        node_thread.join(timeout=10)
        
        print("\n🎯 AI система запущена:")
        print("   🧠 Python AI Brain: http://localhost:5000")
        print("   🔗 TypeScript API: http://localhost:3001") 
        print("   📱 Веб-интерфейс: http://localhost:3001")
        print("\n💡 TypeScript API автоматически связан с Python AI Brain!")
        print("   Все запросы к /api/chat будут обрабатываться настоящим AI мозгом")
        
        try:
            # Держим процессы живыми
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.cleanup()
    
    def cleanup(self):
        """Завершение всех процессов"""
        print("\n🛑 Завершаю AI систему...")
        if self.flask_process:
            self.flask_process.terminate()
        if self.node_process:
            self.node_process.terminate()
        print("✅ Все процессы завершены")

if __name__ == "__main__":
    starter = AISystemStarter()
    starter.start_system()