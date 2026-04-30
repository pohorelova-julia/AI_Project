import streamlit as st

def set_background(url=None, dark_mode=False, dim_background=0.5):
    """
    Встановлює фонове зображення з можливістю затемнення.
    Параметри:
        url (str): URL зображення
        dark_mode (bool): темний режим для блока контенту
        dim_background (float): ступінь затемнення (0.0 – без змін, 1.0 – чорний)
    """
    if url is None:
        url = "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=1200"

    dim = max(0.0, min(1.0, dim_background))
    overlay = f"rgba(0, 0, 0, {dim})"

    # Кольори для блоку контенту
    if dark_mode:
        card_bg = "#1E1E1E"
        card_text = "#F5E7D3"
        button_bg = "#B08D6A"
        button_hover = "#D4AF37"
        button_text = "#1E140A"
        textarea_bg = "#2A2A2A"
        alert_bg = "#4A4038"
        alert_text = "#F5E7D3"
        placeholder_color = "#AAAAAA"
    else:
        card_bg = "#FFFFFF"
        card_text = "#2E1A0F"
        button_bg = "#6C4B3E"
        button_hover = "#8B6B5A"
        button_text = "white"
        textarea_bg = "#F9F5F0"
        alert_bg = "#EADFD2"      # трохи темніший, щоб виділятись на білому
        alert_text = "#1A0D06"    # майже чорний, максимальна читабельність
        placeholder_color = "#666666"

    st.markdown(f"""
    <style>
        /* ----- Фон із затемненням ----- */
        .stApp {{
            background: linear-gradient({overlay}, {overlay}), url({url});
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* ----- Центральний блок контенту ----- */
        [data-testid="stAppViewContainer"] > .main {{
            background-color: {card_bg};
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.3);
            padding: 2rem 2rem 1rem 2rem;
            margin: 2rem auto;
            max-width: 900px;
            width: calc(100% - 4rem);
            color: {card_text};
        }}

        /* ----- Заголовки ----- */
        h1 {{
            font-family: 'Georgia', serif;
            color: {card_text};
            border-bottom: 2px solid {button_bg};
            padding-bottom: 10px;
            margin-bottom: 1rem;
        }}
        h2, h3, h4 {{
            color: {card_text};
        }}

        /* ----- Кнопка ----- */
        .stButton>button {{
            background-color: {button_bg};
            color: {button_text};
            font-weight: bold;
            border-radius: 8px;
            padding: 10px 24px;
            font-size: 18px;
            transition: all 0.3s ease;
            border: none;
        }}
        .stButton>button:hover {{
            background-color: {button_hover};
            transform: scale(1.02);
        }}

        /* ----- Поле вводу ----- */
        .stTextArea textarea {{
            background: {textarea_bg};
            border: 1px solid #D3C1B0;
            color: {card_text};
        }}
        .stTextArea textarea::placeholder {{
            color: {placeholder_color};
            opacity: 1;
        }}

        /* ----- Повідомлення (success, warning, error, info) ----- */
        .stAlert {{
            background-color: {alert_bg};
            color: {alert_text};
            border-left: 4px solid {button_bg};
            font-weight: 500;               /* трохи жирніший текст */
        }}
        /* Перевизначаємо колір тексту в самому блоці, щоб гарантовано працювало */
        .stAlert > div {{
            color: {alert_text};
        }}
    </style>
    """, unsafe_allow_html=True)