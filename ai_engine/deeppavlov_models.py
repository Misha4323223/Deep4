"""
DeepPavlov модели - обертки для работы с предобученными русскими моделями
Используются облегченные DistilRuBERT модели для работы в Replit
"""
import logging
import os
import json
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path

# Настройка логирования
logger = logging.getLogger(__name__)

# Глобальные флаги доступности
DEEPPAVLOV_AVAILABLE = False
MODELS_CACHE = {}

try:
    from deeppavlov import build_model
    from deeppavlov.core.commands.utils import expand_path
    DEEPPAVLOV_AVAILABLE = True
    logger.info("✅ DeepPavlov импортирован успешно!")
except ImportError as e:
    logger.error(f"❌ DeepPavlov недоступен: {e}")

class DeepPavlovWrapper:
    """
    Обертка для DeepPavlov моделей с кэшированием и fallback режимами
    """
    
    def __init__(self):
        self.models = {}
        self.model_configs = {
            # Легкие модели для Replit
            'ner': 'ner_rus_convers_distilrubert_2L',
            'sentiment': 'rusentiment_convers_distilrubert_2L', 
            'paraphraser': 'paraphraser_convers_distilrubert_2L',
            # Запасные модели если легкие не работают
            'ner_backup': 'ner_rus_bert',
            'sentiment_backup': 'rusentiment_convers_bert'
        }
        
        self.model_cache_path = Path('./models_cache')
        self.model_cache_path.mkdir(exist_ok=True)
        
        logger.info("🧠 DeepPavlov обертка инициализирована")

    def load_model(self, model_type: str, force_reload: bool = False) -> Optional[Any]:
        """
        Загружает модель DeepPavlov с кэшированием
        
        Args:
            model_type: Тип модели ('ner', 'sentiment', 'paraphraser')
            force_reload: Принудительная перезагрузка
            
        Returns:
            Загруженная модель или None при ошибке
        """
        if not DEEPPAVLOV_AVAILABLE:
            logger.warning(f"⚠️ DeepPavlov недоступен для {model_type}")
            return None
            
        if model_type in self.models and not force_reload:
            logger.info(f"📦 Модель {model_type} загружена из кэша")
            return self.models[model_type]
        
        config_name = self.model_configs.get(model_type)
        if not config_name:
            logger.error(f"❌ Неизвестный тип модели: {model_type}")
            return None
            
        try:
            logger.info(f"🔄 Загрузка модели {config_name}...")
            
            # Пытаемся загрузить основную модель
            model = build_model(config_name, download=True, install=True)
            self.models[model_type] = model
            
            logger.info(f"✅ Модель {config_name} успешно загружена!")
            return model
            
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки {config_name}: {e}")
            
            # Пытаемся загрузить backup модель
            backup_key = f"{model_type}_backup"
            if backup_key in self.model_configs:
                try:
                    backup_config = self.model_configs[backup_key]
                    logger.info(f"🔄 Попытка загрузить резервную модель {backup_config}...")
                    
                    model = build_model(backup_config, download=True, install=True)
                    self.models[model_type] = model
                    
                    logger.info(f"✅ Резервная модель {backup_config} загружена!")
                    return model
                    
                except Exception as backup_error:
                    logger.error(f"❌ Резервная модель тоже не загрузилась: {backup_error}")
            
            return None

    def predict_ner(self, text: str) -> List[Tuple[str, str]]:
        """
        Извлечение именованных сущностей из текста
        
        Args:
            text: Входной текст
            
        Returns:
            Список кортежей (сущность, тип)
        """
        model = self.load_model('ner')
        if not model:
            return self._fallback_ner(text)
            
        try:
            result = model([text])
            # result содержит tokens и tags
            tokens = result[0][0]  # Токены
            tags = result[1][0]    # BIO теги
            
            entities = []
            current_entity = ""
            current_type = ""
            
            for token, tag in zip(tokens, tags):
                if tag.startswith('B-'):
                    if current_entity:
                        entities.append((current_entity.strip(), current_type))
                    current_entity = token
                    current_type = tag[2:]
                elif tag.startswith('I-') and current_type:
                    current_entity += " " + token
                else:
                    if current_entity:
                        entities.append((current_entity.strip(), current_type))
                        current_entity = ""
                        current_type = ""
                        
            if current_entity:
                entities.append((current_entity.strip(), current_type))
                
            logger.info(f"🔍 NER извлечено {len(entities)} сущностей из текста")
            return entities
            
        except Exception as e:
            logger.error(f"❌ Ошибка NER предсказания: {e}")
            return self._fallback_ner(text)

    def predict_sentiment(self, text: str) -> Dict[str, float]:
        """
        Анализ тональности текста
        
        Args:
            text: Входной текст
            
        Returns:
            Словарь с тональностью и уверенностью
        """
        model = self.load_model('sentiment')
        if not model:
            return self._fallback_sentiment(text)
            
        try:
            result = model([text])
            # result обычно возвращает список предсказаний
            prediction = result[0] if isinstance(result, list) else result
            
            # Обработка различных форматов вывода DeepPavlov
            if isinstance(prediction, str):
                sentiment_map = {'positive': 0.8, 'negative': 0.2, 'neutral': 0.5}
                confidence = sentiment_map.get(prediction.lower(), 0.5)
                return {
                    'sentiment': prediction.lower(),
                    'confidence': confidence,
                    'scores': {prediction.lower(): confidence}
                }
            elif isinstance(prediction, dict):
                return prediction
            else:
                logger.warning(f"⚠️ Неожиданный формат предсказания: {type(prediction)}")
                return self._fallback_sentiment(text)
                
        except Exception as e:
            logger.error(f"❌ Ошибка анализа тональности: {e}")
            return self._fallback_sentiment(text)

    def predict_paraphrase(self, text1: str, text2: str) -> float:
        """
        Определение степени парафразирования между текстами
        
        Args:
            text1: Первый текст
            text2: Второй текст
            
        Returns:
            Оценка схожести (0-1)
        """
        model = self.load_model('paraphraser')
        if not model:
            return self._fallback_paraphrase(text1, text2)
            
        try:
            result = model([[text1, text2]])
            score = float(result[0]) if result else 0.0
            
            logger.info(f"🔗 Парафраз оценка: {score:.3f}")
            return score
            
        except Exception as e:
            logger.error(f"❌ Ошибка парафразирования: {e}")
            return self._fallback_paraphrase(text1, text2)

    def _fallback_ner(self, text: str) -> List[Tuple[str, str]]:
        """Fallback NER на основе регулярных выражений"""
        import re
        
        entities = []
        
        # Имена (заглавная буква + строчные)
        names = re.findall(r'\b[А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+)*\b', text)
        for name in names:
            if len(name) > 2:
                entities.append((name, 'PER'))
        
        # Города/места (можно расширить)
        locations = re.findall(r'\b(?:Москв[аеуы]|Петербург[аеу]|Екатеринбург[аеу]|Новосибирск[аеу]|Казан[иьы]|Ростов[аеу])\b', text, re.IGNORECASE)
        for loc in locations:
            entities.append((loc, 'LOC'))
            
        logger.info(f"🔄 Fallback NER: найдено {len(entities)} сущностей")
        return entities

    def _fallback_sentiment(self, text: str) -> Dict[str, float]:
        """Fallback анализ тональности на основе словарей"""
        
        positive_words = ['хорош', 'отличн', 'замечательн', 'прекрасн', 'велик', 'супер', 'класс']
        negative_words = ['плох', 'ужасн', 'отвратительн', 'гадк', 'противн', 'кошмар']
        
        text_lower = text.lower()
        
        pos_score = sum(1 for word in positive_words if word in text_lower)
        neg_score = sum(1 for word in negative_words if word in text_lower)
        
        if pos_score > neg_score:
            return {'sentiment': 'positive', 'confidence': 0.6, 'scores': {'positive': 0.6}}
        elif neg_score > pos_score:
            return {'sentiment': 'negative', 'confidence': 0.6, 'scores': {'negative': 0.6}}
        else:
            return {'sentiment': 'neutral', 'confidence': 0.5, 'scores': {'neutral': 0.5}}

    def _fallback_paraphrase(self, text1: str, text2: str) -> float:
        """Fallback парафразирование на основе пересечения слов"""
        
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
            
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        jaccard_score = intersection / union if union > 0 else 0.0
        return min(jaccard_score * 1.5, 1.0)  # Небольшое усиление

    def get_model_info(self) -> Dict[str, Any]:
        """Получение информации о загруженных моделях"""
        
        info = {
            'deeppavlov_available': DEEPPAVLOV_AVAILABLE,
            'loaded_models': list(self.models.keys()),
            'model_configs': self.model_configs,
            'cache_path': str(self.model_cache_path)
        }
        
        return info

    def clear_cache(self):
        """Очистка кэша моделей"""
        self.models.clear()
        logger.info("🗑️ Кэш моделей очищен")


# Глобальный экземпляр обертки
dp_wrapper = DeepPavlovWrapper()

# Удобные функции для быстрого доступа
def extract_entities(text: str) -> List[Tuple[str, str]]:
    """Извлечение именованных сущностей"""
    return dp_wrapper.predict_ner(text)

def analyze_sentiment(text: str) -> Dict[str, float]:
    """Анализ тональности"""
    return dp_wrapper.predict_sentiment(text)

def check_paraphrase(text1: str, text2: str) -> float:
    """Проверка парафразирования"""
    return dp_wrapper.predict_paraphrase(text1, text2)

def get_models_status() -> Dict[str, Any]:
    """Статус моделей"""
    return dp_wrapper.get_model_info()

if __name__ == "__main__":
    # Тестирование компонентов
    print("🧪 Тестирование DeepPavlov обертки...")
    
    test_text = "Владимир Путин прилетел в Москву вчера вечером"
    
    print(f"Тест NER: {extract_entities(test_text)}")
    print(f"Тест сентимент: {analyze_sentiment('Это отличный день!')}")
    print(f"Тест парафраз: {check_paraphrase('Привет мир', 'Здравствуй мир')}")
    print(f"Статус: {get_models_status()}")