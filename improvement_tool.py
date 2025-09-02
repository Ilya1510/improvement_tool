import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Интерактивный анализ улучшения", layout="wide")

st.title("Интерактивный анализ улучшения")

uploaded_file_double = st.file_uploader("Загрузите TSV с двумя ошибками", type=["tsv"])
uploaded_file_single = st.file_uploader("Загрузите TSV с одной ошибкой", type=["tsv"])
uploaded_file_double_blender = st.file_uploader("Загрузите TSV с двумя ошибками (блендер)", type=["tsv"])
uploaded_file_single_blender = st.file_uploader("Загрузите TSV с одной ошибкой (блендер)", type=["tsv"])

df_double, df_single, df_double_blender, df_single_blender = None, None, None, None
if uploaded_file_double is not None:
    try:
        df_double = pd.read_csv(uploaded_file_double, sep="\t")
    except Exception as e:
        st.error(f"Ошибка при чтении файла (две ошибки): {e}")
if uploaded_file_single is not None:
    try:
        df_single = pd.read_csv(uploaded_file_single, sep="\t")
    except Exception as e:
        st.error(f"Ошибка при чтении файла (одна ошибка): {e}")
if uploaded_file_double_blender is not None:
    try:
        df_double_blender = pd.read_csv(uploaded_file_double_blender, sep="\t")
    except Exception as e:
        st.error(f"Ошибка при чтении файла (две ошибки, блендер): {e}")
if uploaded_file_single_blender is not None:
    try:
        df_single_blender = pd.read_csv(uploaded_file_single_blender, sep="\t")
    except Exception as e:
        st.error(f"Ошибка при чтении файла (одна ошибка, блендер): {e}")

if df_double is not None or df_single is not None or df_double_blender is not None or df_single_blender is not None:
    if df_double is not None:
        st.write("Данные с двумя ошибками:")
        st.dataframe(df_double)
    if df_single is not None:
        st.write("Данные с одной ошибкой:")
        st.dataframe(df_single)
    if df_double_blender is not None:
        st.write("Данные с двумя ошибками (блендер):")
        st.dataframe(df_double_blender)
    if df_single_blender is not None:
        st.write("Данные с одной ошибкой (блендер):")
        st.dataframe(df_single_blender)

    # собрать список всех блоков и ошибок
    blocks, errors = [], []
    for d in [df_double, df_single, df_double_blender, df_single_blender]:
        if d is not None:
            if 'who_mistake_1' in d.columns:
                blocks.extend(pd.unique(d[['who_mistake_1', 'who_mistake_2']].values.ravel()))
                errors.extend(pd.unique(d[['type_mistake_1', 'type_mistake_2']].values.ravel()))
            else:
                blocks.extend(pd.unique(d['who_mistake'].values.ravel()))
                errors.extend(pd.unique(d['type_mistake'].values.ravel()))

    blocks = pd.unique(blocks)
    errors = pd.unique(errors)

    st.subheader("Настройка долей починки")

    # общий ползунок
    global_val = st.slider("Общий коэффициент для всех", 0.0, 1.0, 0.0, 0.01)

    repair = {}

    # отображаем таблицу слайдеров: строки = ошибки, колонки = блоки
    cols = st.columns(len(blocks))
    for j, b in enumerate(blocks):
        with cols[j]:
            st.markdown(f"**{b}**")
    
    for e in errors:
        row_cols = st.columns(len(blocks))
        for j, b in enumerate(blocks):
            key = (b, e)
            with row_cols[j]:
                repair[key] = st.slider(
                    f"{e} ({b})", 0.0, 1.0, global_val, 0.01, key=f"{b}_{e}"
                )

    def process_files(df_double, df_single):
        two_errors = 0.0
        one_error = 0.0
        no_errors = 0.0

        if df_double is not None:
            for _, row in df_double.iterrows():
                p1 = repair.get((row['who_mistake_1'], row['type_mistake_1']), 0.0)
                p2 = repair.get((row['who_mistake_2'], row['type_mistake_2']), 0.0)

                remain_two = (1 - p1) * (1 - p2)
                remain_one = p1 * (1 - p2) + (1 - p1) * p2
                fixed_all = p1 * p2

                two_errors += row['percent'] * remain_two
                one_error += row['percent'] * remain_one
                no_errors += row['percent'] * fixed_all

        if df_single is not None:
            for _, row in df_single.iterrows():
                p = repair.get((row['who_mistake'], row['type_mistake']), 0.0)
                remain_one = (1 - p)
                fixed = p
                one_error += row['percent'] * remain_one
                no_errors += row['percent'] * fixed

        return two_errors, one_error, no_errors

    st.subheader("Итоговые показатели (все ошибки):")
    two_errors, one_error, no_errors = process_files(df_double, df_single)
    st.metric(label="Осталось 2 ошибки", value=round(two_errors, 4))
    st.metric(label="Осталась 1 ошибка", value=round(one_error, 4))
    st.metric(label="Ошибок нет", value=round(no_errors, 4))


    st.subheader("Итоговые показатели (блендер):")
    two_errors_b, one_error_b, no_errors_b = process_files(df_double_blender, df_single_blender)
    st.metric(label="Осталось 2 ошибки (блендер)", value=round(two_errors_b, 4))
    st.metric(label="Осталась 1 ошибка (блендер)", value=round(one_error_b, 4))
    st.metric(label="Ошибок нет (блендер)", value=round(no_errors_b, 4))


    st.success("Расчёт завершён.")
