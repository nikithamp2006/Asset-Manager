import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset, random_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.neighbors import LocalOutlierFactor
from sklearn.decomposition import PCA

# ===============================
# LOAD DATA
# ===============================
X = np.load("features.npy")
print("Feature Shape:", X.shape)

# -------------------------------
# CLEAN + SCALE
# -------------------------------
X = np.nan_to_num(X)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("\n[DATA STATS]")
print("Mean:", np.mean(X_scaled))
print("Std:", np.std(X_scaled))

# Convert to tensor
X_tensor = torch.tensor(X_scaled, dtype=torch.float32)

# ===============================
# CLASSICAL MODELS
# ===============================
print("\n===== CLASSICAL MODELS =====")

iso = IsolationForest(contamination="auto", random_state=42)
iso.fit(X_scaled)
scores_iso = iso.decision_function(X_scaled)

svm = OneClassSVM(kernel='rbf', nu=0.05)
svm.fit(X_scaled)
scores_svm = svm.decision_function(X_scaled)

lof = LocalOutlierFactor(n_neighbors=20, novelty=True)
lof.fit(X_scaled)
scores_lof = lof.decision_function(X_scaled)

# PCA
pca = PCA(n_components=0.95)
X_pca = pca.fit_transform(X_scaled)
X_recon = pca.inverse_transform(X_pca)
recon_error_pca = np.mean((X_scaled - X_recon)**2, axis=1)
print("\n[PCA] Components Chosen:", pca.n_components_)
print("Error Mean:", recon_error_pca.mean())

# ===============================
# DENOISING AUTOENCODER
# ===============================
class DenoisingAE(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(dim, 128),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 16)
        )
        self.decoder = nn.Sequential(
            nn.Linear(16, 64),
            nn.ReLU(),
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Linear(128, dim)
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))

print("\n===== TRAINING DENOISING AUTOENCODER =====")
# Add small noise for denoising
noise_factor = 0.05
X_noisy = X_scaled + noise_factor * np.random.randn(*X_scaled.shape)
X_noisy_tensor = torch.tensor(X_noisy, dtype=torch.float32)

dataset = TensorDataset(X_noisy_tensor, X_tensor)
train_size = int(0.8 * len(dataset))
val_size = len(dataset) - train_size
train_ds, val_ds = random_split(dataset, [train_size, val_size])
train_loader = DataLoader(train_ds, batch_size=64, shuffle=True)
val_loader = DataLoader(val_ds, batch_size=64)

ae = DenoisingAE(X_scaled.shape[1])
optimizer = torch.optim.Adam(ae.parameters(), lr=0.001)
loss_fn = nn.MSELoss()
best_loss = float("inf")
patience = 10
counter = 0

for epoch in range(100):
    ae.train()
    train_loss = 0
    for batch in train_loader:
        x_noisy, x_clean = batch
        optimizer.zero_grad()
        output = ae(x_noisy)
        loss = loss_fn(output, x_clean)
        loss.backward()
        optimizer.step()
        train_loss += loss.item()
    
    # Validation
    ae.eval()
    val_loss = 0
    with torch.no_grad():
        for batch in val_loader:
            x_noisy, x_clean = batch
            output = ae(x_noisy)
            val_loss += loss_fn(output, x_clean).item()
    val_loss /= len(val_loader)
    
    print(f"Epoch {epoch+1}: Train={train_loss/len(train_loader):.6f} | Val={val_loss:.6f}")
    
    # Early stopping
    if val_loss < best_loss:
        best_loss = val_loss
        counter = 0
    else:
        counter += 1
        if counter >= patience:
            print("Early stopping triggered")
            break

with torch.no_grad():
    recon_ae = ae(X_tensor)
    recon_error_ae = torch.mean((X_tensor - recon_ae)**2, dim=1).numpy()

# ===============================
# STACKED BiLSTM AUTOENCODER
# ===============================
SEQ_LEN = 20

def create_sequences(data, seq_len):
    return np.array([data[i:i+seq_len] for i in range(len(data)-seq_len)])

X_seq = create_sequences(X_scaled, SEQ_LEN)
X_seq = torch.tensor(X_seq, dtype=torch.float32)

dataset_seq = TensorDataset(X_seq)
train_size = int(0.8 * len(dataset_seq))
val_size = len(dataset_seq) - train_size
train_ds, val_ds = random_split(dataset_seq, [train_size, val_size])
train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
val_loader = DataLoader(val_ds, batch_size=32)

class StackedBiLSTM(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.encoder = nn.LSTM(dim, 128, num_layers=2, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(128*2, 32)
        self.decoder_input = nn.Linear(32, 128*2)
        self.decoder = nn.LSTM(128*2, dim, batch_first=True)

    def forward(self, x):
        _, (h, _) = self.encoder(x)
        h_cat = torch.cat([h[-2], h[-1]], dim=1)
        z = self.fc(h_cat)
        z = self.decoder_input(z)
        z = z.unsqueeze(1).repeat(1, x.size(1), 1)
        out, _ = self.decoder(z)
        return out

print("\n===== TRAINING STACKED BiLSTM AUTOENCODER =====")
lstm = StackedBiLSTM(X_seq.shape[2])
optimizer = torch.optim.Adam(lstm.parameters(), lr=0.001)
loss_fn = nn.MSELoss()
best_loss = float("inf")
counter = 0

for epoch in range(80):
    lstm.train()
    train_loss = 0
    for batch in train_loader:
        x = batch[0]
        optimizer.zero_grad()
        output = lstm(x)
        loss = loss_fn(output, x)
        torch.nn.utils.clip_grad_norm_(lstm.parameters(), 1.0)
        loss.backward()
        optimizer.step()
        train_loss += loss.item()
    
    lstm.eval()
    val_loss = 0
    with torch.no_grad():
        for batch in val_loader:
            x = batch[0]
            output = lstm(x)
            val_loss += loss_fn(output, x).item()
    val_loss /= len(val_loader)
    
    print(f"Epoch {epoch+1}: Train={train_loss/len(train_loader):.6f} | Val={val_loss:.6f}")
    
    if val_loss < best_loss:
        best_loss = val_loss
        counter = 0
    else:
        counter += 1
        if counter >= patience:
            print("Early stopping triggered")
            break

with torch.no_grad():
    recon_lstm = lstm(X_seq)
    recon_error_lstm = torch.mean((X_seq - recon_lstm)**2, dim=(1,2)).numpy()

# ===============================
# FINAL SUMMARY
# ===============================
print("\n===== FINAL MODEL SUMMARY =====")
print(f"Isolation Forest Mean: {scores_iso.mean():.4f}")
print(f"SVM Mean: {scores_svm.mean():.4f}")
print(f"LOF Mean: {scores_lof.mean():.4f}")
print(f"PCA Error Mean: {recon_error_pca.mean():.4f}")
print(f"Denoising AE Error Mean: {recon_error_ae.mean():.4f}")
print(f"Stacked BiLSTM Error Mean: {recon_error_lstm.mean():.4f}")

print("\n✅ OPTIMIZED TRAINING COMPLETE (NORMAL PATTERN LEARNED)")

# Optional: You can combine AE, LSTM, PCA errors for ensemble anomaly score if needed