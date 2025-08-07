"""
Векторная память для семантического поиска диалогов
"""

import json
import logging
from typing import Dict, List, Optional, Any
import time
import numpy as np

logger = logging.getLogger(__name__)

class VectorMemory:
    """Система векторной памяти для семантического поиска"""
    
    def __init__(self):
        self.memory_storage = []
        self.context_history = []
        self.max_memory_size = 1000
        self.embedding_model = None
        
    def _get_embedder(self):
        """Получает модель для создания эмбеддингов"""
        if self.embedding_model is None:
            try:
                from sentence_transformers import SentenceTransformer
                # Используем легкую русскую модель
                self.embedding_model = SentenceTransformer('DeepPavlov/rubert-base-cased-sentence')
                logger.info("Модель эмбеддингов загружена")
            except Exception as e:
                logger.warning(f"Не удалось загрузить sentence-transformers: {e}")
                return None
                
        return self.embedding_model
    
    def add_context(self, user_message: str, ai_response: str, metadata: Dict = None):
        """Добавляет контекст в память"""
        try:
            embedder = self._get_embedder()
            
            if embedder:
                # Создаем эмбеддинг для пользовательского сообщения
                user_embedding = embedder.encode([user_message])[0]
                ai_embedding = embedder.encode([ai_response])[0]
            else:
                # Fallback - простое представление
                user_embedding = self._simple_embedding(user_message)
                ai_embedding = self._simple_embedding(ai_response)
            
            memory_entry = {
                'user_message': user_message,
                'ai_response': ai_response,
                'user_embedding': user_embedding.tolist() if hasattr(user_embedding, 'tolist') else user_embedding,
                'ai_embedding': ai_embedding.tolist() if hasattr(ai_embedding, 'tolist') else ai_embedding,
                'metadata': metadata or {},
                'timestamp': str(time.time())
            }
            
            self.memory_storage.append(memory_entry)
            
            # Ограничиваем размер памяти
            if len(self.memory_storage) > self.max_memory_size:
                self.memory_storage.pop(0)
                
            logger.info(f"Добавлен контекст в память: {len(self.memory_storage)} записей")
            
        except Exception as e:
            logger.error(f"Ошибка добавления в память: {e}")
    
    def find_similar(self, query: str, top_k: int = 5) -> List[Dict]:
        """Находит похожие контексты с множественными стратегиями поиска"""
        if not self.memory_storage:
            return []
            
        try:
            embedder = self._get_embedder()
            
            # Попытка использовать эмбеддинги
            if embedder:
                query_embedding = embedder.encode([query])[0]
            else:
                query_embedding = self._simple_embedding(query)
            
            similarities = []
            
            for entry in self.memory_storage:
                user_emb = np.array(entry['user_embedding'])
                similarity = self._cosine_similarity(query_embedding, user_emb)
                
                similarities.append({
                    'similarity': similarity,
                    'entry': entry
                })
            
            # Сортируем по похожести
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            
            return [item['entry'] for item in similarities[:top_k]]
            
        except Exception as e:
            logger.error(f"Ошибка поиска похожих контекстов: {e}")
            # Fallback - простой текстовый поиск
            return self._simple_text_search(query, top_k)
            
    def _simple_text_search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Простой поиск по ключевым словам для fallback режима"""
        query_words = set(query.lower().split())
        results = []
        
        for entry in self.memory_storage:
            user_words = set(entry['user_message'].lower().split())
            ai_words = set(entry['ai_response'].lower().split())
            
            # Считаем пересечение слов
            user_overlap = len(query_words.intersection(user_words))
            ai_overlap = len(query_words.intersection(ai_words))
            
            total_score = user_overlap + ai_overlap * 0.7
            
            if total_score > 0:
                results.append({
                    'entry': entry,
                    'score': total_score,
                    'user_message': entry['user_message'],
                    'ai_response': entry['ai_response']
                })
        
        # Сортируем по релевантности
        results.sort(key=lambda x: x['score'], reverse=True)
        return [item['entry'] for item in results[:top_k]]
    
    def get_recent_context(self, n: int = 3) -> List[Dict]:
        """Получает последние n контекстов"""
        return self.memory_storage[-n:] if self.memory_storage else []
    
    def _simple_embedding(self, text: str) -> np.ndarray:
        """Простое представление текста для fallback"""
        # Базовый TF-IDF подход
        words = text.lower().split()
        vocab = ['привет', 'как', 'дела', 'что', 'это', 'я', 'ты', 'мы', 'они', 'хорошо']
        
        vector = np.zeros(len(vocab))
        for i, word in enumerate(vocab):
            vector[i] = sum(1 for w in words if w == word)
            
        # Нормализация
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
        return vector
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Вычисляет косинусное сходство"""
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
                
            return dot_product / (norm1 * norm2)
            
        except Exception:
            return 0.0

# Глобальный экземпляр векторной памяти
vector_memory = VectorMemory()