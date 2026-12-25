# 🌴 Tripmates: Tourist Visit Mode Classification

**Ghefira Salsabila** (202310370311372), Informatics, Universitas Muhammadiyah Malang

## 1. Project Description

### Background
People travel solo, as couples, with family, with friends, or for business. Knowing which group tends to visit a place, and when, can help tourism providers plan their services and promotions.

### Objectives
- Classify the visit mode (`VisitMode`) from the visit time, the visitor's origin, and the attraction.
- Compare several machine learning and deep learning models.
- Deploy the result as a web app that is easy for general users.

### Dataset
[Tourism Dataset, Mendeley Data](https://data.mendeley.com/datasets/h58s544674/1) by choirul huda (CC BY 4.0). It covers visits in Bali, Malang, and Yogyakarta: **52,930 rows** and 22 columns after merging, with 5 target classes.

## 2. Installation Steps
Requires Python 3.12 (64-bit).

```bash
git clone https://github.com/ghefirasals/ghefira-372-UAP-tourism-classification.git
cd ghefira-372-UAP-tourism-classification
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
The app opens at `https://ghefira-372-uap-tourism-classification.streamlit.app/`.

## 3. Model Description

### Preprocessing
One-hot encoding of 9 features, with rare categories grouped. `Rating`, `UserId`, and `TransactionId` are not used. The data is split about 80/20 by user to prevent data leakage.

### Models
| Model | Description |
|---|---|
| Logistic Regression | Linear model, tuned with grid search |
| Random Forest | Tree ensemble, tuned with grid search, used in the web app |
| Feedforward Neural Network | Dense 128 and 64, dropout, early stopping |
| Ensemble | Average probability of the three models |

### Performance Analysis
- Random Forest was chosen as the main model based on its cross-validation macro F1.
- Class weights help the models recognise small classes, but lower the accuracy below the majority-class baseline.
- Macro F1 is more than twice the baseline, but overall performance is still weak because the available features do not separate the visit modes well.
- Adding data such as group size, age, or budget could improve the results.

## 4. Results and Analysis

<!--TABLE-->
| Model | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) |
|---|---|---|---|---|---|
| Baseline | 0.4162 | 0.0832 | 0.2000 | 0.1176 | 0.2446 |
| Logistic Regression | 0.3496 | 0.3000 | 0.3800 | 0.2749 | 0.3750 |
| Random Forest | 0.3809 | 0.3032 | 0.3673 | 0.2818 | 0.3915 |
| FNN | 0.3423 | 0.3005 | 0.3518 | 0.2817 | 0.3700 |
<!--END-->

The baseline always predicts "Couples". It has the highest accuracy but cannot recognise any other class, which is why macro F1 is used as the main metric. Confusion matrices and classification reports are in the project notebook (`.ipynb`). The web app explains each prediction using SHAP.

## 5. Live Demo
[Open Tripmates](https://ghefira-372-uap-tourism-classification.streamlit.app/)
