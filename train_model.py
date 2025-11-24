import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# 📥 Load data
print("🔁 Loading data...")
df = pd.read_csv("sharktank_data.csv")

# 📦 Keep only relevant columns
df = df[[
    'Investment Amount (In Lakhs INR)', 'Debt (In lakhs INR)', 'Equity',
    'Anupam', 'Ashneer', 'Namita', 'Aman', 'Peyush', 'Vineeta', 'Ghazal'
]]

# 🧹 Clean data: Convert columns to numeric safely
df['Equity'] = pd.to_numeric(df['Equity'], errors='coerce')
df['Investment Amount (In Lakhs INR)'] = pd.to_numeric(df['Investment Amount (In Lakhs INR)'], errors='coerce')
df['Debt (In lakhs INR)'] = pd.to_numeric(df['Debt (In lakhs INR)'], errors='coerce')

# ❌ Drop rows with missing values
df.dropna(inplace=True)

sharks = ['Anupam', 'Ashneer', 'Namita', 'Aman', 'Peyush', 'Vineeta', 'Ghazal']
features = ['Investment Amount (In Lakhs INR)', 'Debt (In lakhs INR)', 'Equity']

print("🔁 Training models for each shark...\n")

for shark in sharks:
    print(f"📊 Distribution for {shark}:")
    print(df[shark].value_counts())

    # ⚠️ Skip if there's not enough variety in target
    if df[shark].nunique() < 2:
        print(f"⚠️ Not enough variety in target for {shark}. Skipping.\n")
        continue

    # 📂 Train-test split
    X = df[features]
    y = df[shark]  # ← Fixed this line (was y = d)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 🧠 Train model
    model = LogisticRegression()
    model.fit(X_train, y_train)

    # 💾 Save model
    joblib.dump(model, f"{shark.lower()}_model.pkl")
    print(f"✅ Model for {shark} saved as {shark.lower()}_model.pkl\n")

print("🎉 All possible models trained and saved successfully!")
