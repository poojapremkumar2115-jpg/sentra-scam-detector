import random
import pandas as pd

random.seed(42)

# --- 1. Load English UCI / Kaggle SMS Spam Dataset ---
def load_english_sms(path="ml/data/raw/spam.csv"):
    try:
        df = pd.read_csv(path, encoding="latin-1")
        if {"v1", "v2"}.issubset(df.columns):
            df = df[["v1", "v2"]].rename(columns={"v1": "label", "v2": "text"})
        elif {"label", "text"}.issubset(df.columns):
            df = df[["label", "text"]]
        else:
            df = df.iloc[:, :2]
            df.columns = ["label", "text"]
    except Exception:
        # Fallback for tab-separated SMSSpamCollection file
        df = pd.read_csv(path, sep="\t", names=["label", "text"], encoding="latin-1")

    df["label"] = df["label"].astype(str).str.lower().str.strip().map({"spam": 1, "ham": 0, "1": 1, "0": 0})
    df = df.dropna(subset=["label", "text"]).drop_duplicates(subset=["text"])
    df["label"] = df["label"].astype(int)
    df["lang"] = "english"

    scam_en = df[df["label"] == 1].sample(n=min(500, len(df[df["label"] == 1])), random_state=42)
    safe_en = df[df["label"] == 0].sample(n=min(500, len(df[df["label"] == 0])), random_state=42)
    return pd.concat([scam_en, safe_en], ignore_index=True)

# --- 2. Generate Varied Manglish & Indian Scam / Safe Messages ---
def generate_manglish_dataset():
    banks = ["SBI", "HDFC", "ICICI", "Federal Bank", "Canara Bank", "South Indian Bank", "Axis Bank", "Google Pay", "PhonePe", "UPI"]
    urls = ["bit.ly/kyc-fix", "http://bank-verify.xyz", "tinyurl.com/update-now", "http://secure-login.top", "bit.ly/claim-now", "http://parcel-pay.xyz"]
    amounts = ["500", "2000", "5000", "10,000", "50,000", "2 lakh", "5 laksham", "10 laksham", "25 lakh"]
    urgencies = ["udan thanne", "udane", "innu rathri", "24 manikkoorinullil", "immediately", "ippo thanne"]
    couriers = ["India Post", "FedEx", "BlueDart", "DTDC", "DHL"]

    scam_templates = [
        # KYC / Banking
        "Ningalude {bank} account block aakan pokunnu. {urg} KYC update cheyyuka: {url}",
        "Priya upabhokthave, ningalude {bank} ATM card suspend aayi. {urg} PAN card link cheyyan ee linkil keruka: {url}",
        "{bank} Alert: KYC incomplete aanu. {urg} verify cheythillel account freeze aakum. Click {url}",
        "Ningalude {bank} ID hold cheythirikkunnu. OTP share cheyyuka allel {url} il update cheyyuka.",
        "Bankil ninnu vilikkunnu, ningalude {bank} card expire aayi, {urg} OTP parayuka.",
        "PAN card update cheythillel ningalude {bank} netbanking block aakum: {url}",
        # Lottery / Prize
        "Abhinandanangal! Ningalkku {amt} roopa lottery adichirikkunnu. Panam kittan {url} il register cheyyuka.",
        "Ningalude numberinu {amt} sammana thuka labhichittundu. Claim cheyyan 500 roopa processing fee ayakkuka: {url}",
        "Onam bumper lucky draw winner! Ningalkku {amt} cash prize kitti, {urg} claim cheyyuka: {url}",
        "Congratulations! Ningalkku free iPhone + {amt} kittiyittundu, {urg} address submit cheyyuka: {url}",
        # Job Offer
        "Veetil irunnu divasavum {amt} roopa sampadikkam! Simple mobile job, Telegramil message ayakkuka {urg}.",
        "Part time joli undu, divasam {amt} kittum. Investment illa, linkil click cheythu join cheyyuka: {url}",
        "Work from home offer! YouTube video like cheythu {amt} undakkam. {urg} WhatsApp cheyyuka: {url}",
        "Urgent hiring! Veettil irunnu online data entry job cheythu {amt} kittum. Registration fee 200 roopa mathram.",
        # Parcel / Delivery
        "{courier}: Ningalude parcel address thettayathukondu delivery aayilla. 25 roopa fee adachu update cheyyuka: {url}",
        "Ningalude {courier} courier customs il pidichuvachirikkunnu. {urg} panam adachillel police case aakum: {url}",
        "{courier} Alert: Parcel vannittundu, address confirm cheyyan ee linkil click cheythu Rs 20 pay cheyyuka: {url}",
        "Your {courier} package is on hold at customs. {urg} confirm pin code and pay charge at {url}",
    ]

    places = ["college", "canteen", "Changanassery", "Kottayam", "Kochi", "library", "lab", "bus stop", "hostel", "veetil"]
    times = ["9 manikku", "10 AM", "4 PM", "innu vaikittu", "nale ravile", "15 minute il", "uchakku", "raathri"]
    items = ["notes", "PDF file", "project code", "record book", "slides", "umbrella", "milk and bread", "pazham", "timetable", "assignment"]
    people = ["Eda", "Machane", "Amma", "Achan", "Chechi", "Sir", "Guide", "Pooja", "Roslyn"]

    safe_templates = [
        "{person}, innu class undo? Njan korachu late aakum.",
        "{person} paranju varumbo {item} medikkanam ennu.",
        "Nale ravile {time} {place} il ethanam, meeting undu.",
        "Sughamano? Kurachu divasam aayi kandittu, veetil ellavarkkum sughamalle?",
        "{person}, aa {item} onnu WhatsApp groupil forward cheyyamo?",
        "Innu mazha undu, {item} edukkan marakkalle.",
        "Njan ippo {place} ethi, {time} veetil ethum.",
        "Exam {item} vannittundu, groupil nokkuka.",
        "Chaya kudicho? Njan {place} il undu, ingottu vaa.",
        "Nale holiday aanennu news il kandu, confirm cheyyamo?",
        "{item} submit cheyyan last date Friday aanu, marakkalle.",
        "Enikku innu {item} sign cheyyikkanam, {person} staff room il undo?",
        "Njan {place} il ethi, pinne vilikkam.",
        "Dinner kazhicho? Njan ippo padikkuvaanu, {time} free aakum.",
        "Happy Birthday {person}! Wishing you a great year ahead.",
        "Your {bank} A/c XX4321 is debited by Rs 250.00 via UPI. Thank you.",
        "Your OTP for logging in is 482910. Do not share it with anyone.",
        "Reminder: Project review is scheduled for {time} at {place}.",
    ]

    rows = []
    # Generate ~550 unique Manglish scams
    seen = set()
    while sum(1 for r in rows if r["label"] == 1) < 550:
        t = random.choice(scam_templates).format(
            bank=random.choice(banks),
            url=random.choice(urls),
            amt=random.choice(amounts),
            urg=random.choice(urgencies),
            courier=random.choice(couriers),
        )
        if t not in seen:
            seen.add(t)
            rows.append({"text": t, "label": 1, "lang": "manglish"})

    # Generate ~550 unique Manglish safe messages
    while sum(1 for r in rows if r["label"] == 0) < 550:
        t = random.choice(safe_templates).format(
            person=random.choice(people),
            place=random.choice(places),
            time=random.choice(times),
            item=random.choice(items),
            bank=random.choice(banks),
        )
        if t not in seen:
            seen.add(t)
            rows.append({"text": t, "label": 0, "lang": "manglish"})

    return pd.DataFrame(rows)

def main():
    df_en = load_english_sms()
    df_ml = generate_manglish_dataset()

    full_df = pd.concat([df_en, df_ml], ignore_index=True)
    full_df = full_df.drop_duplicates(subset=["text"]).sample(frac=1, random_state=42).reset_index(drop=True)

    output_path = "ml/data/sentra_dataset.csv"
    full_df.to_csv(output_path, index=False)
    print(f"Saved {output_path} with {len(full_df)} total messages!")
    print(full_df.groupby(["lang", "label"]).size())

if __name__ == "__main__":
    main()