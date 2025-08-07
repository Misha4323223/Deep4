"""
Обертка для интеграции моделей DeepPavlov
Поддерживает легкие русские модели для Replit
"""

import os
import logging
from typing import Dict, List, Optional, Any
import numpy as np

logger = logging.getLogger(__name__)

class DeepPavlovWrapper:
    """Обертка для работы с моделями DeepPavlov"""
    
    def __init__(self):
        self.models = {}
        self.model_configs = {
            'ner': 'ner_rus_convers_distilrubert_2L',
            'sentiment': 'rusentiment_convers_distilrubert_2L'
        }
        
    def get_model(self, model_type: str):
        """Получает модель с отложенной загрузкой"""
        if model_type not in self.models and model_type in self.model_configs:
            try:
                import os
                os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Принудительно используем CPU
                
                from deeppavlov import build_model
                logger.info(f"Загружаю модель {model_type} (CPU режим)...")
                
                # Используем простую модель без тяжелых зависимостей
                config = self.model_configs[model_type]
                if 'distilrubert' in config:
                    # Fallback на более простую модель
                    config = 'rusentiment_elmo_twitter'
                
                self.models[model_type] = build_model(
                    config,
                    download=True,
                    install=False  # Не устанавливаем дополнительные зависимости
                )
                logger.info(f"Модель {model_type} загружена!")
                
            except Exception as e:
                logger.warning(f"Не удалось загрузить DeepPavlov модель {model_type}: {e}")
                logger.info("Использую fallback режим")
                return None
                
        return self.models.get(model_type)
    
    def extract_entities(self, text: str) -> List[Dict]:
        """Извлечение именованных сущностей"""
        model = self.get_model('ner')
        if model is None:
            return self._fallback_ner(text)
            
        try:
            tokens, tags = model([text])
            entities = []
            
            current_entity = None
            for token, tag in zip(tokens[0], tags[0]):
                if tag.startswith('B-'):
                    if current_entity:
                        entities.append(current_entity)
                    current_entity = {
                        'text': token,
                        'label': tag[2:],
                        'start': 0,
                        'end': len(token)
                    }
                elif tag.startswith('I-') and current_entity:
                    current_entity['text'] += ' ' + token
                    current_entity['end'] += len(token) + 1
                else:
                    if current_entity:
                        entities.append(current_entity)
                        current_entity = None
                        
            if current_entity:
                entities.append(current_entity)
                
            return entities
            
        except Exception as e:
            logger.error(f"Ошибка NER: {e}")
            return self._fallback_ner(text)
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Анализ эмоциональной окраски текста"""
        model = self.get_model('sentiment')
        if model is None:
            return self._fallback_sentiment(text)
            
        try:
            result = model([text])
            sentiment = result[0] if result else 'neutral'
            
            sentiment_mapping = {
                'positive': {'label': 'positive', 'score': 0.8},
                'negative': {'label': 'negative', 'score': 0.8},
                'neutral': {'label': 'neutral', 'score': 0.6}
            }
            
            return sentiment_mapping.get(sentiment, {'label': 'neutral', 'score': 0.5})
            
        except Exception as e:
            logger.error(f"Ошибка анализа настроения: {e}")
            return self._fallback_sentiment(text)
    
    def _fallback_ner(self, text: str) -> List[Dict]:
        """Fallback NER на основе простых правил"""
        import re
        
        entities = []
        patterns = {
            'PERSON': r'\b[А-Я][а-я]+\s+[А-Я][а-я]+\b',
            'LOCATION': r'\b(?:Москва|Петербург|Россия|США|Европа|Азия)\b'
        }
        
        for label, pattern in patterns.items():
            for match in re.finditer(pattern, text):
                entities.append({
                    'text': match.group(),
                    'label': label,
                    'start': match.start(),
                    'end': match.end()
                })
                
        return entities
    
    def _fallback_sentiment(self, text: str) -> Dict[str, Any]:
        """Fallback анализ настроения"""
        positive_words = ['хорошо', 'отлично', 'прекрасно', 'замечательно']
        negative_words = ['плохо', 'ужасно', 'отвратительно', 'грустно']
        
        text_lower = text.lower()
        
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            return {'label': 'positive', 'score': 0.7}
        elif neg_count > pos_count:
            return {'label': 'negative', 'score': 0.7}
        else:
            return {'label': 'neutral', 'score': 0.6}

# Глобальный экземпляр обертки
deeppavlov_wrapper = DeepPavlovWrapper()