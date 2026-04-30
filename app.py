import streamlit as st
import os
import time
import json
import re
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

# ---------- Завантаження змінних із .env ----------
load_dotenv()

# ---------- Налаштування сторінки ----------
st.set_page_config(
    page_title="Порадник читача",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Порадник читача")
st.markdown(
    "Опишіть свій настрій або літературне бажання, "
    "а штучний бібліотекар підбере для вас книги."
)

# ---------- Бічна панель: вибір моделі ----------
st.sidebar.header("⚙️ Налаштування")
available_models = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]
selected_model = st.sidebar.selectbox(
    "Модель Gemini:",
    available_models,
    index=0,
    help="Якщо одна модель перевантажена або недоступна, спробуйте іншу."
)
max_retries = st.sidebar.slider("Кількість спроб для моделі", 1, 5, 3)

# ---------- Отримання API ключа ----------
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error(
        "API ключ не знайдено. "
        "Переконайтеся, що файл `.env` містить рядок:\n\n"
        "`GEMINI_API_KEY=ваш_ключ`"
    )
    st.stop()

client = genai.Client(api_key=api_key)

# ---------- Поле введення настрою ----------
mood = st.text_area(
    "Ваш настрій або побажання:",
    placeholder="Наприклад: Мені сумно, хочеться затишної історії з гарним фіналом...",
    height=100
)

# ---------- Кеш для однакових запитів ----------
if "cache" not in st.session_state:
    st.session_state.cache = {}

# ---------- Кнопка «Порадити» ----------
if st.button("📖 Порадити книгу"):
    if not mood.strip():
        st.error("Будь ласка, опишіть свій настрій.")
    else:
        # Перевіряємо кеш
        if mood in st.session_state.cache:
            books = st.session_state.cache[mood]
            # Можливо, в кеші вже є відмова
            if len(books) == 1 and books[0].get('title') == 'Помилка':
                st.warning(books[0].get('reason', 'Запит не стосується книг.'))
                st.stop()
            st.success("✨ Ось що нам вдалося знайти (з кешу):")
            for i, book in enumerate(books, 1):
                with st.container():
                    st.subheader(f"{i}. {book.get('title', 'Без назви')}")
                    st.markdown(f"**Автор:** {book.get('author', 'Невідомо')}")
                    st.markdown(f"**Жанр:** {book.get('genre', 'Невідомо')}")
                    st.markdown(f"**Чому ця книга?** {book.get('reason', '')}")
                    st.divider()
        else:
            with st.spinner("Шукаємо ідеальну книгу для вас..."):
                # ----- Оновлений промпт із захистом від нецільових запитів -----
                prompt = f"""Ти — бібліотечний порадник із глибоким розумінням емоцій та літератури.
Твоє єдине завдання — рекомендувати книги виключно на основі настрою або літературних уподобань користувача.
Якщо запит не є описом настрою, емоційного стану чи побажання щодо книг (наприклад, «як приготувати борщ», «котра година», «напиши код» тощо), тобі заборонено на нього відповідати по суті.
Замість цього поверни JSON-масив із одного об’єкта:
[
  {{
    "title": "Помилка",
    "author": "",
    "genre": "",
    "reason": "Вибачте, я можу лише радити книги на основі вашого настрою. Ваш запит не стосується літературних рекомендацій."
  }}
]

Якщо ж запит є доречним (опис настрою, емоцій, літературного смаку), проаналізуй його та запропонуй 3 книги.
Відповідай ТІЛЬКИ JSON-масивом, без додаткового тексту поза ним.
Формат для рекомендацій:
[
  {{
    "title": "Назва книги",
    "author": "Автор",
    "genre": "Жанр",
    "reason": "Чому ця книга пасує до настрою (1-2 речення українською)"
  }}
]

Настрій: "{mood}"
"""

                # Функція для безпечного виклику з повторами
                def try_generate(model_name, prompt, retries):
                    for attempt in range(1, retries + 1):
                        try:
                            response = client.models.generate_content(
                                model=model_name,
                                contents=prompt
                            )
                            return response
                        except APIError as e:
                            status_code = getattr(e, 'code', None) or getattr(e, 'status_code', None)

                            if status_code == 429:
                                retry_delay = 5
                                if hasattr(e, 'details') and e.details:
                                    for detail in e.details:
                                        if isinstance(detail, dict):
                                            type_val = detail.get('@type', '') or detail.get('type', '')
                                            if 'RetryInfo' in type_val:
                                                delay_str = detail.get('retryDelay', '5s').rstrip('s')
                                                try:
                                                    retry_delay = int(delay_str)
                                                except ValueError:
                                                    pass
                                                break
                                if attempt < retries:
                                    st.warning(
                                        f"Перевищено квоту для {model_name}. "
                                        f"Спроба {attempt}/{retries}. Чекаємо {retry_delay} сек..."
                                    )
                                    time.sleep(retry_delay)
                                else:
                                    st.warning(f"Модель {model_name} не відповіла після {retries} спроб (квота).")
                                    return None

                            elif status_code == 503 or "UNAVAILABLE" in str(e).upper():
                                wait_time = 5
                                if attempt < retries:
                                    st.warning(
                                        f"Модель {model_name} тимчасово недоступна (503). "
                                        f"Спроба {attempt}/{retries}. Чекаємо {wait_time} сек..."
                                    )
                                    time.sleep(wait_time)
                                else:
                                    st.warning(f"Модель {model_name} не відповіла після {retries} спроб (503).")
                                    return None

                            else:
                                raise e

                        except Exception as ex:
                            if attempt < retries:
                                st.warning(f"Помилка: {ex}. Спроба {attempt}/{retries}. Повтор через 5 сек.")
                                time.sleep(5)
                            else:
                                raise ex
                    return None

                models_to_try = [selected_model]
                response = None

                for model_name in models_to_try:
                    response = try_generate(model_name, prompt, max_retries)
                    if response is not None:
                        break

                if response is None:
                    st.error(
                        "На жаль, усі спроби вичерпано. "
                        "Можливо, перевищено денну квоту або модель недоступна. "
                        "Зачекайте трохи та спробуйте іншу модель у налаштуваннях."
                    )
                    st.stop()

                # Парсимо JSON
                raw_text = response.text.strip()
                try:
                    books = json.loads(raw_text)
                except json.JSONDecodeError:
                    match = re.search(r'\[.*\]', raw_text, re.DOTALL)
                    if match:
                        try:
                            books = json.loads(match.group())
                        except json.JSONDecodeError:
                            st.error("Не вдалося розібрати JSON навіть після вилучення дужок.")
                            st.code(raw_text)
                            st.stop()
                    else:
                        st.error("Відповідь не містить JSON-масиву.")
                        st.code(raw_text)
                        st.stop()

                # Перевірка, чи це відмова (не-літературний запит)
                if len(books) == 1 and books[0].get('title') == 'Помилка':
                    st.warning(books[0].get('reason', 'Запит не стосується книг.'))
                    st.stop()

                # Зберігаємо результат у кеш
                st.session_state.cache[mood] = books

                # Відображення рекомендацій
                st.success("✨ Ось що нам вдалося знайти:")
                for i, book in enumerate(books, 1):
                    with st.container():
                        st.subheader(f"{i}. {book.get('title', 'Без назви')}")
                        st.markdown(f"**Автор:** {book.get('author', 'Невідомо')}")
                        st.markdown(f"**Жанр:** {book.get('genre', 'Невідомо')}")
                        st.markdown(f"**Чому ця книга?** {book.get('reason', '')}")
                        st.divider()