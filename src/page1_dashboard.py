import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.express as px

st.title("🏙️ UHI-Pulse: Visualise Urban Heat Island data")
# st.markdown("""
#     **Build in Public: Day 1** | An open-source tool mapping localized urban heat retention. 
#     Built using **Open-Meteo** & **Streamlit**.
# """)

# --- MAIN INTERACTIVE DASHBOARD ENGINE ---
city = st.text_input("Enter a Major City Name", "New Delhi")

def get_lat_lon(city_name):
    geocoding_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
    try:
        response = requests.get(geocoding_url).json()
        if response and 'results' in response:
            res = response['results'][0]
            return res['latitude'], res['longitude'], res.get('country', 'Unknown'), res.get('elevation', 0)
    except:
        pass
    return None, None, None, None

def get_weather(lat, lon):
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
    res = requests.get(weather_url).json()
    return res

def get_koppen_classification(lat, temp_max, temp_min):
    abs_lat = abs(lat)
    if abs_lat < 15:
        return "A (Tropical Climate)"
    elif abs_lat >= 15 and abs_lat < 35:
        if temp_max > 30:
            return "B (Arid/Semi-Arid Climate)"
        return "C (Subtropical/Humid Climate)"
    elif abs_lat >= 35 and abs_lat < 60:
        return "D (Continental Climate)"
    else:
        return "E (Polar Climate)"

def calculate_heat_index(temp, rh):
    if temp < 27: 
        return temp
    T = temp
    R = rh
    return 0.5 * (T + 61.0 + ((T - 68.0) * 1.2) + (R * 0.094))

lat, lon, country, elevation = get_lat_lon(city)

if lat and lon:
    urban_data = get_weather(lat, lon)
    rural_data = get_weather(lat + 0.15, lon + 0.15)
    
    urban_temp = urban_data['current']['temperature_2m']
    rural_temp = rural_data['current']['temperature_2m']
    humidity = urban_data['current']['relative_humidity_2m']
    
    t_max = urban_data['daily']['temperature_2m_max'][0]
    t_min = urban_data['daily']['temperature_2m_min'][0]
    
    uhi_intensity = urban_temp - rural_temp
    koppen_zone = get_koppen_classification(lat, t_max, t_min)
    apparent_temp = calculate_heat_index(urban_temp, humidity)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Urban Core Temp", f"{urban_temp}°C")
    col2.metric("Rural Baseline Temp", f"{rural_temp}°C")
    col3.metric("UHI Intensity Index", f"{uhi_intensity:.2f}°C", delta=f"{uhi_intensity:.2f}°C", delta_color="inverse")
    col4.metric("Apparent 'RealFeel' Temp", f"{apparent_temp:.1f}°C")
    
    st.markdown("---")
    
    left_col, right_col = st.columns([1, 1.4])
    
    with left_col:
        st.subheader(f"📊 Region Profile: {city}, {country}")
        st.markdown(f"""
        * **Latitude / Longitude:** `{lat:.4f}°N, {lon:.4f}°E`
        * **Elevation:** {elevation} meters above sea level
        * **Current Relative Humidity:** {humidity}%
        * **Expected Diurnal Range:** {t_min}°C to {t_max}°C
        """)
        
        st.subheader("🌍 Climate & Urban Infrastructure")
        st.info(f"**Köppen Zone:** {koppen_zone}")
        
    with right_col:
        st.subheader("🗺️ High-Resolution Thermal Anomaly Layer")
        grid_size = 20  
        lat_range = np.linspace(lat - 0.12, lat + 0.12, grid_size)
        lon_range = np.linspace(lon - 0.12, lon + 0.12, grid_size)
        
        grid_data = []
        for l_at in lat_range:
            for l_on in lon_range:
                distance_from_center = np.sqrt((l_at - lat)**2 + (l_on - lon)**2)
                noise = np.sin(l_at * 500) * np.cos(l_on * 500) * 0.1
                thermal_risk = max(0.0, 1.0 - (distance_from_center * 6) + noise)
                simulated_surface_temp = rural_temp + (thermal_risk * uhi_intensity)
                
                grid_data.append({
                    "lat": l_at,
                    "lon": l_on,
                    "Est Surface Temp (°C)": round(simulated_surface_temp, 2)
                })
        
        df_grid = pd.DataFrame(grid_data)
        
        fig = px.density_mapbox(
            df_grid, lat="lat", lon="lon", z="Est Surface Temp (°C)", radius=18,
            center=dict(lat=lat, lon=lon), zoom=11, mapbox_style="carto-positron",
            color_continuous_scale=[
                [0.0, "green"], [0.3, "yellow"], [0.6, "orange"], [0.8, "deeppink"], [1.0, "red"]
            ]
        )
        
        df_sensors = pd.DataFrame({
            'lat': [lat, lat + 0.15], 'lon': [lon, lon + 0.15],
            'Station': ['Urban Core Sensor', 'Rural Baseline Sensor']
        })
        fig.add_scattermapbox(
            lat=df_sensors['lat'], lon=df_sensors['lon'], mode='markers+text',
            marker=dict(size=12, color='black'), text=df_sensors['Station'],
            textposition="top right", showlegend=False
        )
        fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
        st.plotly_chart(fig, use_container_width=True)
else:
    st.error("City not found. Please try another major global city.")
