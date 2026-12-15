"""
Curated Demonstration Dataset Builder for ScamShield AI.

IMPORTANT LIMITATION NOTICE:
These datasets are curated, clearly labeled demonstration corpora designed for
reproducible academic training and evaluation in this B.Tech major project.
They combine realistic Indian-context and global scam patterns alongside
legitimate everyday messages and benign URLs. Evaluation metrics reflect
performance on this demonstration dataset and should not be represented as
production-scale benchmark guarantees without external real-world validation.
"""

import csv
import random
from pathlib import Path
from typing import List, Tuple

DATASETS_DIR = Path(__file__).resolve().parent.parent / "datasets"

# ---------------------------------------------------------------------------
# 1. CURATED MESSAGE & EMAIL DATASET (SCAM ACROSS 10 CATEGORIES + LEGITIMATE)
# ---------------------------------------------------------------------------

SCAM_TEMPLATES = {
    "KYC Update Scam": [
        "Dear customer, your {bank} account will be suspended within 24 hours due to incomplete KYC. Update your PAN and Aadhaar immediately at {url}",
        "URGENT: Your {bank} YONO netbanking KYC has expired today. Click {url} and verify your PAN card to avoid permanent account freeze.",
        "Alert from {bank}: Your e-KYC verification is pending. Failure to update Aadhaar details before midnight will block outgoing transactions. Verify now: {url}",
        "Your Paytm wallet KYC is deactivated. Complete instant video KYC and link PAN card here {url} or your balance of Rs.{amt} will be put on hold.",
        "Dear user, RBI guidelines require mandatory re-KYC for your {bank} debit card. Submit card number and DOB at {url} immediately.",
        "Final Reminder: Your Aadhaar-PAN seeding with {bank} failed. Click {url} to re-verify KYC within 2 hours to prevent account deactivation.",
        "SIM KYC Alert: Your Jio/Airtel mobile number will be disconnected in 4 hours because KYC is unverified. Call {phone} or update at {url}",
        "Dear {bank} account holder, your FASTag KYC is blocked. Re-activate immediately by entering your credentials at {url}",
        "Important notice: Your PhonePe KYC needs urgent re-verification. Visit {url} and enter your 6 digit code to keep UPI active.",
        "Warning! Your {bank} corporate and savings account KYC is overdue. Click {url} now to avoid Rs.5000 penalty and freeze.",
    ],
    "UPI Payment Fraud": [
        "Congratulations! You received a cashback of Rs.{amt} on PhonePe. Accept the UPI collect request and enter your UPI PIN to credit money into your bank.",
        "Hi, I accidentally sent Rs.{amt} to your Google Pay number. Please scan this QR code or approve the collect request to refund it urgently.",
        "Paytm Reward Alert: Rs.{amt} cashback is waiting in your account! Tap {url} and enter your 4-digit UPI PIN to receive instant credit.",
        "OLX Buyer: I am paying Rs.{amt} advance for your item via PhonePe. Open the payment link {url} and enter your UPI PIN to receive funds.",
        "Your UPI ID {upi} has been credited with Rs.{amt} bonus. Approve the pending collect request of Rs.{amt} to unlock your reward immediately.",
        "Google Pay Diwali scratch card unlocked Rs.{amt}! Claim now by entering your UPI PIN at {url} before offer expires tonight.",
        "Dear merchant, your BharatPe QR settlement of Rs.{amt} is stuck. Send Rs.10 to {upi} and share confirmation to release full amount.",
        "You have won Rs.{amt} in BHIM UPI Lucky Draw! Click {url}, select your bank, and authenticate with UPI PIN to receive prize.",
        "Urgent: Army officer interested in buying your sofa. Sending Rs.{amt} via QR code, scan and enter UPI PIN to receive payment.",
        "Cashback pending! Rs.{amt} from Amazon Pay UPI will expire in 30 minutes. Approve collect request from {upi} right now.",
    ],
    "Banking Fraud": [
        "Dear {bank} customer, unauthorized transaction of Rs.{amt} detected on your credit card. If not done by you, cancel immediately at {url}",
        "Your {bank} ATM card has been temporarily blocked due to suspicious activity. Reactivate online by entering CVV and PIN at {url}",
        "Alert: Your {bank} credit card reward points worth Rs.{amt} expire tonight! Redeem cash directly into account via {url}",
        "Notice from {bank} Security Desk: Someone tried logging into your netbanking. Verify your customer ID and password at {url} to secure account.",
        "Your {bank} loan of Rs.{amt} is pre-approved with 0% interest and no documents. Pay processing fee of Rs.1999 to {upi} or apply at {url}",
        "Dear user, your {bank} account shows negative balance due to failed ECS. Settle immediately at {url} or legal notice will be issued.",
        "Important: Increase your {bank} credit card limit to Rs.5,00,000 instantly with zero charges. Confirm card details and OTP at {url}",
        "Your {bank} internet banking profile password has expired. Update within 1 hour using {url} to prevent permanent lockout.",
        "Income Tax Refund of Rs.{amt} approved for your PAN. Link your {bank} account number and netbanking login at {url} to claim refund.",
        "EPFO Alert: Your PF withdrawal claim of Rs.{amt} is pending bank verification. Login with UAN and password at {url}",
    ],
    "OTP Theft": [
        "Hi, I am calling from {bank} fraud department. To stop the unauthorized debit of Rs.{amt}, please share the 6-digit OTP just sent to your phone.",
        "Urgent: Your WhatsApp account verification code was requested by mistake. Forward the 6-digit SMS code to {phone} immediately.",
        "Dear customer, your courier delivery requires OTP confirmation. Please reply with the 6 digit OTP received from your bank to confirm address.",
        "Hello, your credit card protection plan is being deactivated. Share the OTP received on your registered mobile right now to cancel Rs.{amt} charge.",
        "This is {bank} executive. To complete your KYC upgrade without branch visit, read out the OTP sent to your mobile number immediately.",
        "Your electricity meter will disconnect at 9:30 PM tonight. Call officer at {phone} and share the verification OTP to update payment.",
        "Hi friend, my phone is locked and I sent a recovery code to your number by mistake. Please send me that 6-digit OTP urgently!",
        "Flipkart Big Billion Prize Verification: Share the OTP sent to your mobile along with your debit card expiry to unlock your iPhone gift.",
        "Your SIM card is upgrading from 4G to 5G. Reply with the 6-digit authentication OTP within 5 minutes or your network will stop.",
        "Security Check: Confirm your identity by replying with the one-time password just sent to you, otherwise your account will be closed.",
    ],
    "Fake Job Offers": [
        "Work from home opportunity! Earn Rs.3000 to Rs.8000 daily by liking YouTube videos and rating hotels. Contact HR on WhatsApp {phone} or {url}",
        "Part-time online job for students and housewives! Make Rs.{amt} per day using your smartphone for 1 hour. Join Telegram task group: {url}",
        "Congratulations! Your resume has been shortlisted by Amazon India for Work From Home Data Entry. Pay Rs.1500 refundable registration fee at {url}",
        "Urgent Hiring! Earn Rs.50000 monthly with simple copy-paste tasks from home. No interview required. Register now and pay security deposit at {url}",
        "Hello, I am HR recruiter from Flipkart. We offer daily payout of Rs.2500 for completing simple product review tasks. Message {phone} now!",
        "TCS / Infosys Direct Backdoor Offer Letter! Selected without exam. Deposit Rs.{amt} for laptop shipping and onboarding verification to {upi}",
        "Make money online fast! Complete 3 prepaid tasks on our merchant portal and get 30% instant commission returned to your UPI. Start: {url}",
        "Exclusive Part-Time Job: Earn Rs.150 per Instagram follow and Google Maps review. Instant payment via UPI. Apply here: {url}",
        "Dear candidate, you are selected for Indigo Airlines Ground Staff! Pay Rs.2500 uniform and interview gate pass fee via {url}",
        "Weekly salary Rs.25,000 guaranteed! Just subscribe to channels and send screenshots to our Telegram receptionist. Click {url}",
    ],
    "Lottery and Prize Scams": [
        "CONGRATULATIONS! Your mobile number has won Rs.25,00,000 in KBC Jio Lucky Draw 2026! Contact Mr. Rana Pratap on WhatsApp {phone} to claim.",
        "Winner Alert! You have been selected as the lucky winner of a brand new iPhone 16 Pro and Rs.{amt} cash prize. Claim within 24 hrs: {url}",
        "Dear lucky customer, Amazon Anniversary Spin & Win selected your ID for Rs.{amt}! Pay Rs.999 GST & delivery fee at {url} to receive prize.",
        "OFFICIAL NOTIFICATION: Your email won $1,500,000 in the International Mega Lottery. Reply with full name, bank details, and processing fee.",
        "Tata Safari Car Winner! Your phone number won 1st prize in Diwali Bumper Draw. Deposit Rs.{amt} tax clearance to {upi} to claim vehicle.",
        "You are today's 1,000,000th visitor! Claim your free Rs.{amt} Flipkart gift voucher immediately before timer expires: {url}",
        "WhatsApp Lottery Board announces your number won Rs.15 Lakh! Do not tell anyone, call {phone} immediately with lottery code 8849.",
        "Congratulations! Your SIM card won 2nd prize in Airtel Gold Bonanza. Click {url} and submit bank account number to transfer Rs.{amt}.",
        "Final Notice: Your unclaimed sweepstakes prize of Rs.{amt} expires tonight. Complete identity verification and small handling fee at {url}",
        "Lucky Draw Winner! Send Rs.500 registration charge to {upi} and unlock your guaranteed prize of Rs.5,00,000 within 10 minutes!",
    ],
    "Investment Scams": [
        "VIP Stock Market Tips Group! Guaranteed 200% return in 7 days on NSE/BSE institutional block trades. Join our WhatsApp academy: {url}",
        "Double your money in 48 hours with our AI Crypto Trading Bot! Invest Rs.{amt} today and withdraw Rs.50,000 guaranteed profit. Start at {url}",
        "Exclusive IPO Allotment Quota! Get 100% guaranteed upper-circuit shares through our institutional trading app. Download APK now: {url}",
        "Earn fixed 15% daily profit with USDT cloud mining! Minimum deposit Rs.{amt}, zero risk, instant withdrawal to bank. Join: {url}",
        "SEBI Insider Trading Channel: Our members made Rs.2,00,000 this week! Transfer investment capital to {upi} to activate VIP signals.",
        "High-yield Forex Auto-Trading: Turn Rs.10,000 into Rs.1,00,000 in 10 days with zero loss guarantee. Message advisor on {phone}",
        "Pre-IPO unlisted shares at 70% discount! Limited seats available today only. Register and fund wallet at {url}",
        "Become a millionaire with our automated Bitcoin arbitrage platform. Guaranteed daily ROI of 12%. Claim bonus deposit at {url}",
        "Dear investor, your trading account has earned Rs.{amt} profit. Pay 20% advance tax clearance fee via {url} to unlock withdrawal.",
        "Join India's #1 Telegram Crypto Pump Group! 5x guaranteed returns every evening. Deposit Rs.{amt} to {upi} to enter VIP tier.",
    ],
    "Phishing Attacks": [
        "Security Alert: Unusual sign-in detected on your Microsoft 365 account from Russia. Verify your password immediately at {url} to avoid suspension.",
        "Your Google Drive storage is 100% full and files will be permanently deleted in 12 hours. Sign in to upgrade for free at {url}",
        "Netflix Billing Notice: Your monthly payment failed. Update your credit card details immediately at {url} to prevent service cancellation.",
        "Apple ID Locked: Your iCloud account has been suspended for security reasons. Confirm your Apple ID and password at {url}",
        "Instagram Copyright Violation! Your account will be permanently deleted within 24 hours unless you submit an appeal with login credentials at {url}",
        "HR Document Shared: Please review the updated 2026 employee salary revision sheet by signing in with your corporate email at {url}",
        "PayPal Limitation Notice: We noticed suspicious login attempts. Restore full account access by confirming SSN and password at {url}",
        "Action Required: Your email mailbox password expires today. Keep your current password by validating your credentials at {url}",
        "Zoom Missed Meeting Recording: Click {url} and log in with your work email password to view confidential board meeting notes.",
        "Adobe Cloud: You have received a signed PDF invoice. Authenticate your email account at {url} to download the document.",
    ],
    "Fake Customer Support": [
        "Dear customer, your refund of Rs.{amt} from Amazon/Flipkart is pending. Download AnyDesk / TeamViewer and call our helpline {phone} to receive refund.",
        "Electricity Bill Alert: Your power connection will be disconnected tonight at 9 PM because last month bill was not updated. Call officer {phone} urgently.",
        "Your Swiggy/Zomato refund failed. Install QuickSupport app and share the 9-digit screen code with our support agent at {phone} for instant credit.",
        "GAS Connection Notice: Your IGL/Indane PNG pipeline will be cut off within 3 hours. Update bill immediately via support link {url} or call {phone}",
        "Dear traveler, your airline ticket refund of Rs.{amt} is ready. Call our 24x7 toll-free desk {phone} and share card details to process refund.",
        "Your FASTag account has been blacklisted. Contact customer care executive at {phone} and install RustDesk app to unblock immediately.",
        "Paytm Merchant Support: Your soundbox rental will be charged Rs.4999 today unless cancelled. Call {phone} and enter verification code.",
        "Apple Support Alert: Trojan virus detected on your device! Call tech support immediately at {phone} before personal banking data is stolen.",
        "BSNL/Jio Fiber disconnection warning! Your broadband bill is overdue. Call executive {phone} and pay via remote link {url} right now.",
        "Your insurance policy bonus of Rs.{amt} is lapsed. Contact claim support desk {phone} and pay Rs.1200 revival fee to {upi}",
    ],
    "Delivery and Courier Scams": [
        "India Post Alert: Your parcel could not be delivered due to incomplete street address. Update address within 24 hours at {url} or package will return.",
        "DHL Customs Notice: Your international shipment is held at Mumbai Airport customs. Pay clearance duty of Rs.{amt} immediately at {url}",
        "FedEx Urgent: A parcel containing illegal items and passports was found in your name. Call narcotics/customs helpline {phone} immediately to avoid arrest.",
        "BlueDart Delivery Failed: Attempt #2 failed for your package. Reschedule delivery by paying Rs.25 redelivery fee with card at {url}",
        "DTDC Courier: Your consignment is on hold due to missing pin code. Confirm shipping address and card verification at {url}",
        "Amazon Delivery Alert: Your order cannot be dispatched without address confirmation. Click {url} within 12 hours to avoid cancellation.",
        "Customs Department Notice: Parcel under your Aadhaar number has been seized. Contact officer at {phone} immediately for digital verification.",
        "USPS / Speed Post Tracking: Package delivery suspended due to unpaid customs tariff of Rs.{amt}. Settle fee online at {url}",
        "Delhivery Express: Your COD parcel address is invalid. Update your location and verify UPI at {url} before package is returned.",
        "Urgent Courier Alert: Your passport and credit card dispatch is stuck at sorting hub. Verify identity details at {url} right away.",
    ],
}

LEGITIMATE_MESSAGES = [
    # Everyday personal & work communication
    "Hey, are we still meeting for coffee at 5 PM near the college library?",
    "Please find attached the quarterly project presentation slides for tomorrow's review meeting.",
    "Happy birthday! Wishing you a fantastic year ahead filled with health and success.",
    "Can you send me the notes from today's Machine Learning lecture when you get time?",
    "Mom called to ask if you are coming home for dinner this weekend.",
    "Our sprint planning meeting has been moved to Thursday at 10:30 AM in Conference Room B.",
    "Thanks for helping debug the React component earlier, the build is passing cleanly now.",
    "Reminder: Final year project synopsis submission deadline is Friday 5 PM on the college portal.",
    "Let's split the lunch bill later, no rush at all.",
    "I reached the station safely. The train is on time and should arrive by 8:15 PM.",
    "Good morning team, please update your Jira ticket statuses before the 11 AM standup.",
    "Hey, did you watch last night's cricket match? What an incredible finish!",
    "Could you review my pull request on GitHub when you have a moment?",
    "Let me know once you reach home so I know everything went smoothly.",
    "We are planning a quick study session for the database exam tomorrow afternoon.",
    "Thank you for attending the webinar on Cloud Security. Slides are available on our official portal.",
    "Hi, I left my charger in the lab yesterday. Did anyone happen to pick it up?",
    "Just checking in to see how the backend API integration is progressing.",
    "Dinner is ready whenever you finish your call.",
    "Please bring your student ID card for tomorrow's semester laboratory assessment.",
    # Genuine transactional / bank / OTP alerts (CRITICAL so ML learns "do not share OTP" != scam)
    "Your SBI account XX4821 has been debited by Rs.450.00 on 10-Dec-2026 via UPI. Available balance is Rs.24,310.50. If unauthorized, call official toll-free 1800112211.",
    "482910 is your One Time Password (OTP) for HDFC NetBanking login. Valid for 5 minutes. Do NOT share this OTP with anyone including bank officials.",
    "Your ICICI Bank Credit Card ending 9042 was used for Rs.1,299.00 at SWIGGY. To report fraud, use the official iMobile app.",
    "Dear Customer, Rs.2,000.00 has been credited to your Axis Bank A/c XX1102 via IMPS Ref 6192837465. Thank you for banking with us.",
    "Your OTP for Aadhaar authentication is 739104. It is valid for 10 minutes. Never share your OTP with anyone.",
    "Thank you for your payment of Rs.899.00 towards Airtel Broadband Bill for account 90124412. Receipt has been sent to your registered email.",
    "Your Amazon.in order #402-8839201 has been shipped and will be delivered tomorrow by 8 PM. Track in the Amazon app.",
    "Flipkart: Your order for Wireless Mouse is out for delivery today. Our delivery partner will contact you upon arrival.",
    "IRCTC Ticket Confirmation: PNR 4829104721, Train 12952 Rajdhani Express, Coach B3 Seat 42, Departure 16:30. Have a safe journey!",
    "Appointment Confirmed: Dr. Ananya Sharma, Apollo Clinic, tomorrow at 11:00 AM. Please arrive 10 minutes early.",
    "Your electricity bill for consumer number 44910283 is Rs.1,420 due on 25-Dec-2026. Pay via your preferred official BBPS app.",
    "Welcome to GitHub! Your email address has been verified. You can now manage repositories and collaborate with your team.",
    "Your monthly mutual fund SIP of Rs.5,000 has been successfully processed. Units will reflect in your demat statement within 2 working days.",
    "Library Notice: The book 'Pattern Recognition and Machine Learning' is due for return in 3 days.",
    "Your cab with driver Rajesh (KA01AB4321) has arrived at the pickup point. Share ride PIN 4912 only inside the vehicle.",
    "Hi Uday, your university fee receipt for Semester 8 has been generated and uploaded to the student ERP portal.",
    "Netflix: Thanks for watching! Here are new sci-fi documentaries recommended for your profile this week.",
    "Zoom reminder: Your scheduled academic advisor meeting starts in 15 minutes.",
    "Your Zomato order from Biryani House has been delivered. Enjoy your meal!",
    "Dear subscriber, your prepaid recharge of Rs.299 with 1.5GB/day data for 28 days is successful.",
    "HR Update: The office will remain closed on Monday for the public holiday. Have a relaxing long weekend!",
    "Your flight 6E-204 from Bengaluru to Delhi is scheduled to depart on time from Terminal 1 Gate 14.",
    "Google Calendar Reminder: Final Project Demo Rehearsal at 3:00 PM today.",
    "Thank you for shopping at Decathlon! Your digital invoice is available in your member account.",
    "Dear customer, your fixed deposit maturity advice has been emailed to your registered address. No action is needed if auto-renewal is enabled.",
    "Your password for LinkedIn was changed successfully from Chrome on Windows. If this was you, no further action is needed.",
    "College Placement Cell: Campus drive registration for software engineer roles is open until Wednesday on the official placement portal.",
    "Hi team, the MongoDB migration script completed with zero errors on staging.",
    "Your prescription refill is ready for pickup at MedPlus Pharmacy near Indiranagar.",
    "Weather Advisory: Light rain expected in the evening; please carry an umbrella while commuting.",
    "Dear member, your annual gym membership has been renewed successfully for 12 months.",
    "Thanks for submitting your assignment! Your instructor will post grades next week.",
    "Your UPI transaction of Rs.320.00 to FreshMart Groceries was successful. UPI Ref No: 432198765412.",
    "Welcome to Coursera! Your enrollment in Applied Machine Learning in Python is active.",
    "Hi, please let me know if Tuesday afternoon works for our project architecture discussion.",
    "Your parcel from BlueDart AWB 778291044 has been delivered and signed by reception.",
    "Bank Statement Ready: Your e-statement for November 2026 is ready in the official mobile banking app.",
    "Reminder: Please do not share your ATM PIN, CVV, or OTP with anyone. Banks never ask for confidential credentials.",
    "Your train ticket refund of Rs.780 has been automatically initiated to your original payment source and will credit in 3-5 business days.",
    "Good news! Your internship application has been received. Our recruiting team will review it and reach out via official company email.",
]

BANKS = ["SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Canara Bank"]
SCAM_URLS = [
    "http://sbi-kyc-update.verify-now.xyz/login",
    "http://bit.ly/3xKycVerify",
    "https://hdfc-pan-link.top/secure/auth",
    "http://paytm-cashback-claim.click/upi",
    "http://192.168.45.12/netbanking/verify.php",
    "http://indiapost-parcel-track.online/address",
    "https://tinyurl.com/claim-reward-2026",
    "http://amazon-wfh-jobs.site/register",
    "http://microsoft-365-auth.tk/signin",
    "http://customs-duty-pay.icu/clearance",
    "http://epfo-kyc-portal.work/login",
    "http://phonepe-reward-claim.buzz/verify",
]
PHONES = ["+91-9876543210", "8877665544", "+91 7012345678", "9123456780"]
AMOUNTS = ["4,999", "12,500", "25,000", "49,999", "8,500", "1,50,000", "3,200"]
UPIS = ["verify.refund@okaxis", "claimprize99@ybl", "hr.deposit@paytm", "customs.fee@ibl"]


def build_messages_dataset(output_path: Path) -> int:
    """Generate a balanced, diverse demonstration message dataset CSV."""
    rng = random.Random(42)
    rows: List[Tuple[str, int, str]] = []
    seen = set()

    # Expand scam templates with realistic variations (3 variations per template -> ~300 scam samples)
    for category, templates in SCAM_TEMPLATES.items():
        for tpl in templates:
            for variant_idx in range(3):
                msg = tpl.format(
                    bank=rng.choice(BANKS),
                    url=rng.choice(SCAM_URLS),
                    phone=rng.choice(PHONES),
                    amt=rng.choice(AMOUNTS),
                    upi=rng.choice(UPIS),
                )
                # Slight natural phrasing variation so samples are distinct
                prefixes = ["", "IMPORTANT: ", "Notice - "]
                suffixes = ["", " Act fast!", " Do not ignore."]
                if variant_idx == 1:
                    msg = prefixes[rng.randint(0, 2)] + msg
                elif variant_idx == 2:
                    msg = msg + suffixes[rng.randint(1, 2)]

                if msg not in seen:
                    seen.add(msg)
                    rows.append((msg, 1, category))

    # Add legitimate messages plus realistic benign variations (~300 safe samples for balanced classes)
    legit_senders = ["Team", "Admin", "Support", "Accounts", "Rohan", "Priya", "Dr. Mehta", "Sneha"]
    legit_dates = ["Monday", "Tuesday", "Wednesday", "Friday", "tomorrow", "next week", "15 Dec"]
    legit_amounts = ["250", "640", "1,250", "3,400", "950", "180"]
    legit_templates = [
        "Hi {name}, could we reschedule our sync call to {day} at 4 PM?",
        "Your UPI payment of Rs.{amt} to Metro Supermarket succeeded. Ref ID 883920114.",
        "Reminder from {name}: Please upload the lab report before {day} evening.",
        "Order confirmed! Your book delivery will arrive by {day}. View details in your account.",
        "Your HDFC account XX7291 was credited with Rs.{amt} via NEFT. Available balance updated.",
        "618294 is your verification code for official portal login. Valid for 5 minutes. Never share this code with anyone.",
        "Hi {name}, thanks for sharing the documentation. I will review it by {day}.",
        "Monthly utility bill of Rs.{amt} paid successfully via official BBPS portal. Thank you.",
        "Meeting notes from {day} have been posted to the shared project folder by {name}.",
        "Your flight check-in opens 24 hours before departure. Safe travels!",
        "Hi {name}, let's meet near the auditorium before the seminar starts on {day}.",
        "Your refund of Rs.{amt} for cancelled train ticket has been credited to your source bank account.",
        "Academic Calendar Update: Internal viva examinations begin on {day}. Check department notice board.",
        "Your broadband plan renewal of Rs.{amt} is complete. Enjoy uninterrupted high-speed internet.",
        "Dear customer, your credit card statement for Rs.{amt} has been generated. Pay securely via official bank app.",
        "Hi {name}, the pull request tests passed and code has been merged to main.",
    ]

    for msg in LEGITIMATE_MESSAGES:
        if msg not in seen:
            seen.add(msg)
            rows.append((msg, 0, "Legitimate"))

    while sum(1 for r in rows if r[1] == 0) < sum(1 for r in rows if r[1] == 1):
        tpl = rng.choice(legit_templates)
        msg = tpl.format(
            name=rng.choice(legit_senders),
            day=rng.choice(legit_dates),
            amt=rng.choice(legit_amounts),
        )
        # Ensure uniqueness
        if msg in seen:
            msg = f"{msg} (Ref #{rng.randint(100, 999)})"
        if msg not in seen:
            seen.add(msg)
            rows.append((msg, 0, "Legitimate"))

    rng.shuffle(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label", "category"])
        writer.writerows(rows)

    return len(rows)


# ---------------------------------------------------------------------------
# 2. CURATED URL DATASET (BENIGN + PHISHING / MALICIOUS)
# ---------------------------------------------------------------------------

BENIGN_DOMAINS = [
    "google.com", "github.com", "stackoverflow.com", "wikipedia.org", "python.org",
    "fastapi.tiangolo.com", "react.dev", "tailwindcss.com", "mongodb.com", "npmjs.com",
    "sbi.co.in", "onlinesbi.sbi", "hdfcbank.com", "icicibank.com", "axisbank.com",
    "npci.org.in", "uidai.gov.in", "incometax.gov.in", "indiapost.gov.in", "rbi.org.in",
    "amazon.in", "amazon.com", "flipkart.com", "paytm.com", "phonepe.com",
    "microsoft.com", "apple.com", "netflix.com", "linkedin.com", "youtube.com",
    "coursera.org", "edx.org", "kaggle.com", "scikit-learn.org", "arxiv.org",
    "ieee.org", "acm.org", "mit.edu", "iitb.ac.in", "iisc.ac.in",
    "irctc.co.in", "makemytrip.com", "zomato.com", "swiggy.com", "bookmyshow.com",
    "bbc.com", "reuters.com", "thehindu.com", "ndtv.com", "espncricinfo.com",
    "cloudflare.com", "aws.amazon.com", "cloud.google.com", "docs.python.org", "developer.mozilla.org",
]

BENIGN_PATHS = [
    "", "/", "/about", "/contact", "/docs/getting-started", "/blog/2026/security-guide",
    "/products/electronics", "/courses/machine-learning", "/articles/ai-ethics",
    "/help/faq", "/pricing", "/careers", "/download", "/news/technology",
    "/search?q=cybersecurity", "/reference/api", "/tutorials/react-hooks",
    "/profile/overview", "/support/articles/1024", "/status",
]

PHISHING_BRANDS = [
    "sbi", "hdfc-bank", "icici", "axisbank", "paytm", "phonepe", "gpay",
    "indiapost", "incometax", "epfo", "amazon-in", "flipkart", "paypal",
    "microsoft", "apple-id", "netflix", "whatsapp", "dhl-express", "fedex",
]

PHISHING_ACTIONS = [
    "kyc-update", "verify-account", "secure-login", "pan-link", "aadhaar-verify",
    "claim-reward", "cashback-bonus", "refund-portal", "parcel-address", "unlock-card",
    "password-reset", "billing-update", "otp-confirm", "netbanking-auth", "wfh-job",
]

PHISHING_HOSTS = [
    "verify-secure.xyz", "account-help.top", "update-portal.click", "auth-center.tk",
    "service-desk.online", "claim-now.buzz", "web-validation.icu", "fast-check.site",
    "security-alert.work", "portal-access.link", "user-confirm.live", "info-verify.cf",
]

PHISHING_PATHS = [
    "/login.php", "/verify/kyc/step1", "/secure/auth?user=confirm&token=98234",
    "/update-pan-aadhaar.html", "/banking/netbanking/signin", "/claim/cashback?amt=4999",
    "/wp-admin/verify/login.php", "/redirect//http://evil-host.xyz/steal",
    "/account/suspended/unlock?id=8849201", "/payment/upi-collect/approve",
]

SHORTENERS = ["bit.ly", "tinyurl.com", "rb.gy", "cutt.ly", "shorturl.at", "t.co", "is.gd"]


def build_urls_dataset(output_path: Path) -> int:
    """Generate a balanced, diverse demonstration URL dataset CSV (offline feature training)."""
    rng = random.Random(42)
    rows: List[Tuple[str, int]] = []
    seen = set()

    # 350 Benign URLs
    while len(rows) < 350:
        domain = rng.choice(BENIGN_DOMAINS)
        path = rng.choice(BENIGN_PATHS)
        use_www = rng.random() < 0.35 and domain.count(".") == 1
        prefix = "www." if use_www else ""
        scheme = "https://" if rng.random() < 0.94 else "http://"
        url = f"{scheme}{prefix}{domain}{path}"
        if url not in seen:
            seen.add(url)
            rows.append((url, 0))

    # 350 Malicious / Phishing URLs across realistic attack archetypes
    malicious_count = 0
    while malicious_count < 350:
        archetype = malicious_count % 6
        brand = rng.choice(PHISHING_BRANDS)
        action = rng.choice(PHISHING_ACTIONS)
        host = rng.choice(PHISHING_HOSTS)
        path = rng.choice(PHISHING_PATHS)
        scheme = "http://" if rng.random() < 0.72 else "https://"

        if archetype == 0:
            # Brand impersonation via multi-level subdomain
            url = f"{scheme}{brand}.{action}.{host}{path}"
        elif archetype == 1:
            # IP-address based phishing URL
            ip = f"{rng.randint(11, 223)}.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"
            port = f":{rng.choice([8080, 8443, 8888, 3000])}" if rng.random() < 0.4 else ""
            url = f"http://{ip}{port}/{brand}/{action}/login.php?session={rng.randint(10000,99999)}"
        elif archetype == 2:
            # Hyphenated lookalike domain + suspicious TLD
            url = f"{scheme}{brand}-{action}-{rng.randint(10,99)}.{rng.choice(['xyz','tk','top','click','online','icu'])}{path}"
        elif archetype == 3:
            # URL shortener masking phishing slug
            short = rng.choice(SHORTENERS)
            slug = f"{brand}-{rng.randint(100,9999)}" if rng.random() < 0.5 else f"3x{rng.randint(1000,9999)}Kyc"
            url = f"{scheme}{short}/{slug}"
        elif archetype == 4:
            # @ symbol credential obfuscation or long query string
            if rng.random() < 0.5:
                url = f"http://{brand}.com@{host}/{action}/verify?id={rng.randint(100000,999999)}"
            else:
                url = f"{scheme}secure-{brand}-verify.{host}/auth/login?redirect=https://{brand}.com&verify=true&otp_req={rng.randint(1000,9999)}"
        else:
            # Deeply nested suspicious subdomains with digits & hyphens
            url = f"{scheme}login.secure.{brand}.support-{rng.randint(1,99)}.{host}/verify/{action}?ref={rng.randint(10000,99999)}"

        if url not in seen:
            seen.add(url)
            rows.append((url, 1))
            malicious_count += 1

    rng.shuffle(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["url", "label"])
        writer.writerows(rows)

    return len(rows)


def build_all_datasets() -> dict:
    """Build both message and URL demonstration datasets."""
    msg_path = DATASETS_DIR / "messages_dataset.csv"
    url_path = DATASETS_DIR / "urls_dataset.csv"
    msg_count = build_messages_dataset(msg_path)
    url_count = build_urls_dataset(url_path)
    return {
        "messages_dataset": str(msg_path),
        "messages_count": msg_count,
        "urls_dataset": str(url_path),
        "urls_count": url_count,
    }


if __name__ == "__main__":
    summary = build_all_datasets()
    print("Datasets created:", summary)
