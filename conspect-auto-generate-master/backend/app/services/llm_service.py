"""Service for interacting with LLM (Claude API)."""

from typing import Optional
import anthropic
from anthropic import Anthropic
import httpx

from app.config import get_settings


class LLMService:
    """Service for generating lecture notes using Claude API."""

    def __init__(self, api_key: Optional[str] = None, proxy: Optional[str] = None):
        """
        Initialize LLM service.

        Args:
            api_key: Anthropic API key (uses config if not provided)
            proxy: HTTP/HTTPS proxy URL (uses config if not provided)
        """
        settings = get_settings()
        self._api_key = api_key or settings.anthropic_api_key
        self._proxy = proxy or settings.anthropic_proxy
        
        # Отладочное логирование
        if self._proxy:
            proxy_display = self._proxy.split('@')[0] + '@***' if '@' in self._proxy else self._proxy
            print(f"[LLM_INIT] Прокси настроен: {proxy_display}", flush=True)
        else:
            print("[LLM_INIT] Прокси НЕ настроен (пустое значение)", flush=True)
            print(f"[LLM_INIT] Значение из settings.anthropic_proxy: '{settings.anthropic_proxy}'", flush=True)
        
        self._client: Optional[Anthropic] = None
        self._model = "claude-sonnet-4-5"
        self._max_tokens = 10000

    def _get_client(self) -> Anthropic:
        """
        Get or create Anthropic client.

        Returns:
            Anthropic client instance
        """
        if self._client is None:
            # Настроить HTTP клиент с прокси, если указан
            http_client = None
            if self._proxy:
                # httpx поддерживает прокси в формате:
                # http://proxy:port или http://username:password@proxy:port
                proxy_display = (
                    self._proxy.split('@')[0] + '@***'
                    if '@' in self._proxy else self._proxy
                )
                print(
                    f"[PROXY] Настройка прокси: {proxy_display}",
                    flush=True
                )

                try:
                    # Использовать HTTPTransport с proxy параметром
                    transport = httpx.HTTPTransport(
                        proxy=self._proxy
                    )
                    http_client = httpx.Client(
                        transport=transport,
                        timeout=httpx.Timeout(300.0, connect=30.0),
                        follow_redirects=True,
                        limits=httpx.Limits(
                            max_keepalive_connections=5,
                            max_connections=10
                        )
                    )
                    print(
                        "[PROXY] HTTP клиент с прокси создан успешно",
                        flush=True
                    )
                except Exception as e:
                    print(
                        f"[PROXY] Ошибка создания HTTP клиента: {e}",
                        flush=True
                    )
                    # Попробуем без прокси
                    http_client = httpx.Client(
                        timeout=httpx.Timeout(300.0, connect=30.0),
                        follow_redirects=True
                    )
                    print(
                        "[PROXY] Используется HTTP клиент без прокси",
                        flush=True
                    )
            else:
                print("[PROXY] Прокси не используется", flush=True)

            self._client = Anthropic(
                api_key=self._api_key,
                http_client=http_client
            )
        return self._client

    def _build_prompt(self, transcription: str, code: str, topic: Optional[str] = None) -> str:
        """
        Build prompt for note generation.

        Args:
            transcription: Lecture transcription
            code: Code from lecture

        Returns:
            Formatted prompt
        """
        topic_context = ""
        if topic and topic.strip():
            topic_context = f"\n\nТЕМА ЛЕКЦИИ: {topic.strip()}\nУчитывайте эту тему при создании конспекта. Фокусируйтесь на информации, относящейся к данной теме."
        
        prompt = f"""Вы профессиональный технический писатель, создающий технические конспекты лекций.

Ваша задача - создать красивый, структурированный технический конспект в формате Markdown на основе предоставленной транскрипции и кода.{topic_context}

КРИТИЧЕСКИ ВАЖНЫЕ ТРЕБОВАНИЯ К СТИЛЮ:
- НИКАКИХ смайликов, эмодзи, символов или декоративных элементов
- ТОЛЬКО техническая информация - никаких личных комментариев, шуток, отступлений
- Профессиональный академический стиль изложения
- Четкая логическая структура с правильной иерархией заголовков
- Красивое форматирование Markdown с использованием списков, таблиц, блоков кода
- Все примеры кода должны быть полностью рабочими и корректно оформленными

СТРУКТУРА КОНСПЕКТА:
1. Краткое введение (2-3 предложения о теме)
2. Основные концепции (разделы с подразделами)
   - Каждая концепция в отдельном разделе
   - Определения, объяснения, примеры
   - Код должен быть вставлен там, где он уместен
3. Практические примеры (полные рабочие примеры кода)
4. Важные моменты и лучшие практики (список или раздел)
5. Заключение или ключевые выводы (краткое резюме)

ФОРМАТИРОВАНИЕ:
- Используйте заголовки уровней # ## ### для структуры
- Нумерованные и маркированные списки для перечислений
- Таблицы для сравнения или структурированных данных
- Блоки кода с указанием языка (```python, ```javascript и т.д.)
- **Жирный текст** для важных терминов и концепций
- *Курсив* для акцента на отдельных моментах
- Горизонтальные разделители (---) между крупными разделами

СОДЕРЖАНИЕ:
- ТОЛЬКО техническая информация из транскрипции
- Игнорируйте все не относящееся к теме (приветствия, прощания, бытовые разговоры)
- Фокусируйтесь на ключевых концепциях, определениях, алгоритмах, паттернах
- Включайте ВСЕ важные примеры кода с правильной подсветкой синтаксиса
- Объясняйте сложные концепции простым, но профессиональным языком

ТРАНСКРИПЦИЯ ЛЕКЦИИ:
{transcription}

КОД ИЗ ЛЕКЦИИ:
```
{code}
```

Создайте профессиональный технический конспект в формате Markdown на русском языке. Конспект должен быть красивым, структурированным, содержать ТОЛЬКО техническую информацию, без смайликов и декоративных элементов.

Выведите ТОЛЬКО финальный Markdown конспект, без каких-либо предисловий или комментариев."""

        return prompt

    def generate_note(self, transcription: str, code: str, topic: Optional[str] = None) -> str:
        """
        Generate lecture note from transcription and code.

        Args:
            transcription: Lecture transcription text
            code: Code written during lecture

        Returns:
            Generated markdown note

        Raises:
            ValueError: If API key is not configured
            anthropic.APIError: If API request fails
        """
        if not self._api_key:
            raise ValueError("Anthropic API key not configured")

        client = self._get_client()
        prompt = self._build_prompt(transcription, code, topic)

        try:
            print(f"[LLM] Отправка запроса к Claude API (модель: {self._model}, прокси: {'да' if self._proxy else 'нет'})", flush=True)
            message = client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Extract text from response
            if message.content and len(message.content) > 0:
                print(f"[LLM] Получен ответ от Claude API ({len(message.content[0].text)} символов)", flush=True)
                return message.content[0].text

            raise RuntimeError("Empty response from Claude API")

        except anthropic.APIError as e:
            error_msg = f"Claude API error: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            if self._proxy:
                print(f"[LLM] ВНИМАНИЕ: Запрос идет через прокси. Возможно, прокси заблокирован или не работает правильно.", flush=True)
            raise RuntimeError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during API request: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            raise RuntimeError(error_msg)

    def process_transcription(
        self,
        raw_transcription: str,
        extraction_info: Optional[str] = None
    ) -> str:
        """
        Process raw transcription through LLM to make it beautiful and structured.

        Args:
            raw_transcription: Raw transcription text from Vosk
            extraction_info: Optional information about what to extract

        Returns:
            Processed and formatted transcription

        Raises:
            ValueError: If API key is not configured
            RuntimeError: If API request fails
        """
        if not self._api_key:
            raise ValueError("Anthropic API key not configured")

        client = self._get_client()
        
        # Build prompt for transcription processing
        extraction_context = ""
        if extraction_info and extraction_info.strip():
            extraction_context = f"\n\nВАЖНО: Обратите особое внимание на следующее:\n{extraction_info.strip()}\n\nУбедитесь, что эта информация четко выделена в обработанной транскрипции."

        prompt = f"""Вы профессиональный редактор транскрипций. Ваша задача - обработать сырую транскрипцию речи и сделать её красивой, структурированной и читаемой.

ТРЕБОВАНИЯ:
- Сохраните ВСЮ информацию из оригинальной транскрипции
- Улучшите грамматику и пунктуацию
- Разбейте текст на логические абзацы
- Добавьте структуру с заголовками, если это уместно
- Исправьте очевидные ошибки распознавания речи
- Сохраните технические термины и названия точно
- Сделайте текст профессиональным и читаемым{extraction_context}

СТИЛЬ:
- Профессиональный академический стиль
- Четкая структура с абзацами
- Правильная пунктуация
- Без смайликов и декоративных элементов

СЫРАЯ ТРАНСКРИПЦИЯ:
{raw_transcription}

Выведите ТОЛЬКО обработанную транскрипцию, без предисловий или комментариев."""

        try:
            print(f"[LLM] Обработка транскрипции через Claude API (модель: {self._model})", flush=True)
            message = client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if message.content and len(message.content) > 0:
                processed = message.content[0].text
                print(f"[LLM] Транскрипция обработана ({len(processed)} символов)", flush=True)
                return processed

            raise RuntimeError("Empty response from Claude API")

        except anthropic.APIError as e:
            error_msg = f"Claude API error during transcription processing: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            raise RuntimeError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during transcription processing: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            raise RuntimeError(error_msg)

    def answer_question(
        self,
        transcription: str,
        question: str
    ) -> str:
        """
        Answer a question about the transcription using LLM.

        Args:
            transcription: Processed transcription text
            question: User's question

        Returns:
            Answer to the question

        Raises:
            ValueError: If API key is not configured
            RuntimeError: If API request fails
        """
        if not self._api_key:
            raise ValueError("Anthropic API key not configured")

        client = self._get_client()

        prompt = f"""Вы - помощник, который отвечает на вопросы по транскрипции лекции.

Ваша задача - дать точный, полезный и структурированный ответ на вопрос пользователя, основываясь ТОЛЬКО на информации из предоставленной транскрипции.

ТРЕБОВАНИЯ:
- Отвечайте ТОЛЬКО на основе информации из транскрипции
- Если информации нет в транскрипции, честно скажите об этом
- Давайте развернутые, полезные ответы
- Структурируйте ответ, если это уместно
- Используйте профессиональный стиль
- Без смайликов и декоративных элементов

ТРАНСКРИПЦИЯ:
{transcription}

ВОПРОС ПОЛЬЗОВАТЕЛЯ:
{question}

Выведите ТОЛЬКО ответ на вопрос, без предисловий."""

        try:
            print(f"[LLM] Ответ на вопрос через Claude API (модель: {self._model})", flush=True)
            message = client.messages.create(
                model=self._model,
                max_tokens=4000,  # Меньше токенов для ответов на вопросы
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if message.content and len(message.content) > 0:
                answer = message.content[0].text
                print(f"[LLM] Получен ответ на вопрос ({len(answer)} символов)", flush=True)
                return answer

            raise RuntimeError("Empty response from Claude API")

        except anthropic.APIError as e:
            error_msg = f"Claude API error during question answering: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            raise RuntimeError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during question answering: {str(e)}"
            print(f"[LLM] {error_msg}", flush=True)
            raise RuntimeError(error_msg)


class NoteGenerationService:
    """High-level service for note generation workflow."""

    def __init__(self, llm_service: LLMService):
        """
        Initialize note generation service.

        Args:
            llm_service: LLMService instance
        """
        self._llm_service = llm_service

    def generate_professional_note(
        self,
        transcription: str,
        code: str,
        title: Optional[str] = None,
        topic: Optional[str] = None
    ) -> str:
        """
        Generate professional lecture note.

        Args:
            transcription: Lecture transcription
            code: Code from lecture
            title: Optional note title

        Returns:
            Generated markdown note with optional title
        """
        note_content = self._llm_service.generate_note(transcription, code, topic)

        # Add title if provided
        if title:
            note_content = f"# {title}\n\n{note_content}"

        return note_content

    def validate_inputs(self, transcription: str, code: str) -> bool:
        """
        Validate input data.

        Args:
            transcription: Transcription text
            code: Code text

        Returns:
            True if inputs are valid

        Raises:
            ValueError: If inputs are invalid
        """
        if not transcription or not transcription.strip():
            raise ValueError("Transcription cannot be empty")

        if not code or not code.strip():
            raise ValueError("Code cannot be empty")

        return True

