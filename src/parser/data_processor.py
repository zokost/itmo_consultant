"""
Обработчик данных магистерских программ
"""
import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import logging

@dataclass
class ProcessedProgram:
    """Обработанная информация о программе"""
    id: str
    name: str
    institute: str
    description: str
    keywords: List[str]
    career_paths: List[str]
    competencies: List[str]
    difficulty_level: str
    focus_areas: List[str]
    embedding_text: str

class DataProcessor:
    """Обработчик данных магистерских программ"""

    def __init__(self):
        self.stop_words = {
            'и', 'в', 'на', 'с', 'по', 'для', 'как', 'что', 'это', 'или', 
            'а', 'но', 'от', 'до', 'при', 'за', 'под', 'над', 'между'
        }
        self.tech_keywords = {
            'машинное обучение': ['ml', 'machine learning', 'алгоритм', 'модель'],
            'искусственный интеллект': ['ai', 'artificial intelligence', 'нейросеть'],
            'анализ данных': ['data science', 'аналитика', 'данные', 'статистика'],
            'программирование': ['python', 'programming', 'код', 'разработка'],
            'продуктовый менеджмент': ['product management', 'продукт', 'pm']
        }

    def extract_keywords(self, text: str) -> List[str]:
        """Извлекает ключевые слова из текста"""
        if not text:
            return []

        clean_text = re.sub(r'[^а-яёa-z\s]', ' ', text.lower())
        words = clean_text.split()

        keywords = [word for word in words 
                   if len(word) > 3 and word not in self.stop_words]

        tech_terms = []
        for category, terms in self.tech_keywords.items():
            for term in terms:
                if term in text.lower():
                    tech_terms.append(category)

        return list(set(keywords + tech_terms))

    def determine_difficulty_level(self, program_data: Dict[str, Any]) -> str:
        """Определяет уровень сложности программы"""
        description = program_data.get('description', '').lower()
        name = program_data.get('name', '').lower()

        if 'продукт' in name or 'менеджмент' in description:
            return "бизнес-ориентированный"
        elif 'исследован' in description or 'научн' in description:
            return "продвинутый"
        else:
            return "базовый"

    def extract_focus_areas(self, program_data: Dict[str, Any]) -> List[str]:
        """Определяет области фокуса программы"""
        focus_areas = []

        text = f"{program_data.get('description', '')} {program_data.get('name', '')}"
        text = text.lower()

        focus_mapping = {
            'машинное обучение': ['машинн', 'ml', 'модел', 'алгоритм'],
            'продуктовый менеджмент': ['продукт', 'менеджмент', 'управлен'],
            'исследования': ['исследован', 'научн', 'статьи'],
            'бизнес': ['бизнес', 'стратег', 'коммерц']
        }

        for area, keywords in focus_mapping.items():
            if any(keyword in text for keyword in keywords):
                focus_areas.append(area)

        return focus_areas or ['общее направление']

    def process_programs(self, raw_programs: List[Dict[str, Any]]) -> List[ProcessedProgram]:
        """Обрабатывает сырые данные программ"""
        processed_programs = []

        for i, program_data in enumerate(raw_programs):
            try:
                program_id = f"program_{i}"

                full_text = f"{program_data.get('description', '')} {' '.join(program_data.get('career_paths', []))}"
                keywords = self.extract_keywords(full_text)

                difficulty = self.determine_difficulty_level(program_data)
                focus_areas = self.extract_focus_areas(program_data)

                embedding_text = self.create_embedding_text(program_data, keywords, focus_areas)

                processed_program = ProcessedProgram(
                    id=program_id,
                    name=program_data.get('name', ''),
                    institute=program_data.get('institute', ''),
                    description=program_data.get('description', ''),
                    keywords=keywords,
                    career_paths=program_data.get('career_paths', []),
                    competencies=program_data.get('competencies', []),
                    difficulty_level=difficulty,
                    focus_areas=focus_areas,
                    embedding_text=embedding_text
                )

                processed_programs.append(processed_program)

            except Exception as e:
                print(f"Ошибка при обработке программы {i}: {e}")
                continue

        return processed_programs

    def create_embedding_text(self, program_data: Dict[str, Any], 
                            keywords: List[str], focus_areas: List[str]) -> str:
        """Создает объединенный текст для создания эмбеддингов"""
        parts = [
            program_data.get('name', ''),
            program_data.get('description', ''),
            ' '.join(program_data.get('career_paths', [])),
            ' '.join(keywords),
            ' '.join(focus_areas)
        ]

        return ' '.join(filter(None, parts))
