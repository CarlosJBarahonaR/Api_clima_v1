import streamlit as st
import pandas as pd
from api_clima import obtener_clima_api

st.set_page_config(page_title="API-CLIMA-STREAMLIT", layout="wide")

st.title("API-CLIMA-STREAMLIT")
st.write("Esta aplicacion permite obtener datos del clima desde una API publica y mostrar la informacion de forma clara y ordenada.")

ciudades = {
    "Tegucigalpa": {
        "latitud": 14.0818,
        "longitud": -87.2068
    },
    "San Pedro Sula": {
        "latitud": 15.5042,
        "longitud": -88.0250
    },
    "La Ceiba": {
        "latitud": 15.7597,
        "longitud": -86.7822
    },
    "Choluteca": {
        "latitud": 13.3003,
        "longitud": -87.1908
    },
    "Roatan": {
        "latitud": 16.3244,
        "longitud": -86.5366
    }
}

def obtener_descripcion_clima(codigo):
    codigos_clima = {
        0: "Cielo despejado",
        1: "Mayormente despejado",
        2: "Parcialmente nublado",
        3: "Nublado",
        45: "Neblina",
        48: "Neblina con escarcha",
        51: "Llovizna ligera",
        53: "Llovizna moderada",
        55: "Llovizna intensa",
        61: "Lluvia ligera",
        63: "Lluvia moderada",
        65: "Lluvia fuerte",
        80: "Chubascos ligeros",
        81: "Chubascos moderados",
        82: "Chubascos fuertes",
        95: "Tormenta electrica"
    }

    return codigos_clima.get(codigo, "Condicion no especificada")

if "datos_clima" not in st.session_state:
    st.session_state.datos_clima = None

if "ciudad" not in st.session_state:
    st.session_state.ciudad = None

menu = st.sidebar.selectbox(
    "Seleccione una opcion",
    [
        "Inicio",
        "Consumir API",
        "Ver informacion del clima",
        "Ver pronostico por hora"
    ]
)

if menu == "Inicio":
    st.header("Bienvenido a la aplicacion API-CLIMA-STREAMLIT")

    st.write("Esta aplicacion permite consultar informacion meteorologica utilizando una API publica de clima.")
    st.write("El usuario puede seleccionar una ciudad, consumir la API y visualizar datos como temperatura, humedad, viento y pronostico por hora.")
    st.info("Seleccione una opcion en el menu lateral para comenzar a utilizar la aplicacion.")

elif menu == "Consumir API":
    st.header("Consumir API publica")
    st.write("API Utilizada")
    st.code("https://api.open-meteo.com/v1/forecast")

    ciudad = st.selectbox(
        "Seleccione una ciudad",
        list(ciudades.keys())
    )

    if st.button("Obtener datos del clima"):
        latitud = ciudades[ciudad]["latitud"]
        longitud = ciudades[ciudad]["longitud"]

        datos = obtener_clima_api(latitud, longitud)

        if datos:
            st.session_state.datos_clima = datos
            st.session_state.ciudad = ciudad

            st.success("Datos del clima obtenidos correctamente.")
            st.json(datos["current"])
        else:
            st.error("No se pudieron obtener los datos de la API.")

elif menu == "Ver informacion del clima":
    st.header("Informacion actual del clima")

    if st.session_state.datos_clima is None:
        st.warning("No hay datos disponibles. Primero consuma la API.")
    else:
        datos = st.session_state.datos_clima
        ciudad = st.session_state.ciudad

        clima_actual = datos["current"]

        temperatura = clima_actual["temperature_2m"]
        humedad = clima_actual["relative_humidity_2m"]
        viento = clima_actual["wind_speed_10m"]
        codigo_clima = clima_actual["weather_code"]

        st.write(f"Ciudad seleccionada: {ciudad}")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Temperatura", f"{temperatura} C")
        col2.metric("Humedad", f"{humedad} %")
        col3.metric("Velocidad del viento", f"{viento} km/h")
        col4.metric("Estado del clima", obtener_descripcion_clima(codigo_clima))

elif menu == "Ver pronostico por hora":
    st.header("Pronostico por hora")

    if st.session_state.datos_clima is None:
        st.warning("No hay datos disponibles. Primero consuma la API.")
    else:
        datos = st.session_state.datos_clima
        ciudad = st.session_state.ciudad

        st.write(f"Pronostico para la ciudad de {ciudad}")

        datos_horarios = datos["hourly"]

        df = pd.DataFrame({
            "fecha_hora": datos_horarios["time"],
            "temperatura": datos_horarios["temperature_2m"],
            "humedad": datos_horarios["relative_humidity_2m"],
            "viento": datos_horarios["wind_speed_10m"]
        })

        df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])

        st.dataframe(df, use_container_width=True)

        col1, col2, col3 = st.columns(3)

        col1.metric("Temperatura maxima", f"{df['temperatura'].max()} C")
        col2.metric("Temperatura minima", f"{df['temperatura'].min()} C")
        col3.metric("Promedio de humedad", f"{round(df['humedad'].mean(), 2)} %")