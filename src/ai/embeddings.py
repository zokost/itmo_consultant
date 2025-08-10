
"""
Модуль для создания эмбеддингов текста
"""
from typing import List, Dict, Any, Optional
import numpy as np
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

class EmbeddingService:
    """Сервис для создания эмбеддингов"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = None
        self.model_name = model_name
        self._initialize_model()

    def _initialize_model(self):
        """Инициализация модели эмбеддингов"""
        if SentenceTransformer:
            try:
                self.model = SentenceTransformer(self.model_name)
                print(f"Загружена модель эмбеддингов: {self.model_name}")
            except Exception as e:
                print(f"Не удалось загрузить модель эмбеддингов: {e}")
                self.model = None
        else:
            print("sentence-transformers не установлен, используется простое TF-IDF")

    def create_embeddings(self, texts: List[str]) -> Optional[np.ndarray]:
        """Создает эмбеддинги для списка текстов"""
        if not texts:
            return None

        if self.model:
            try:
                embeddings = self.model.encode(texts)
                return np.array(embeddings)
            except Exception as e:
                print(f"Ошибка при создании эмбеддингов: {e}")
                return None
        else:
            return self._create_tfidf_embeddings(texts)

    def _create_tfidf_embeddings(self, texts: List[str]) -> np.ndarray:
        """Fallback TF-IDF эмбеддинги"""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer

            vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
            embeddings = vectorizer.fit_transform(texts)
            return embeddings.toarray()
        except Exception as e:
            print(f"Ошибка TF-IDF: {e}")
            return np.array([[len(text)] for text in texts])

    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """Вычисляет косинусное сходство между эмбеддингами"""
        try:
            dot_product = np.dot(embedding1, embedding2)
            norm_a = np.linalg.norm(embedding1)
            norm_b = np.linalg.norm(embedding2)

            if norm_a == 0 or norm_b == 0:
                return 0.0

            similarity = dot_product / (norm_a * norm_b)
            return float(similarity)
        except Exception as e:
            print(f"Ошибка при вычислении сходства: {e}")
            return 0.0
