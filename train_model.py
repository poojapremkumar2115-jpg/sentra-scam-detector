import re
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# 1. Starter English + Manglish Dataset (Scale this to 2,000+ rows later)
DATA = [
    # --- SCAM: KYC / BANKING ---
    ("Dear customer your SBI KYC has expired. Update immediately at http://sbi-kyc-update.xyz or account will be blocked.", 1),
    ("Urgent! Your bank account will be suspended today. Click bit.ly/kyc-verify to link PAN card now.", 1),
    ("HDFC Alert: Your netbanking is blocked due to incomplete KYC. Verify now: http://hdfc-secure.top", 1),
    ("Ningalude bank account block aakan pokunnu. Udan thanne KYC update cheyyuka: bit.ly/sbi-kyc", 1),
    ("Priya upabhokthave, ningalude ATM card block aayi. OTP share cheyyuka allel linkil click cheyyuka.", 1),
    ("PAN card update cheythillel innu rathri account freeze aakum. Click here http://kyc-bank.xyz", 1),
    ("Your UPI ID is deactivated. Send Rs 1 to verify or open tinyurl.com/upi-fix immediately.", 1),
    ("Ningalude Google Pay account hold cheythirikkunnu. Udan KYC complete cheyyan ee linkil keruka.", 1),
    ("SBI YONO account expired! Update PAN within 2 hours to avoid suspension: http://yono-verify.in", 1),
    ("Bankil ninnu vilikkunnu, ningalude card expire aayi, udan OTP parayuka.", 1),

    # --- SCAM: LOTTERY / PRIZE ---
    ("CONGRATULATIONS! You won Rs 25,00,000 in KBC Lottery! Contact WhatsApp +919876543210 to claim prize.", 1),
    ("You have been selected for a FREE iPhone 16 Pro! Pay Rs 499 shipping at http://win-prize.xyz", 1),
    ("Abhinandanangal! Ningalkku 10 laksham roopa lottery adichirikkunnu. Panam kittan ee linkil register cheyyuka.", 1),
    ("Ningalude numberinu 5 lakh sammana thuka labhichittundu. Claim cheyyan 500 roopa processing fee ayakkuka.", 1),
    ("Lucky draw winner! Rs 50,000 credited to your wallet. Click bit.ly/claim-cash to withdraw now!", 1),
    ("Onam bumper lucky draw! Ningalkku free smartphone kittiyittundu, udan address submit cheyyuka: tinyurl.com/free-gift", 1),
    ("Jio Lucky Winner! You won Rs 15 Lakhs. Pay registration fee immediately to receive amount.", 1),
    ("Ningalkku 2 lakh cash prize kitti! Udan thanne ee numberil call cheyyuka.", 1),

    # --- SCAM: JOB OFFER ---
    ("Part-time job offer! Earn Rs 5000 to Rs 8000 daily from home by liking YouTube videos. Message on Telegram.", 1),
    ("Work from home opportunity! No experience needed. Daily salary Rs 3000. Join now: bit.ly/easy-job", 1),
    ("Veetil irunnu divasavum 3000 roopa sampadikkam! Simple mobile job, registration fee 200 roopa mathram.", 1),
    ("Amazon part time hiring! Earn 4000 daily using smartphone. Contact HR on WhatsApp now.", 1),
    ("Online data entry job available. Daily payment guaranteed. Click http://job-fast.xyz to join.", 1),
    ("Part time joli undu, divasam 2000 kittum. Telegramil message ayakkuka udan thanne.", 1),
    ("Urgent hiring! Earn Rs 50,000/month just by reviewing hotels online. Limited slots!", 1),
    ("Veettil irunnu panam undakkam, investment illa, linkil click cheythu join cheyyuka.", 1),

    # --- SCAM: PARCEL / DELIVERY ---
    ("India Post: Your parcel could not be delivered due to incomplete address. Update address & pay Rs 20 at http://indpost-track.xyz", 1),
    ("Your FedEx package is held at customs with illegal items. Call immediately to avoid arrest.", 1),
    ("Ningalude parcel address thettayathukondu delivery aayilla. 25 roopa fee adachu update cheyyuka: bit.ly/parcel-fee", 1),
    ("Courier delivery failed! Confirm your address within 24 hours at tinyurl.com/track-pkg or parcel will return.", 1),
    ("BlueDart Alert: Package on hold due to unpaid customs fee. Pay Rs 100 now at http://bluedart-pay.top", 1),
    ("Ningalude courier customs il pidichuvachirikkunnu. Udan panam adachillel police case aakum.", 1),
    ("DTDC: Delivery attempted. Update pin code and pay redelivery charge here: http://dtdc-fix.xyz", 1),
    ("Parcel vannittundu, address confirm cheyyan ee linkil click cheythu Rs 10 pay cheyyuka.", 1),

    # --- SAFE: ENGLISH ---
    ("Hey, are we still meeting at the college canteen at 4 PM today?", 0),
    ("Your OTP for logging into IRCTC is 482910. Do not share it with anyone.", 0),
    ("Mom asked me to remind you to buy milk and bread on your way home.", 0),
    ("Reminder: BCA Semester VI project review is scheduled for Monday at 10:00 AM in Lab 2.", 0),
    ("Thank you for shopping with Amazon. Your order #402-1192 has been delivered.", 0),
    ("Hi Pooja, please send the updated slides before 7 PM so I can review them.", 0),
    ("Your electricity bill for November is Rs 1,240. Due date is 15 Dec 2026.", 0),
    ("Happy Birthday! Wishing you a great year ahead filled with success.", 0),
    ("Can you share the notes from today's R programming lecture?", 0),
    ("Your Jio recharge of Rs 299 is successful. Validity: 28 days.", 0),
    ("Let's catch up over coffee this weekend if you are free.", 0),
    ("Your HDFC Bank A/c XX4321 is debited by Rs 350.00 via UPI on 26-11-26.", 0),
    ("Class cancelled tomorrow due to heavy rain in Kottayam. Stay safe everyone.", 0),
    ("Please find the attached syllabus for the Software Development Lab.", 0),
    ("Good morning! Have a productive day ahead.", 0),
    ("The bus is running 10 minutes late, I will reach the stop by 8:30.", 0),

    # --- SAFE: MANGLISH ---
    ("Eda innu class undo? Njan korachu late aakum.", 0),
    ("Amma paranju varumbo pazham medikkanam ennu.", 0),
    ("Nale ravile 9 manikku college il ethanam, guide meeting undu.", 0),
    ("Sughamano? Kurachu divasam aayi kandittu, veetil ellavarkkum sughamalle?", 0),
    ("Machane aa projectinte code onnu GitHub il push cheyyamo?", 0),
    ("Innu mazha undu, umbrella edukkan marakkalle.", 0),
    ("Njan ippo Changanassery ethi, 15 minute il veetil ethum.", 0),
    ("Exam timetable vannittundu, WhatsApp groupil nokkuka.", 0),
    ("Chaya kudicho? Njan canteen il undu, ingottu vaa.", 0),
    ("Nale holiday aanennu news il kandu, confirm cheyyamo?", 0),
    ("Happy Onam! Veetil ellavarkkum ente ashamsakal.", 0),
    ("Record book submit cheyyan last date Friday aanu.", 0),
    ("Enikku innu lab record sign cheyyikkanam, sir staff room il undo?", 0),
    ("Njan veetil ethi, pinne vilikkam.", 0),
    ("Aa PDF file onnu forward cheyyamo? Enikku open aavunnilla.", 0),
    ("Dinner kazhicho? Njan ippo padikkuvaanu.", 0),
]

# Basic Manglish spelling normalizer
MANGLISH_MAP = {
    "pnam": "panam",
    "kitum": "kittum",
    "linkl": "linkil",
    "udan": "udane",
    "cheyuka": "cheyyuka",
    "cheyyan": "cheyyuka",
    "adichu": "adichirikkunnu",
    "sammanam": "sammana",
    "roopa": "rs",
    "laksham": "lakh",
    "thanne": "",
}

def clean_and_normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+|bit\.ly/\S+|tinyurl\.com/\S+", " __url__ ", text)
    text = re.sub(r"\+?\d[\d\s-]{8,}\d", " __phone__ ", text)
    text = re.sub(r"[^a-z0-9_\s]", " ", text)
    words = [MANGLISH_MAP.get(w, w) for w in text.split()]
    return " ".join(w for w in words if w)

def main():
    df = pd.DataFrame(DATA, columns=["text", "label"])
    df.to_csv("sample_dataset.csv", index=False)
    print(f"Saved sample_dataset.csv with {len(df)} messages.\n")

    df["clean_text"] = df["text"].apply(clean_and_normalize)

    X_train, X_test, y_train, y_test = train_test_split(
        df["clean_text"], df["label"], test_size=0.25, random_state=42, stratify=df["label"]
    )

    # Word + Character n-gram TF-IDF (captures Manglish spelling variations)
    vectorizer = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=2000)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=3000)),
    ])

    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=2.0),
        "Naive Bayes": MultinomialNB(),
        "Random Forest": RandomForestClassifier(n_estimators=150, random_state=42),
    }

    print(f"{'Model':<22} {'Accuracy':<10} {'Precision':<10} {'Recall':<10} {'F1-Score':<10}")
    print("-" * 62)

    best_name, best_model, best_f1 = None, None, -1.0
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

    # Refit best model on full dataset for the live demo
    X_all = vectorizer.fit_transform(df["clean_text"])
    best_model.fit(X_all, df["label"])

    joblib.dump(vectorizer, "vectorizer.joblib")
    joblib.dump(best_model, "model.joblib")
    print(f"\nBest Model: {best_name} (F1={best_f1:.4f}) -> Saved to model.joblib & vectorizer.joblib")

if __name__ == "__main__":
    main()