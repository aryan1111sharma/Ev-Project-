# Assignment 04 – Explainable AI & Governance in AI Systems

**Date:** April 24, 2026  
**Student Name:** Aryan Sally  
**Student Email:** aryansally009@gmail.com  
**Subject:** Ethics & Governance in AI  
**Assignment:** 04 – Explainable AI & Fairness Analysis

---

## 1. Aim and Objectives

### Aim
To build and evaluate a machine learning classification model on income prediction data, apply explainability techniques to interpret model decisions, perform a fairness audit across gender groups, and propose an AI Governance Framework to mitigate identified risks.

### Objectives
1. Generate and preprocess a realistic synthetic dataset modelled on adult income demographics.
2. Train a Logistic Regression classifier and evaluate its predictive accuracy.
3. Use model coefficients as a proxy for feature importance to explain model decisions.
4. Measure and compare approval rates across male and female subgroups to detect bias.
5. Interpret the top contributing features using Explainable AI (XAI) principles.
6. Propose an AI governance framework addressing policy, risk, auditing, and human oversight.

---

## 2. Dataset Description

| Property | Value |
|---|---|
| **File** | `adult_cleaned_sample.csv` |
| **Rows** | 600 |
| **Columns** | 12 |
| **Target Variable** | `income` (binary: 0 = ≤$50K, 1 = >$50K) |
| **Source** | Synthetic dataset modelled on UCI Adult Census structure |

### Features

| Feature | Type | Description |
|---|---|---|
| age | Numeric | Age of individual (18–69) |
| workclass | Categorical | Employment sector (Private, Self-emp, Gov, Without-pay) |
| education | Categorical | Highest qualification attained |
| marital-status | Categorical | Marital status |
| occupation | Categorical | Job category |
| relationship | Categorical | Relationship role |
| race | Categorical | Racial group |
| sex | Binary | 0 = Female, 1 = Male |
| capital-gain | Numeric | Investment capital gain |
| capital-loss | Numeric | Investment capital loss |
| hours-per-week | Numeric | Weekly working hours |
| income | Binary | Target: 0 = low income, 1 = high income |

### Data Bias Introduction
A deliberate gender bias was introduced during data generation: the base probability of `income=1` was set 12 percentage points higher for males (`sex=1`) than for females (`sex=0`). This mirrors documented real-world wage and income disparities and was used to simulate and subsequently detect algorithmic bias.

---

## 3. Methodology

### 3.1 Tools & Libraries

```python
Python 3.14.3
pandas  2.3.3   – Data loading and manipulation
numpy   2.2.6   – Numerical computation
scikit-learn 1.7.1 – ML pipeline (LabelEncoder, StandardScaler,
                      LogisticRegression, train_test_split, accuracy_score)
matplotlib 3.10.5 – Visualisation
```

### 3.2 Full Script (`xai_assignment.py`)

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Step 1 – Generate synthetic dataset
np.random.seed(42)
n = 600

age = np.random.randint(18, 70, n)
workclass_opts  = ['Private', 'Self-emp', 'Gov', 'Without-pay']
education_opts  = ['Bachelors', 'HS-grad', 'Masters', 'Doctorate',
                   'Some-college', 'Assoc']
marital_opts    = ['Married', 'Never-married', 'Divorced',
                   'Separated', 'Widowed']
occupation_opts = ['Tech-support', 'Craft-repair', 'Sales',
                   'Exec-managerial', 'Prof-specialty',
                   'Handlers-cleaners', 'Machine-op', 'Other-service']
relationship_opts = ['Wife', 'Own-child', 'Husband',
                     'Not-in-family', 'Unmarried']
race_opts = ['White', 'Black', 'Asian', 'Other']

sex = np.random.choice([0, 1], n, p=[0.45, 0.55])   # slight male skew

workclass    = np.random.choice(workclass_opts, n)
education    = np.random.choice(education_opts, n)
marital      = np.random.choice(marital_opts, n)
occupation   = np.random.choice(occupation_opts, n)
relationship = np.random.choice(relationship_opts, n)
race         = np.random.choice(race_opts, n)

capital_gain   = np.where(np.random.rand(n) < 0.15,
                           np.random.randint(1000, 20000, n), 0)
capital_loss   = np.where(np.random.rand(n) < 0.10,
                           np.random.randint(100, 3000, n), 0)
hours_per_week = np.random.randint(10, 80, n)

edu_score = pd.Series(education).map({
    'Doctorate': 0.75, 'Masters': 0.65, 'Bachelors': 0.50,
    'Assoc': 0.40, 'Some-college': 0.35, 'HS-grad': 0.25
}).values

base_prob = (0.30
             + 0.12 * sex          # gender bias injected here
             + 0.15 * edu_score
             + 0.003 * (age - 18) / 52
             + 0.000005 * capital_gain
             + 0.002 * (hours_per_week - 10) / 70)
base_prob = np.clip(base_prob, 0.05, 0.95)
income = (np.random.rand(n) < base_prob).astype(int)

df = pd.DataFrame({
    'age': age, 'workclass': workclass, 'education': education,
    'marital-status': marital, 'occupation': occupation,
    'relationship': relationship, 'race': race, 'sex': sex,
    'capital-gain': capital_gain, 'capital-loss': capital_loss,
    'hours-per-week': hours_per_week, 'income': income,
})
df.to_csv('adult_cleaned_sample.csv', index=False)

# Step 2 – Load
df = pd.read_csv('adult_cleaned_sample.csv')

# Step 3 – Preprocess (LabelEncoder on categorical columns)
le = LabelEncoder()
cat_cols = ['workclass', 'education', 'marital-status',
            'occupation', 'relationship', 'race']
for col in cat_cols:
    df[col] = le.fit_transform(df[col])

# Step 4 – Split features / target
X = df.drop(columns=['income'])
y = df['income']

# Step 5 – Train/test split (80/20)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42)

# Scale features for stable convergence
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

# Step 6 – Train Logistic Regression
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_s, y_train)

# Step 7 – Accuracy
y_pred = model.predict(X_test_s)
acc = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {acc:.4f}")

# Step 8 – Feature importance (sorted coefficients)
coef_df = pd.DataFrame({
    'Feature': X.columns,
    'Coefficient': model.coef_[0]
}).sort_values('Coefficient', ascending=False)
print(coef_df.to_string(index=False))

# Step 9 – Approval rates by gender
test_df = X_test.copy()
test_df['predicted'] = y_pred
male_approval   = test_df.loc[test_df['sex']==1, 'predicted'].mean()
female_approval = test_df.loc[test_df['sex']==0, 'predicted'].mean()
print(f"Male approval rate:   {male_approval:.4f}")
print(f"Female approval rate: {female_approval:.4f}")

# Step 10 – Bar chart
fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(['Female', 'Male'], [female_approval, male_approval],
       color=['#E07B8A', '#5B8DB8'], width=0.5, edgecolor='black')
ax.set_title('Approval Rate Comparison: Male vs Female')
ax.set_ylabel('Approval Rate')
ax.set_ylim(0, 1)
plt.tight_layout()
plt.savefig('approval_rate_comparison.png', dpi=150)
```

---

## 4. Results

### 4.1 Model Accuracy

| Metric | Value |
|---|---|
| **Test Set Accuracy** | **57.50%** |
| Training samples | 480 |
| Test samples | 120 |
| Model | Logistic Regression (max_iter=1000, StandardScaler) |

### 4.2 Feature Importance (Model Coefficients — Sorted Descending)

| Rank | Feature | Coefficient | Direction |
|---|---|---|---|
| 1 | **sex** | **+0.3053** | Positive (male → higher income) |
| 2 | **age** | **+0.1904** | Positive (older → higher income) |
| 3 | **race** | **+0.0708** | Positive |
| 4 | **capital-gain** | **+0.0186** | Positive |
| 5 | capital-loss | −0.0061 | Negative |
| 6 | occupation | −0.0350 | Negative |
| 7 | workclass | −0.0495 | Negative |
| 8 | relationship | −0.0681 | Negative |
| 9 | marital-status | −0.0684 | Negative |
| 10 | hours-per-week | −0.0780 | Negative |
| 11 | education | −0.1723 | Negative |

### 4.3 Approval Rates by Gender

| Group | Approval Rate | Percentage |
|---|---|---|
| **Male** (sex = 1) | **0.5652** | **56.52%** |
| **Female** (sex = 0) | **0.0392** | **3.92%** |
| **Disparity (M − F)** | **0.5260** | **52.60%** |

> **Finding:** Males received income approval at a rate 52.60 percentage points higher than females — a severe disparity that constitutes strong evidence of algorithmic gender bias.

### 4.4 Visualisation

The bar chart (`approval_rate_comparison.png`) visually confirms the dramatic difference between male and female predicted approval rates.

---

## 5. Explainability Analysis

### 5.1 Top 3 Feature Interpretations

#### Feature 1: `sex` (Coefficient = +0.3053)
`sex` is the **single most influential feature** in the model. With a coefficient of +0.3053, the model assigns the highest positive weight to being male (sex=1). This directly encodes the gender bias injected during data generation. In logistic regression, a higher positive coefficient means the feature strongly pushes the predicted probability toward `income=1`. Even after standard scaling, sex dominates all other features. This is a critical fairness violation: a protected attribute should not be the primary decision driver in any income-prediction or credit-scoring system.

#### Feature 2: `age` (Coefficient = +0.1904)
Age is the second most important feature. The positive coefficient indicates that older individuals are predicted to earn more — a relationship that reflects real-world career progression and experience accumulation. Unlike sex, this is a legitimate, non-protected predictor in many income models. However, since age can correlate with race and gender in certain datasets, it must be monitored as a potential proxy variable.

#### Feature 3: `race` (Coefficient = +0.0708)
Race carries the third highest (positive) coefficient. Race is a protected characteristic, and its positive contribution to model predictions raises serious fairness concerns. LabelEncoder assigns arbitrary integer values to race categories (Asian=0, Black=1, Other=2, White=3), meaning the model has learned a spurious ordinal relationship that has no causal basis. This exemplifies why LabelEncoder is inappropriate for non-ordinal categorical variables and why race — as a protected attribute — should be carefully examined before inclusion in any deployed model.

### 5.2 Negative Coefficient Features
`education` has the strongest negative coefficient (−0.1723). This is counter-intuitive and is an artefact of LabelEncoder: categories are ordered alphabetically (Assoc=0, Bachelors=1, Doctorate=2, HS-grad=3, Masters=4, Some-college=5), meaning "Some-college" receives the highest numeric code even though it represents lower attainment than a doctorate. The model therefore learned an inverted relationship that has no real-world meaning — illustrating the dangers of inappropriate encoding for categorical variables.

---

## 6. Fairness Evaluation

### 6.1 Demographic Parity Analysis

Demographic Parity requires that the predicted positive rate (approval rate) be approximately equal across protected groups.

| Criterion | Observed Value | Acceptable Threshold | Status |
|---|---|---|---|
| Male approval rate | 56.52% | — | — |
| Female approval rate | 3.92% | — | — |
| Absolute disparity | **52.60%** | ≤ 5% | **FAIL — SEVERE BIAS** |
| Disparate Impact Ratio (F/M) | 0.069 | ≥ 0.80 | **FAIL** |

> The **Disparate Impact Ratio** of 0.069 means females are approved at only 6.9% of the rate of males. The "4/5ths rule" (US EEOC) considers a ratio below 0.80 as evidence of adverse impact. This model fails catastrophically.

### 6.2 Bias Detection Verdict

**Bias detected: YES — SEVERE**

The model exhibits extreme gender bias. The primary cause is that `sex` was used as a direct input feature and carries the highest model coefficient. The 52.60 percentage point disparity in approval rates is ethically unacceptable and would be legally actionable under GDPR Article 22, the EU AI Act, and US Equal Credit Opportunity Act (ECOA) in any real deployment.

---

## 7. Result Analysis Questions

### Q1: Is the model fair?

**No, the model is not fair.** The model predicts income approval for females at only 3.92% versus 56.52% for males — a gap of 52.60 percentage points. This constitutes a severe violation of Demographic Parity. The model's reliance on `sex` as its top predictive feature (highest coefficient at +0.3053) directly encodes a protected attribute bias. A fair model must either remove `sex` as a feature, apply fairness constraints during training (e.g., Reweighing, Prejudice Remover), or post-process predictions to equalize approval rates. As currently built, this model should not be deployed in any real-world decision-making context.

### Q2: Which feature dominates decisions?

**`sex` dominates model decisions**, holding the highest standardized coefficient at +0.3053. This means that, after scaling all features to comparable units, being male contributes more to a positive income prediction than any other single variable — more than age (+0.1904), education (−0.1723), or hours worked (−0.0780). This dominance of a protected demographic attribute confirms that the model is using gender as its primary classification signal rather than economically meaningful factors like occupation, education level, or work hours. `age` is the second most important feature at +0.1904, representing a legitimate predictor of career seniority, but its influence is still significantly smaller than `sex`.

### Q3: Does accuracy hide bias?

**Yes, accuracy can and does hide bias.** The model achieves 57.50% accuracy — which sounds modestly reasonable — yet simultaneously produces a 52.60% disparity in approval rates between males and females. A model can achieve acceptable aggregate accuracy while being deeply unfair to a subgroup if that subgroup is small or if the majority group's correct predictions dominate the overall metric. In this case, since males make up approximately 55% of the dataset and are predicted positively far more often, the overall accuracy metric does not reveal the near-zero approval rate for females. This demonstrates why accuracy alone is an insufficient measure of model quality in high-stakes applications, and why group-disaggregated metrics (approval rates, false positive rates per group, equalized odds) must always accompany aggregate performance reporting.

---

## 8. Ethical Discussion Questions

### Q1: Can explainability remove bias completely?

**No, explainability alone cannot remove bias — it can only reveal it.** Explainability tools such as SHAP values, LIME, and model coefficients expose which features drive decisions and to what degree, but they do not alter the model's behavior. In this assignment, the coefficients clearly showed that `sex` was the most impactful feature (+0.3053), making the bias visible. However, the bias only disappears when corrective action is taken: removing the protected attribute from features, applying algorithmic fairness constraints, reweighting training samples, or post-processing predictions. Explainability is a necessary first step in the governance pipeline — a diagnostic tool — but it must be coupled with active debiasing interventions to produce equitable outcomes.

### Q2: Should fairness override accuracy?

**In high-stakes domains, yes — fairness should take precedence over marginal accuracy gains.** When a model is used to determine access to income, credit, employment, or social services, the consequences of systematically disadvantaging a protected group are far more severe than a small reduction in predictive accuracy. Sacrificing 2–5% accuracy to achieve demographic parity is ethically and legally justifiable; sustaining a 52.60% gender approval gap for the sake of accuracy figures is not. That said, fairness and accuracy are not always in opposition — better data collection, more representative training sets, and principled feature engineering can improve both simultaneously. The goal should be to maximize fairness subject to a minimum acceptable accuracy threshold, rather than treating the two as fundamentally incompatible trade-offs.

### Q3: Who is responsible for AI decisions?

**Responsibility for AI decisions is distributed across multiple stakeholders**, but ultimately rests with the organizations that deploy the system. Data scientists are responsible for ensuring training data is representative and preprocessing choices do not introduce artifacts. ML engineers are responsible for validating model fairness before deployment. Product managers and executives are responsible for governance frameworks, approval gates, and audit requirements. Regulators (under GDPR, EU AI Act) create the legal accountability structure. However, when an AI system causes harm — such as discriminatory denial of income approvals — the deploying organization bears primary legal and ethical liability. The "the model decided" defense is explicitly rejected under EU AI Act Article 9, which requires human oversight for high-risk AI applications. Ultimately, AI is a tool built and deployed by people, and people remain responsible for its consequences.

### Q4: Can transparency violate privacy?

**Yes, transparency and privacy can be in direct tension.** Full model transparency — publishing training data, feature weights, and decision logic — can inadvertently expose personal information embedded in the training data, enable adversarial actors to game the system (e.g., adjusting their reported attributes to guarantee approval), or reveal sensitive correlations about demographic groups. For example, disclosing that `race` has a positive coefficient reveals how racial groups are scored, which could expose discriminatory patterns but also enable reverse-engineering of individual decisions. The EU GDPR's "right to explanation" (Article 22) and the EU AI Act's transparency requirements must therefore be balanced against data minimization principles. In practice, this is navigated through differential privacy techniques, releasing aggregate explanations rather than individual ones, and designing explanation outputs that are informative without being reconstructable.

---

## 9. AI Governance Framework

### 9.1 Overview

The following framework addresses the governance requirements for deploying an income-prediction model responsibly, particularly given the detected gender bias.

### 9.2 Pillar 1 — Policy & Regulation

| Requirement | Detail |
|---|---|
| **Legal compliance** | GDPR Article 22 (right to explanation), EU AI Act (high-risk AI classification), US ECOA (anti-discrimination in credit) |
| **Prohibited inputs** | Protected attributes (sex, race, religion) must not be direct model features |
| **Pre-deployment gate** | Fairness audit must pass (Demographic Parity ratio ≥ 0.80) before any production deployment |
| **Model cards** | Every model version must have a published Model Card documenting training data, known limitations, and fairness metrics |

### 9.3 Pillar 2 — Risk Management

| Risk | Severity | Mitigation |
|---|---|---|
| Gender approval disparity (52.60%) | **Critical** | Remove `sex` feature; apply Reweighing or Prejudice Remover |
| Race as model input (coef +0.0708) | **High** | Remove or apply fairness-aware encoding |
| Low accuracy (57.50%) | **Medium** | Feature engineering, ensemble methods, more training data |
| Label encoding artifacts | **Medium** | Replace LabelEncoder with OneHotEncoder for nominal categories |
| Model over-reliance on single feature | **High** | Regularization (higher C penalty), feature ablation studies |

### 9.4 Pillar 3 — Auditing & Monitoring

- **Pre-deployment audit:** Full fairness assessment using Demographic Parity, Equalized Odds, and Calibration across all protected groups before any production release.
- **Quarterly audits:** Ongoing monitoring of model predictions in production using real decision outcomes, not just held-out test sets.
- **Drift detection:** Statistical tests (PSI, KL divergence) to detect data or concept drift that may re-introduce bias over time.
- **Decision logs:** All model predictions (with timestamp, input features, output score) must be retained for a minimum of 3 years to enable retrospective audits.
- **Third-party audits:** Annual independent algorithmic audit by a certified AI auditing body.

### 9.5 Pillar 4 — Human-in-the-Loop (HITL)

| Trigger | Human Action Required |
|---|---|
| Prediction confidence 0.45–0.55 (borderline) | Manual case review by a trained officer |
| Individual appeals submitted | Full human re-evaluation with explanation |
| Anomalous batch approval rate (>10% shift) | Incident escalation to AI ethics board |
| New demographic subgroup identified | Subgroup fairness analysis before continued deployment |

The HITL requirement ensures that no individual's rights are determined solely by an automated system, in compliance with GDPR Article 22(2)(b) and EU AI Act Article 14.

---

## 10. Conclusion

This assignment demonstrated the end-to-end lifecycle of an Explainable AI and governance analysis on an income prediction task. A Logistic Regression model was trained on a 600-row synthetic dataset and achieved a test accuracy of **57.50%**. Explainability analysis via model coefficients revealed that `sex` was the dominant feature (coefficient +0.3053), followed by `age` (+0.1904) and `race` (+0.0708).

The fairness audit uncovered a severe disparity: the model approved income applications for **56.52% of males** but only **3.92% of females** — a gap of **52.60 percentage points** — with a Disparate Impact Ratio of 0.069, well below the legally acceptable threshold of 0.80. This result illustrates a critical lesson: aggregate accuracy metrics can mask profound unfairness in subgroup outcomes.

The ethical discussion highlighted that explainability is a diagnostic instrument, not a remedy; that fairness must take precedence over accuracy in high-stakes decisions; that responsibility for AI harm lies with deploying organizations rather than the technology itself; and that full transparency carries privacy risks requiring careful management. The proposed governance framework — spanning policy compliance, risk-tiered mitigations, quarterly audits, and mandatory human oversight — provides a practical blueprint for responsible AI deployment. Ultimately, this assignment reinforces that trustworthy AI demands not only technical competence but ethical accountability at every stage of the machine learning pipeline.

---

*Report generated: April 24, 2026*  
*Files: `adult_cleaned_sample.csv`, `xai_assignment.py`, `approval_rate_comparison.png`, `XAI_Assignment_Report.md`*
