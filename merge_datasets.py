import pandas as pd
import os

print("📂 Loading datasets...")

# ✅ Paths
csic_path = r"C:\Users\renpa\OneDrive\Desktop\web_detect_forensic\datasets\csic_2010\csic_database.csv"
malicious_path = r"C:\Users\renpa\OneDrive\Desktop\web_detect_forensic\datasets\phishing_dataset\malicious_phish.csv"

# ✅ Load both datasets
csic_df = pd.read_csv(csic_path)
malicious_df = pd.read_csv(malicious_path)

print("✅ Loaded CSIC shape:", csic_df.shape)
print("✅ Loaded Malicious URLs shape:", malicious_df.shape)

# ✅ Clean & standardize CSIC data
csic_df = csic_df[['URL', 'classification']]
csic_df.rename(columns={'URL': 'text', 'classification': 'label'}, inplace=True)

# ✅ Clean & standardize Malicious URLs data
malicious_df.rename(columns={'url': 'text', 'type': 'label'}, inplace=True)

# ✅ Combine both datasets
merged_df = pd.concat([csic_df, malicious_df], ignore_index=True)

print("🔍 Checking merged data:")
print(merged_df.head())
print("Total rows:", len(merged_df))

# ✅ Save merged dataset
output_path = r"C:\Users\renpa\OneDrive\Desktop\web_detect_forensic\datasets\merged_web_dataset.csv"
merged_df.to_csv(output_path, index=False)

print(f"✅ Merged dataset saved to: {output_path}")
