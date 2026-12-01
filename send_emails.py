import smtplib
import pandas as pd
import time
import signal
import sys
from email.message import EmailMessage
from pathlib import Path
#hii BYE

EMAIL_ADDRESS = "tirupathinaidukommi2003@gmail.com"
EMAIL_PASSWORD = "ofpdtfzmcbudgnsq"

CSV_PATH = "C:/Users/tirup/Desktop/cold-email-bot-main/data/demo_copy.csv"
RESUME_PATH ="C:/Users/tirup/Documents/CVS/cv.pdf"
EMAIL_TEMPLATE_PATH = "templates/email.txt"

MAX_EMAILS_PER_RUN = 25
DELAY_SECONDS = 25


paused = False
stop_requested = False
last_ctrl_c_time = 0


def handle_ctrl_c(signum, frame):
    global paused, stop_requested, last_ctrl_c_time

    now = time.time()

    # Double Ctrl+C → quit completely
    if now - last_ctrl_c_time < 2:
        stop_requested = True
        print("\n🛑 FORCE STOP requested. Exiting safely...")
        sys.exit(0)

    # Single Ctrl+C → pause / resume
    paused = not paused
    state = "⏸️ PAUSED" if paused else "▶️ RESUMED"
    print(f"\n{state}. Press Ctrl+C again quickly to stop completely.")

    last_ctrl_c_time = now


signal.signal(signal.SIGINT, handle_ctrl_c)  # Windows-safe replacement


df = pd.read_csv(
    CSV_PATH,
    engine="python",
    on_bad_lines="skip"
)
# Drop rows where email doesn't contain a proper domain
df = df.dropna(subset=["email"])
df = df[df["email"].str.contains(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", regex=True, na=False)]

df.columns = df.columns.str.strip().str.lower()

required_columns = {"name", "email", "title", "company"}
missing = required_columns - set(df.columns)

if missing:
    raise Exception(f"❌ Missing required columns in CSV: {missing}")


template = Path(EMAIL_TEMPLATE_PATH).read_text()

sent_count = 0

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

    for _, row in df.iterrows():

        if stop_requested:
            break

        if sent_count >= MAX_EMAILS_PER_RUN:
            break

        while paused:
            time.sleep(1)

        email = str(row["email"]).strip()
        name = str(row["name"]).strip()
        title = str(row["title"]).strip()
        company = str(row["company"]).strip()
        email = str(row["email"]).strip()
        email = str(row["email"]).strip()

        if (not email or email.lower() == "nan" or " " in email or "@" not in email):
            print(f"⚠️ Skipping invalid email: {email}")
            continue

        body = (
            template
            .replace("{{Name}}", name)
            .replace("{{Title}}", title)
            .replace("{{Company}}", company)
        )

        msg = EmailMessage()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = email
        msg["Subject"] = f"Application for Data Analyst / Software Engineer  at {company}"
        msg.set_content(body)

        with open(RESUME_PATH, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename="Naidu_Kommi_Resume.pdf"
            )

        server.send_message(msg)
        sent_count += 1
        print(f"✅ Sent {sent_count}/{MAX_EMAILS_PER_RUN} → {email}")

        time.sleep(DELAY_SECONDS)


remaining_df = df.iloc[sent_count:]
remaining_df.to_csv(CSV_PATH, index=False)

print(f"\n🎯 Done. Sent {sent_count} emails. Remaining: {len(remaining_df)}")
