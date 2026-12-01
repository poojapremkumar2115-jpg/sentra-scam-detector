import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from normalize import clean_and_normalize

def main():
    df = pd.read_csv("ml/data/sentra_dataset.csv")
    df["clean_text"] = df["text"].apply(clean_and_normalize)

    X_train, X_test, y_train, y_test = train_test_split(
        df["clean_text"], df["label"], test_size=0.20, random_state=42, stratify=df["label"]
    )

    vectorizer = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=5000)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=6000)),
    ])

    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=2.0),
        "Naive Bayes": MultinomialNB(),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    }

    print(f"\nDataset Size: {len(df)} | Train: {len(X_train)} | Test: {len(X_test)}\n")
    print(f"{'Model':<22} {'Accuracy':<10} {'Precision':<10} {'Recall':<10} {'F1-Score':<10}")
    print("-" * 62)

    best_name, best_model, best_f1, best_cm = None, None, -1.0, None
    for name, model in models.items():
        model.fit(X_train_vec, y_train)
        preds = model.predict(X_test_vec)
        acc = accuracy_score(y_test, preds)
        prec = precision_score(y_test, preds)
        rec = recall_score(y_test, preds)
        f1 = f1_score(y_test, preds)
        print(f"{name:<22} {acc:<10.4f} {prec:<10.4f} {rec:<10.4f} {f1:<10.4f}")

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model
            best_cm = confusion_matrix(y_test, preds)

    print(f"\nBest Model: {best_name} (F1 = {best_f1:.4f})")
    print("Confusion Matrix (Test Set):")
    print(best_cm)

    # Refit best model on full dataset and save to ml/artifacts/
    X_all = vectorizer.fit_transform(df["clean_text"])
    best_model.fit(X_all, df["label"])

    joblib.dump(vectorizer, "ml/artifacts/vectorizer.joblib")
    joblib.dump(best_model, "ml/artifacts/model.joblib")
    print("\nSaved artifacts to ml/artifacts/model.joblib & vectorizer.joblib")

if __name__ == "__main__":
    main()