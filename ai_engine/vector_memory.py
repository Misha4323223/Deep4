"""
Векторная память для семантического поиска и хранения контекста диалогов
Использует эмбеддинги для поиска релевантной информации
"""
import logging
import json
import pickle
import numpy as np
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
from datetime import datetime, timedelta
import hashlib

logger = logging.getLogger(__name__)

# Проверка доступности эмбеддингов
EMBEDDINGS_AVAILABLE = False
try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    EMBEDDINGS_AVAILABLE = True
    logger.info("✅ Sentence transformers доступны")
except ImportError as e:
    logger.warning(f"⚠️ Sentence transformers недоступны: {e}")

class VectorMemory:
    """
    Векторная память для семантического хранения и поиска информации
    """
    
    def __init__(self, memory_path: str = "./memory_db"):
        self.memory_path = Path(memory_path)
        self.memory_path.mkdir(exist_ok=True)
        
        # Файлы для персистентного хранения
        self.embeddings_file = self.memory_path / "embeddings.pkl"
        self.contexts_file = self.memory_path / "contexts.json"
        self.metadata_file = self.memory_path / "metadata.json"
        
        # Внутреннее хранение
        self.embeddings = []      # Список векторов
        self.contexts = []        # Соответствующие тексты
        self.metadata = []        # Метаданные (время, тип, id)
        
        # Модель эмбеддингов
        self.embedder = None
        self._init_embedder()
        
        # Загрузка существующей памяти
        self._load_memory()
        
        # Настройки
        self.max_memory_size = 1000
        self.similarity_threshold = 0.5
        
        logger.info(f"🧠 Векторная память инициализирована: {len(self.contexts)} записей")

    def _init_embedder(self):
        """Инициализация модели эмбеддингов"""
        if not EMBEDDINGS_AVAILABLE:
            logger.warning("⚠️ Используется fallback для эмбеддингов")
            return
            
        try:
            # Используем легкую русскую модель
            model_name = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
            self.embedder = SentenceTransformer(model_name)
            logger.info(f"✅ Загружена модель эмбеддингов: {model_name}")
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки embedder: {e}")
            self.embedder = None

    def add_context(self, text: str, context_type: str = "conversation", 
                   metadata: Optional[Dict] = None) -> str:
        """
        Добавление контекста в векторную память
        
        Args:
            text: Текст для запоминания
            context_type: Тип контекста ('conversation', 'fact', 'query')
            metadata: Дополнительные метаданные
            
        Returns:
            ID добавленной записи
        """
        if not text or not text.strip():
            return ""
            
        # Создание уникального ID
        context_id = hashlib.md5(
            f"{text}_{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]
        
        # Создание эмбеддинга
        embedding = self._create_embedding(text)
        if embedding is None:
            logger.warning(f"⚠️ Не удалось создать эмбеддинг для: {text[:50]}...")
            return ""
        
        # Создание метаданных
        record_metadata = {
            'id': context_id,
            'type': context_type,
            'timestamp': datetime.now().isoformat(),
            'length': len(text),
            'hash': hashlib.md5(text.encode()).hexdigest()[:8]
        }
        
        if metadata:
            record_metadata.update(metadata)
        
        # Добавление в память
        self.embeddings.append(embedding)
        self.contexts.append(text)
        self.metadata.append(record_metadata)
        
        # Ограничение размера памяти
        self._trim_memory()
        
        # Сохранение
        self._save_memory()
        
        logger.info(f"💾 Добавлен контекст [{context_type}]: {text[:50]}...")
        return context_id

    def find_similar(self, query: str, top_k: int = 5, 
                    min_similarity: float = None) -> List[Dict[str, Any]]:
        """
        Поиск похожих контекстов
        
        Args:
            query: Поисковый запрос
            top_k: Количество результатов
            min_similarity: Минимальная схожесть
            
        Returns:
            Список найденных контекстов с метаданными
        """
        if not self.contexts:
            return []
            
        if min_similarity is None:
            min_similarity = self.similarity_threshold
            
        # Создание эмбеддинга запроса
        query_embedding = self._create_embedding(query)
        if query_embedding is None:
            return self._fallback_search(query, top_k)
        
        # Расчет схожести
        similarities = []
        for i, embedding in enumerate(self.embeddings):
            similarity = cosine_similarity([query_embedding], [embedding])[0][0]
            similarities.append((similarity, i))
        
        # Сортировка по схожести
        similarities.sort(reverse=True)
        
        # Фильтрация и формирование результатов
        results = []
        for similarity, idx in similarities[:top_k]:
            if similarity >= min_similarity:
                result = {
                    'text': self.contexts[idx],
                    'similarity': float(similarity),
                    'metadata': self.metadata[idx]
                }
                results.append(result)
        
        logger.info(f"🔍 Найдено {len(results)} похожих контекстов для: {query[:30]}...")
        return results

    def get_conversation_history(self, last_n: int = 10) -> List[Dict[str, Any]]:
        """
        Получение последней истории разговора
        
        Args:
            last_n: Количество последних записей
            
        Returns:
            Список записей разговора
        """
        conversation_records = [
            {
                'text': self.contexts[i],
                'metadata': self.metadata[i]
            }
            for i in range(len(self.contexts))
            if self.metadata[i].get('type') == 'conversation'
        ]
        
        # Сортировка по времени
        conversation_records.sort(
            key=lambda x: x['metadata'].get('timestamp', ''),
            reverse=True
        )
        
        return conversation_records[:last_n]

    def update_conversation_memory(self, user_message: str, ai_response: str):
        """
        Обновление памяти разговора
        
        Args:
            user_message: Сообщение пользователя
            ai_response: Ответ AI
        """
        # Добавляем сообщение пользователя
        self.add_context(
            text=user_message,
            context_type="conversation",
            metadata={
                'role': 'user',
                'conversation_turn': len([m for m in self.metadata if m.get('type') == 'conversation'])
            }
        )
        
        # Добавляем ответ AI
        self.add_context(
            text=ai_response,
            context_type="conversation", 
            metadata={
                'role': 'assistant',
                'conversation_turn': len([m for m in self.metadata if m.get('type') == 'conversation'])
            }
        )

    def add_knowledge(self, fact: str, topic: str = "general"):
        """
        Добавление фактической информации
        
        Args:
            fact: Факт для запоминания
            topic: Тема факта
        """
        self.add_context(
            text=fact,
            context_type="knowledge",
            metadata={
                'topic': topic,
                'source': 'manual'
            }
        )

    def _create_embedding(self, text: str) -> Optional[np.ndarray]:
        """Создание эмбеддинга для текста"""
        if not self.embedder:
            return self._fallback_embedding(text)
            
        try:
            embedding = self.embedder.encode([text])[0]
            return embedding
        except Exception as e:
            logger.error(f"❌ Ошибка создания эмбеддинга: {e}")
            return self._fallback_embedding(text)

    def _fallback_embedding(self, text: str) -> np.ndarray:
        """Fallback эмбеддинг на основе TF-IDF"""
        # Простое хэширование текста в вектор
        words = text.lower().split()
        vector = np.zeros(384)  # Размер как у sentence-transformers
        
        for i, word in enumerate(words[:50]):  # Максимум 50 слов
            word_hash = hash(word) % 384
            vector[word_hash] += 1.0 / (i + 1)  # Уменьшение веса с позицией
        
        # Нормализация
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
        return vector

    def _fallback_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Fallback поиск на основе пересечения слов"""
        query_words = set(query.lower().split())
        
        scores = []
        for i, text in enumerate(self.contexts):
            text_words = set(text.lower().split())
            intersection = len(query_words & text_words)
            union = len(query_words | text_words)
            
            if union > 0:
                jaccard_score = intersection / union
                scores.append((jaccard_score, i))
        
        scores.sort(reverse=True)
        
        results = []
        for score, idx in scores[:top_k]:
            if score > 0.1:  # Минимальный порог
                result = {
                    'text': self.contexts[idx],
                    'similarity': score,
                    'metadata': self.metadata[idx]
                }
                results.append(result)
        
        return results

    def _trim_memory(self):
        """Ограничение размера памяти"""
        if len(self.contexts) <= self.max_memory_size:
            return
            
        # Удаляем самые старые записи
        excess = len(self.contexts) - self.max_memory_size
        
        self.embeddings = self.embeddings[excess:]
        self.contexts = self.contexts[excess:]
        self.metadata = self.metadata[excess:]
        
        logger.info(f"🗑️ Удалено {excess} старых записей из памяти")

    def _save_memory(self):
        """Сохранение памяти в файлы"""
        try:
            # Сохранение эмбеддингов
            with open(self.embeddings_file, 'wb') as f:
                pickle.dump(self.embeddings, f)
            
            # Сохранение контекстов
            with open(self.contexts_file, 'w', encoding='utf-8') as f:
                json.dump(self.contexts, f, ensure_ascii=False, indent=2)
            
            # Сохранение метаданных
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения памяти: {e}")

    def _load_memory(self):
        """Загрузка памяти из файлов"""
        try:
            # Загрузка эмбеддингов
            if self.embeddings_file.exists():
                with open(self.embeddings_file, 'rb') as f:
                    self.embeddings = pickle.load(f)
            
            # Загрузка контекстов
            if self.contexts_file.exists():
                with open(self.contexts_file, 'r', encoding='utf-8') as f:
                    self.contexts = json.load(f)
            
            # Загрузка метаданных
            if self.metadata_file.exists():
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
                    
            logger.info(f"📚 Загружено из памяти: {len(self.contexts)} записей")
            
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки памяти: {e}")

    def clear_memory(self, memory_type: Optional[str] = None):
        """
        Очистка памяти
        
        Args:
            memory_type: Тип памяти для очистки или None для полной очистки
        """
        if memory_type is None:
            # Полная очистка
            self.embeddings.clear()
            self.contexts.clear()
            self.metadata.clear()
            logger.info("🗑️ Память полностью очищена")
        else:
            # Частичная очистка по типу
            indices_to_remove = [
                i for i, meta in enumerate(self.metadata)
                if meta.get('type') == memory_type
            ]
            
            for idx in reversed(indices_to_remove):
                self.embeddings.pop(idx)
                self.contexts.pop(idx)
                self.metadata.pop(idx)
            
            logger.info(f"🗑️ Очищены записи типа '{memory_type}': {len(indices_to_remove)} записей")
        
        self._save_memory()

    def get_memory_stats(self) -> Dict[str, Any]:
        """Получение статистики памяти"""
        stats = {
            'total_records': len(self.contexts),
            'embeddings_available': EMBEDDINGS_AVAILABLE,
            'memory_size_mb': sum(len(text.encode('utf-8')) for text in self.contexts) / 1024 / 1024,
            'types_distribution': {}
        }
        
        # Распределение по типам
        for meta in self.metadata:
            mem_type = meta.get('type', 'unknown')
            stats['types_distribution'][mem_type] = stats['types_distribution'].get(mem_type, 0) + 1
        
        return stats

# Глобальный экземпляр векторной памяти
vector_memory = VectorMemory()

# Удобные функции для быстрого доступа
def remember(text: str, context_type: str = "conversation") -> str:
    """Запомнить информацию"""
    return vector_memory.add_context(text, context_type)

def recall(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Вспомнить похожую информацию"""
    return vector_memory.find_similar(query, top_k)

def get_recent_conversation(last_n: int = 10) -> List[Dict[str, Any]]:
    """Получить недавний разговор"""
    return vector_memory.get_conversation_history(last_n)

if __name__ == "__main__":
    # Тестирование векторной памяти
    print("🧪 Тестирование векторной памяти...")
    
    # Добавление тестовых данных
    remember("Москва - столица России", "knowledge")
    remember("Сегодня хорошая погода", "conversation")
    remember("Пользователь спросил про DeepPavlov", "conversation")
    
    # Поиск
    results = recall("столица страны", top_k=3)
    for result in results:
        print(f"Найдено ({result['similarity']:.3f}): {result['text']}")
    
    print(f"Статистика: {vector_memory.get_memory_stats()}")