import joblib
import numpy as np

model = joblib.load('models/anupam_model.pkl')
features = np.array([[15, 0, 50]])  # 15L investment, no debt, 50% equity
prediction = model.predict(features)[0]
print("Prediction:", prediction)
