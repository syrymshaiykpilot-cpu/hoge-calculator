import streamlit as st
from PIL import Image, ImageDraw
import os
import pandas as pd

# --- 1. НАСТРОЙКИ И ПУТИ ---
st.set_page_config(page_title="HOGE Calculator", layout="centered")

# Берем имя файла прямо из твоего проекта
IMG_NAME = "hoge_chart.png"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_PATH = os.path.join(BASE_DIR, IMG_NAME)

# Твоя точная калибровка
X_CALIB = [141.8, 562.1, -45, 50]
Y_CALIB = [764.0, 363.1, 3585, 2670]


def get_coords(val, calib):
    p_min, p_max, v_min, v_max = calib
    return p_min + (val - v_min) * (p_max - p_min) / (v_max - v_min)


# --- 2. ИНТЕРФЕЙС ---
st.title("🚁 HOGE Performance Calculator")

if not os.path.exists(IMG_PATH):
    st.error(f"Файл '{IMG_NAME}' не найден в папке проекта!")
    st.info(f"Проверь, что в PyCharm файл лежит рядом с app.py")
    st.stop()

# Слайдеры в боковой панели
st.sidebar.header("Параметры полета")
oat = st.sidebar.slider("Температура OAT (°C)", -45.0, 50.0, 28.0, step=0.1)
mass = st.sidebar.slider("Масса Gross Mass (kg)", 2670, 3585, 3408, step=1)

# --- 3. ОБРАБОТКА ИЗОБРАЖЕНИЯ ---
img = Image.open(IMG_PATH).convert("RGB")
draw = ImageDraw.Draw(img)

# Считаем пиксели
x_px = get_coords(oat, X_CALIB)
y_px = get_coords(mass, Y_CALIB)

# Рисуем линии перекрестия
draw.line([(x_px, 0), (x_px, img.height)], fill="red", width=3)
draw.line([(0, y_px), (img.width, y_px)], fill="red", width=3)

# Рисуем точку
r = 10
draw.ellipse((x_px - r, y_px - r, x_px + r, y_px + r), fill="red", outline="white", width=2)

# Выводим результат
st.image(img, use_container_width=True, caption=f"Точка: {mass} кг / {oat} °C")

# --- 4. СОХРАНЕНИЕ ---
if st.sidebar.button("💾 Сохранить в CSV"):
    file_path = os.path.join(BASE_DIR, 'hover_data.csv')
    new_data = pd.DataFrame([[oat, mass, int(x_px), int(y_px)]],
                            columns=['OAT_C', 'Mass_KG', 'X_PX', 'Y_PX'])

    if not os.path.isfile(file_path):
        new_data.to_csv(file_path, index=False)
    else:
        new_data.to_csv(file_path, mode='a', header=False, index=False)

    st.sidebar.success("Данные записаны в hover_data.csv!")