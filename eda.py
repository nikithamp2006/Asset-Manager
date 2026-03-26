# ============================================================
# PPG-DaLiA Physiological Intelligence Dashboard
# ============================================================

import streamlit as st
import pickle
import numpy as np
import pandas as pd
import plotly.express as px
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from scipy.stats import zscore

st.set_page_config(page_title="Physio Intelligence", layout="wide")

# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------

st.title("Physiological Intelligence Dashboard")
st.markdown("Dataset: PPG-DaLiA Field Study")

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

file_path = r"D:\somma\research\dataset\ppg+dalia\data\PPG_FieldStudy\S1\S1.pkl"

@st.cache_data
def load_data(path):
    with open(path, 'rb') as f:
        data = pickle.load(f, encoding='latin1')
    return data

data = load_data(file_path)

ppg = data['signal']['wrist']['BVP']
acc = data['signal']['wrist']['ACC']
eda = data['signal']['wrist']['EDA']
temp = data['signal']['wrist']['TEMP']
hr = data['label']

# Ensure all signals are the same length
min_len = min(len(hr), len(eda), len(temp), len(acc))
hr = hr[:min_len]
eda = eda[:min_len]
temp = temp[:min_len]
acc = acc[:min_len]

# Compute accelerometer magnitude
acc_mag = np.linalg.norm(acc, axis=1)

# Create main dataframe
df = pd.DataFrame({
    'HR': hr,
    'EDA': eda.flatten(),
    'TEMP': temp.flatten(),
    'ACC_MAG': acc_mag
})

# ------------------------------------------------------------
# KPI SECTION
# ------------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)
col1.metric("Avg HR", round(df['HR'].mean(),2))
col2.metric("Max HR", round(df['HR'].max(),2))
col3.metric("Avg EDA", round(df['EDA'].mean(),3))
col4.metric("Avg Activity", round(df['ACC_MAG'].mean(),3))

st.divider()

# ------------------------------------------------------------
# SIGNAL EXPLORER
# ------------------------------------------------------------

st.subheader("Signal Explorer")
signal_choice = st.selectbox("Select Signal", df.columns)

fig_signal = px.line(
    df,
    y=signal_choice,
    title=f"{signal_choice} Over Time",
    template="plotly_dark"
)
st.plotly_chart(fig_signal, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# CORRELATION MATRIX
# ------------------------------------------------------------

st.subheader("Feature Correlation Matrix")
corr = df.corr()

fig_corr = px.imshow(
    corr,
    text_auto=True,
    color_continuous_scale='RdBu_r',
    template="plotly_dark"
)
st.plotly_chart(fig_corr, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# 3D PHYSIOLOGICAL SPACE
# ------------------------------------------------------------

st.subheader("3D Physiological State Space")
fig_3d = px.scatter_3d(
    df.sample(min(5000, len(df))),
    x='ACC_MAG',
    y='HR',
    z='EDA',
    color='TEMP',
    template="plotly_dark",
    opacity=0.6
)
st.plotly_chart(fig_3d, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# PCA STATE VIEW
# ------------------------------------------------------------

st.subheader("PCA State Projection")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df[['HR','EDA','TEMP','ACC_MAG']])

pca = PCA(n_components=2)
components = pca.fit_transform(X_scaled)
df_pca = pd.DataFrame(components, columns=['PC1','PC2'])

fig_pca = px.scatter(
    df_pca.sample(min(5000, len(df_pca))),
    x='PC1',
    y='PC2',
    template="plotly_dark"
)
st.plotly_chart(fig_pca, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# CLUSTERING
# ------------------------------------------------------------

st.subheader("Physiological Clustering")
kmeans = KMeans(n_clusters=3, random_state=42)
clusters = kmeans.fit_predict(X_scaled)
df['Cluster'] = clusters

fig_cluster = px.scatter_3d(
    df.sample(min(5000, len(df))),
    x='ACC_MAG',
    y='HR',
    z='EDA',
    color='Cluster',
    template="plotly_dark"
)
st.plotly_chart(fig_cluster, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# ANOMALY PREVIEW
# ------------------------------------------------------------

st.subheader("Anomaly Indicator (Z-Score)")
df['HR_z'] = zscore(df['HR'])

fig_z = px.line(
    df,
    y='HR_z', 
    template="plotly_dark",
    title="HR Z-Score Over Time"
)
fig_z.add_hline(y=3, line_dash="dash", line_color="red")
fig_z.add_hline(y=-3, line_dash="dash", line_color="red")
st.plotly_chart(fig_z, use_container_width=True)
st.divider()

# ------------------------------------------------------------
# ACTIVITY METRICS
# ------------------------------------------------------------

st.subheader("Activity-Wise Physiological Metrics")

activity_data = {
    'Activity': [
        'Sitting still', 'Ascending/Descending stairs', 'Table Soccer', 
        'Cycling', 'Driving car', 'Lunch break', 'Walking', 'Working'
    ],
    'Duration_min': [10, 5, 5, 8, 15, 30, 10, 20]
}

activity_df = pd.DataFrame(activity_data)

# Sampling rate of the wrist sensor (Hz)
sampling_rate = 64
activity_df['Start_idx'] = ((activity_df['Duration_min'].cumsum() - activity_df['Duration_min']) * 60 * sampling_rate).astype(int)
activity_df['End_idx'] = (activity_df['Duration_min'].cumsum() * 60 * sampling_rate).astype(int)

# ✅ Compute number of samples per activity
activity_df['Num_Samples'] = activity_df['End_idx'] - activity_df['Start_idx']

# Compute average metrics per activity
activity_df['Avg_HR'] = [
    df['HR'].iloc[start:end].mean() for start, end in zip(activity_df['Start_idx'], activity_df['End_idx'])
]
activity_df['Avg_EDA'] = [
    df['EDA'].iloc[start:end].mean() for start, end in zip(activity_df['Start_idx'], activity_df['End_idx'])
]
activity_df['Avg_TEMP'] = [
    df['TEMP'].iloc[start:end].mean() for start, end in zip(activity_df['Start_idx'], activity_df['End_idx'])
]
activity_df['Avg_ACC'] = [
    df['ACC_MAG'].iloc[start:end].mean() for start, end in zip(activity_df['Start_idx'], activity_df['End_idx'])
]

st.subheader("Number of Samples per Activity")
import plotly.express as px

# Bar chart of number of samples per activity
fig_samples = px.bar(
    activity_df,
    x='Activity',
    y='Num_Samples',
    text='Num_Samples',
    title='Number of Samples per Activity',
    template='plotly_dark'
)

# Show in Streamlit
st.plotly_chart(fig_samples, use_container_width=True)
st.success("Dashboard Loaded Successfully.")