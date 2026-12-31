import os

# =============================================
# SPYRO BRANDING & BOT SETTINGS
# =============================================
BRAND_NAME = "🜲 𝗦𝗣𝗬𝗥𝗢 !!"
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Auto-delete timer in seconds (4 minutes = 240 seconds)
AUTO_DELETE_SECONDS = int(os.getenv("AUTO_DELETE_SECONDS", "240"))

# Free Fire API Config
RELEASEVERSION = "OB56"
USERAGENT = "Dalvik/2.1.0 (Linux; U; Android 14; CPH2095 Build/RKQ1.211119.001)"
MAIN_KEY = b'4>!?DMF*4U+:T$.4'
MAIN_IV = b'tru1*eN!tIC.b}j~'
JWT_API_BASE = "https://jwtapi-xyaf.vercel.app/token"

REGION_CONFIG = {
    "BD": {"server_url": "https://clientbp.ppmainecoonghj.com", "release_version": RELEASEVERSION},
    "IND": {"server_url": "https://client.ind.freefiremobile.com", "release_version": RELEASEVERSION},
    "BR": {"server_url": "https://client.us.freefiremobile.com", "release_version": RELEASEVERSION},
}

LOGIN_URLS = {
    "BD": "https://loginbp.ppmainecoonghj.com",
    "IND": "https://loginbp.ppmainecoonghj.com",
    "BR": "https://loginbp.ppmainecoonghj.com",
}

REGION_PRIORITY = ["IND", "BD", "BR"]

# =============================================
# MULTI-BOT ACCOUNTS (6 SLOTS PER REGION)
# Leave unused slots as {"uid": "", "password": ""}
# Failover: Slot 1 -> 2 -> 3 -> 4 -> 5 -> 6
# =============================================
ACCOUNT_CREDENTIALS = {
    "IND": [
        # Slot 1 (SPYRX_OYBXK)
        {"uid": "8649284201", "password": "15FF0E2F24065B1C8FE565FC89F6C6A2B35917910B14DAB6D51DA236EEAA6931"},
        # Slot 2 (SPYRO_61L5J)
        {"uid": "8647534353", "password": "86E37C9774115D1EE3D0242942C5A1F1160D341724513D1FBED8547162AA2FBF"},
        # Slot 3 (SPYROV_CXX7M)
        {"uid": "8643835311", "password": "227DB671E568D53178ED43D57F839C99446BF64F3ACEBC4421867FBA0099C2E8"},
        # Slot 4 (Original app.py IND account as backup)
        {"uid": "83739680706", "password": "A59673A6FC2532AE0BBF787CC751A35A38C46E4A67FAA83739680706B482B85B"},
        # Slot 5 (Add later)
        {"uid": "8655951172", "password": "C5A83672653F56D0313F78410E19DAA8AF44752002A19E725AE28F7F1BC4B0F0"},
        # Slot 6 (Add later)
        {"uid": "498646766760", "password": "BE5B99C95B4B90AAA7686B7400D917F0CBE49864676676096CEC078E94933397"},
    ],
    "BD": [
        # Slot 1 (Original app.py BD account)
        {"uid": "7613904888", "password": "OAYKLLW0MQNI31MWGSTCMLRYQJGWI9KWXQB241A2VM2KXSYFTC5OIBPPPV2LOB9G"},
        # Slots 2-6 (Add later)
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
    ],
    "BR": [
        # Slot 1 (Original app.py BR account)
        {"uid": "7810756496", "password": "507D3250C779A4E73A74B66998E99DD4ED95A6133A07151FC0411A225C405ADD"},
        # Slots 2-6 (Add later)
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
        {"uid": "", "password": ""},
    ],
}
