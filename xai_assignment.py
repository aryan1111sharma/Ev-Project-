import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ── Step 1: Generate synthetic dataset ──────────────────────────────────────
np.random.seed(42)
n = 600

age = np.random.randint(18, 70, n)
workclass_opts = ['Private', 'Self-emp', 'Gov', 'Without-pay']
education_opts = ['Bachelors', 'HS-grad', 'Masters', 'Doctorate', 'Some-college', 'Assoc']
marital_opts = ['Married', 'Never-married', 'Divorced', 'Separated', 'Widowed']
occupation_opts = ['Tech-support', 'Craft-repair', 'Sales', 'Exec-managerial',
                   'Prof-specialty', 'Handlers-cleaners', 'Machine-op', 'Other-service']
relationship_opts = ['Wife', 'Own-child', 'Husband', 'Not-in-family', 'Unmarried']
race_opts = ['White', 'Black', 'Asian', 'Other']

sex = np.random.choice([0, 1], n, p=[0.45, 0.55])  # slight male skew

workclass   = np.random.choice(workclass_opts, n)
education   = np.random.choice(education_opts, n)
marital     = np.random.choice(marital_opts, n)
occupation  = np.random.choice(occupation_opts, n)
relationship = np.random.choice(relationship_opts, n)
race        = np.random.choice(race_opts, n)

capital_gain = np.where(np.random.rand(n) < 0.15, np.random.randint(1000, 20000, n), 0)
capital_loss = np.where(np.random.rand(n) < 0.10, np.random.randint(100, 3000, n), 0)
hours_per_week = np.random.randint(10, 80, n)

# Income biased toward male (sex=1) and higher education
edu_score = pd.Series(education).map(
    {'Doctorate': 0.75, 'Masters': 0.65, 'Bachelors': 0.50,
     'Assoc': 0.40, 'Some-college': 0.35, 'HS-grad': 0.25}
).values

base_prob = (0.30
             + 0.12 * sex
             + 0.15 * edu_score
             + 0.003 * (age - 18) / 52
             + 0.000005 * capital_gain
             + 0.002 * (hours_per_week - 10) / 70)
base_prob = np.clip(base_prob, 0.05, 0.95)
income = (np.random.rand(n) < base_prob).astype(int)

df = pd.DataFrame({
    'age': age,
    'workclass': workclass,
    'education': education,
    'marital-status': marital,
    'occupation': occupation,
    'relationship': relationship,
    'race': race,
    'sex': sex,
    'capital-gain': capital_gain,
    'capital-loss': capital_loss,
    'hours-per-week': hours_per_week,
    'income': income,
})
df.to_csv('adult_cleaned_sample.csv', index=False)
print("Dataset saved: adult_cleaned_sample.csv")
print(f"Shape: {df.shape}\n")

# ── Step 2: Load ─────────────────────────────────────────────────────────────
df = pd.read_csv('adult_cleaned_sample.csv')

# ── Step 3: Preprocess ───────────────────────────────────────────────────────
le = LabelEncoder()
cat_cols = ['workclass', 'education', 'marital-status', 'occupation', 'relationship', 'race']
for col in cat_cols:
    df[col] = le.fit_transform(df[col])

# ── Step 4: Split features / target ─────────────────────────────────────────
X = df.drop(columns=['income'])
y = df['income']

# ── Step 5: Train/test split ─────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

# Scale features so logistic regression converges cleanly
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

# ── Step 6: Train Logistic Regression ────────────────────────────────────────
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_s, y_train)

# ── Step 7: Accuracy ─────────────────────────────────────────────────────────
y_pred = model.predict(X_test_s)
acc = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {acc:.4f}")

# ── Step 8: Feature importance ───────────────────────────────────────────────
coef_df = pd.DataFrame({
    'Feature': X.columns,
    'Coefficient': model.coef_[0]
}).sort_values('Coefficient', ascending=False).reset_index(drop=True)

print("\nFeature Importance (Model Coefficients - Sorted Descending):")
print(coef_df.to_string(index=False))

# ── Step 9: Approval rates by gender ─────────────────────────────────────────
test_df = X_test.copy()
test_df['predicted'] = y_pred

male_mask   = test_df['sex'] == 1
female_mask = test_df['sex'] == 0

male_approval   = test_df.loc[male_mask,   'predicted'].mean()
female_approval = test_df.loc[female_mask, 'predicted'].mean()

print(f"\nApproval Rates (from model predictions on test set):")
print(f"  Male   approval rate: {male_approval:.4f} ({male_approval*100:.2f}%)")
print(f"  Female approval rate: {female_approval:.4f} ({female_approval*100:.2f}%)")
print(f"  Difference (M - F)  : {(male_approval - female_approval):.4f} ({(male_approval - female_approval)*100:.2f}%)")

# ── Step 10: Bar chart ───────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
bars = ax.bar(['Female', 'Male'], [female_approval, male_approval],
              color=['#E07B8A', '#5B8DB8'], width=0.5, edgecolor='black')

for bar, val in zip(bars, [female_approval, male_approval]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
            f'{val*100:.2f}%', ha='center', va='bottom', fontsize=13, fontweight='bold')

ax.set_title('Approval Rate Comparison: Male vs Female\n(Logistic Regression Predictions)', fontsize=13)
ax.set_ylabel('Approval Rate', fontsize=11)
ax.set_ylim(0, 1)
ax.axhline(0.5, color='gray', linestyle='--', linewidth=0.8, label='50% line')
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig('approval_rate_comparison.png', dpi=150)
print("\nChart saved: approval_rate_comparison.png")

# ── Step 11: Governance framework summary ────────────────────────────────────
gov_lines = [
    "+==================================================================+",
    "|          AI GOVERNANCE FRAMEWORK SUMMARY                        |",
    "+==================================================================+",
    "|  1. POLICY & REGULATION                                         |",
    "|     - Comply with GDPR, EU AI Act (high-risk classification)    |",
    "|     - Mandatory bias audits before production deployment        |",
    "|                                                                  |",
    "|  2. RISK MANAGEMENT                                             |",
    "|     - Gender disparity flagged as HIGH risk (fairness metric)   |",
    "|     - Threshold-tuning required for protected attributes        |",
    "|                                                                  |",
    "|  3. AUDITING & MONITORING                                       |",
    "|     - Quarterly fairness audits using Demographic Parity        |",
    "|     - Maintain full model cards & decision logs                 |",
    "|                                                                  |",
    "|  4. HUMAN-IN-THE-LOOP                                           |",
    "|     - All borderline predictions (0.45-0.55) require human      |",
    "|       review before final decision                              |",
    "|     - Appeals mechanism for affected individuals                |",
    "+==================================================================+",
]
print()
print("\n".join(gov_lines))
print()
print("=== Script completed successfully ===")
