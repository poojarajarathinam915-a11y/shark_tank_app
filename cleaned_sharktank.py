import pandas as pd

# Load the dataset
df = pd.read_csv(r"C:\Users\Pooja\Downloads\ShartankIndiaAllPitches.csv")

# Clean column names
df.columns = df.columns.str.strip()

# Clean cell values
df = df.apply(lambda col: col.map(lambda x: x.strip() if isinstance(x, str) else x))

# Fix numeric conversions
df['Investment Amount (In Lakhs INR)'] = (
    df['Investment Amount (In Lakhs INR)'].astype(str).str.replace(',', '', regex=False).astype(float)
)

df['Debt (In lakhs INR)'] = (
    df['Debt (In lakhs INR)'].astype(str).str.replace(',', '', regex=False).astype(float)
)

# Save to new CSV file
df.to_csv(r"C:\Users\Pooja\Downloads\cleaned_sharktank.csv", index=False)
