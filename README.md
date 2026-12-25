# Tripmates: Tourist Visit Mode Classification

Machine Learning final exam project: **Klasifikasi Jenis Rombongan Wisatawan (VisitMode) Berdasarkan Data Transaksi Pariwisata**.
Ghefira Salsabila (202310370311372), Informatics, Universitas Muhammadiyah Malang.

## Live demo
LINK_DEMO

## Project description
Travellers visit alone, as couples, with family, with friends or for business. This project predicts that visit mode from the visit time, the visitor's origin and the attraction, and presents it in a Streamlit web app.

## Dataset
huda, choirul huda (2023). *Tourism Dataset*, Mendeley Data, V1. https://doi.org/10.17632/h58s544674.1 (CC BY 4.0).

Tourist visits in Bali, Malang and Yogyakarta, taken from TripAdvisor. The nine tables are merged into 52,930 rows and 22 columns. Target: `VisitMode` (5 classes, imbalanced; Business is about 1%).

## Installation
Requires Python 3.12 (64-bit).

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Models
- **Preprocessing:** one-hot encoding of 9 features; categories seen fewer than 20 times are grouped. `Rating`, `UserId` and `TransactionId` are not used.
- **Split:** about 80/20, grouped by user so that no user appears in both sets.
- **Logistic Regression** and **Random Forest:** tuned with grid search and 3-fold cross-validation (macro F1).
- **Feedforward Neural Network:** 128 and 64 neurons with dropout and early stopping.
- **Ensemble:** average probability of the three models.
- **Explainability:** SHAP values of the Random Forest.

## Results and analysis
<!--TABLE-->
| Model | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) |
|---|---|---|---|---|---|
| Baseline | 0.4162 | 0.0832 | 0.2000 | 0.1176 | 0.2446 |
| Logistic Regression | 0.3496 | 0.3000 | 0.3800 | 0.2749 | 0.3750 |
| Random Forest | 0.3809 | 0.3032 | 0.3673 | 0.2818 | 0.3915 |
| FNN | 0.3423 | 0.3005 | 0.3518 | 0.2817 | 0.3700 |
<!--END-->

The baseline always predicts the most common class. Class weights make the models predict rare classes too, so accuracy falls below the baseline while macro F1 is more than twice as high. Random Forest is the main model, chosen by cross-validation score. Overall performance is weak: the available features do not separate the visit modes well. Features such as group size, age or budget might help. Confusion matrices and classification reports are in `UAP_VisitMode.ipynb`.
