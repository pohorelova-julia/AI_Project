import streamlit as st
import os
import json
import re
from urllib.parse import quote
from dotenv import load_dotenv
from google import genai

from styles import set_background
from api_utils import try_generate
from config import AVAILABLE_MODELS, DEFAULT_BG_URL

# Завантаження змінних оточення
load_dotenv()

# ---------- Налаштування сторінки ----------
st.set_page_config(page_title="Порадник читача", page_icon="📚", layout="centered")

# ---------- Застосування фону та стилів ----------
set_background(url=DEFAULT_BG_URL, dim_background=0.8)

# ---------- Заголовок ----------
st.title("📚 Порадник читача")
st.markdown(
    "Опишіть свій настрій або літературне бажання, "
    "а штучний бібліотекар підбере для вас книги."
)

# ---------- Бічна панель ----------
st.sidebar.header("⚙️ Налаштування")
selected_model = st.sidebar.selectbox("Модель Gemini:", AVAILABLE_MODELS, index=0)
max_retries = st.sidebar.slider("Кількість спроб для моделі", 1, 5, 3)

# ---------- API ключ ----------
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("API ключ не знайдено. Переконайтеся, що файл `.env` містить GEMINI_API_KEY=ваш_ключ")
    st.stop()
client = genai.Client(api_key=api_key)

# ---------- Інтерфейс ----------
mood = st.text_area(
    "Ваш настрій або побажання:",
    placeholder="Наприклад: Мені сумно, хочеться затишної історії з гарним фіналом...",
    height=100
)

if "cache" not in st.session_state:
    st.session_state.cache = {}

if st.button("📖 Порадити книгу"):
    if not mood.strip():
        st.error("Будь ласка, опишіть свій настрій.")
    else:
        # Перевірка кешу
        if mood in st.session_state.cache:
            books = st.session_state.cache[mood]
            if len(books) == 1 and books[0].get('title') == 'Помилка':
                st.warning(books[0].get('reason', ''))
                st.stop()
            st.success("✨ Результат із кешу:")
            for i, book in enumerate(books, 1):
                title = book.get('title', 'Без назви')
                author = book.get('author', 'Невідомо')
                query = quote(f"{title} {author} книга")
                google_url = f"https://www.google.com/search?q={query}"
                with st.container():
                    # Клікабельна назва з білим кольором
                    st.markdown(f"""
                    <h4 style='margin-bottom: 0.2rem;'>
                        {i}. <a href='{google_url}' target='_blank' rel='noopener noreferrer' style='color: #FFFFFF; text-decoration: underline;'>{title}</a>
                    </h4>
                    """, unsafe_allow_html=True)
                    st.markdown(f"**Автор:** {author}")
                    st.markdown(f"**Жанр:** {book.get('genre', 'Невідомо')}")
                    st.markdown(f"**Чому ця книга?** {book.get('reason', '')}")
                    st.divider()
        else:
            with st.spinner("Шукаємо ідеальну книгу для вас..."):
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

Якщо ж запит є доречним (опис настрою, емоцій, літературного смаку), проаналізуй його та запропонуй 5 книг.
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
                response = try_generate(client, selected_model, prompt, max_retries)
                if response is None:
                    st.error("Усі спроби вичерпано. Спробуйте пізніше або іншу модель.")
                    st.stop()

                # Парсинг JSON
                raw = response.text.strip()
                try:
                    books = json.loads(raw)
                except json.JSONDecodeError:
                    match = re.search(r'\[.*\]', raw, re.DOTALL)
                    if match:
                        try:
                            books = json.loads(match.group())
                        except json.JSONDecodeError:
                            st.error("Не вдалося розібрати JSON.")
                            st.code(raw)
                            st.stop()
                    else:
                        st.error("Відповідь не містить JSON-масиву.")
                        st.code(raw)
                        st.stop()

                # Перевірка на відмову
                if len(books) == 1 and books[0].get('title') == 'Помилка':
                    st.warning(books[0].get('reason', ''))
                    st.stop()

                # Зберігаємо у кеш
                st.session_state.cache[mood] = books

                # Відображення результатів
                st.success("✨ Ось що нам вдалося знайти:")
                for i, book in enumerate(books, 1):
                    title = book.get('title', 'Без назви')
                    author = book.get('author', 'Невідомо')
                    query = quote(f"{title} {author} книга")
                    google_url = f"https://www.google.com/search?q={query}"
                    with st.container():
                        # Клікабельна назва з білим кольором
                        st.markdown(f"""
                        <h4 style='margin-bottom: 0.2rem;'>
                            {i}. <a href='{google_url}' target='_blank' rel='noopener noreferrer' style='color: #FFFFFF; text-decoration: underline;'>{title}</a>
                        </h4>
                        """, unsafe_allow_html=True)
                        st.markdown(f"**Автор:** {author}")
                        st.markdown(f"**Жанр:** {book.get('genre', 'Невідомо')}")
                        st.markdown(f"**Чому ця книга?** {book.get('reason', '')}")
                        st.divider()