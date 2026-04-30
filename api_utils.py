import time
import streamlit as st
from google.genai.errors import APIError

def try_generate(client, model_name, prompt, retries):
    """Безпечний виклик Gemini з повторами при 429 та 503."""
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
                delay = 5
                if hasattr(e, 'details') and e.details:
                    for detail in e.details:
                        if isinstance(detail, dict):
                            type_val = detail.get('@type', '') or detail.get('type', '')
                            if 'RetryInfo' in type_val:
                                delay_str = detail.get('retryDelay', '5s').rstrip('s')
                                try:
                                    delay = int(delay_str)
                                except ValueError:
                                    pass
                                break
                if attempt < retries:
                    st.warning(f"Перевищено квоту для {model_name}. Спроба {attempt}/{retries}. Чекаємо {delay} сек...")
                    time.sleep(delay)
                else:
                    st.warning(f"Модель {model_name} не відповіла після {retries} спроб (квота).")
                    return None

            elif status_code == 503 or "UNAVAILABLE" in str(e).upper():
                if attempt < retries:
                    st.warning(f"Модель {model_name} тимчасово недоступна (503). Спроба {attempt}/{retries}. Чекаємо 5 сек...")
                    time.sleep(5)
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