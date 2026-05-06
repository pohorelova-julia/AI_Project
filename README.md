# Gemini Streamlit App

Ласкаво просимо до проєкту, який поєднує потужність **Google Gemini** та простоту **Streamlit** для створення інтерактивного веб-застосунку.

## Можливості

- Швидкий і зручний інтерфейс на базі Streamlit
- Використання моделі Gemini від Google Generative AI
- Просте налаштування через змінні оточення

##  Передумови

Перед початком роботи переконайтесь, що у вас встановлено:

- **Python 3.9+**
- **Git**
- Термінал (Bash, PowerShell тощо)
- Обліковий запис Google Cloud із увімкненим Generative AI API та отриманим **API-ключем**

##  Швидкий старт

Виконайте наведені нижче кроки, щоб запустити проєкт локально.

### 1. Клонуйте репозиторій:
git clone https://github.com/pohorelova-julia/AI_Project.git
2. Створити віртуальне оточення:
python -m venv .venv
source .venv/bin/activate для Linux/Mac або .venv\Scripts\activate для Windows.
3. Встановити залежності:
pip install streamlit python-dotenv google-genai
4. У корені проєкту створити файл .env і додати рядок:
GEMINI_API_KEY=ваш_ключ
5. Запустити застосунок:
streamlit run app.py
