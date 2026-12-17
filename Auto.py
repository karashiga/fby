import requests
import time
import random
from bs4 import BeautifulSoup

# Configuration
TEMPMAIL_API = "https://tempmail.io/api/v1/"
FACEBOOK_CREATE_URL = "https://www.facebook.com/reg.php"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_temp_email():
    response = requests.get(f"{TEMPMAIL_API}inbox")
    return response.json()

def create_facebook_account(email_data):
    print(f"Creating account with: {email_data['email']}")
    
    # Step 1: Get Registration Form Token
    fb_create_page = requests.get(FACEBOOK_CREATE_URL, headers=HEADERS)
    soup = BeautifulSoup(fb_create_page.text, 'html.parser')
    jazoest = soup.find("input", {"name": "jazoest"})["value"]
    
    # Step 2: Fill Form Data (Randomized for uniqueness)
    first_name = "John"
    last_name = "Doe"
    password = "SecurePass123!"
    dob_day = random.randint(1, 28)
    dob_month = random.randint(1, 12)
    dob_year = 1995
    gender = "m"
    
    payload = {
        "jazoest": jazoest,
        "firstname": first_name,
        "lastname": last_name,
        "reg_email__": email_data['email'],
        "reg_password__": password,
        "birthday_day": dob_day,
        "birthday_month": dob_month,
        "birthday_year": dob_year,
        "sex": gender,
        "locale": "en_US"
    }
    
    # Step 3: Submit Registration
    session = requests.Session()
    session.headers.update(HEADERS)
    response = session.post(FACEBOOK_CREATE_URL, data=payload)
    
    # Check for success indicators (simplified logic)
    if "welcome" in response.text.lower() or "confirm" in response.text.lower():
        print("Account creation successful.")
        
        # Extract Cookies (Appstate simulation via cookies)
        cookies_dict = {name: value for name, value in session.cookies.items()}
        
        # Extract Security Validation Token (if present in response)
        cookie_data = []
        for c in session.cookies:
            cookie_data.append(f"{c.name}={c.value}")
        
        appstate = "; ".join(cookie_data)
        
        return {
            "email": email_data['email'],
            "password": password,
            "appstate": appstate,
            "cookies": cookie_data
        }
    else:
        print("Verification or Error encountered.")
        return None

def check_email_inbox(email_id, token):
    # Polling for verification code
    print("Checking inbox for validation code...")
    while True:
        resp = requests.get(f"{TEMPMAIL_API}inbox/{email_id}", headers={"Authorization": f"Bearer {token}"})
        messages = resp.json()
        for msg in messages:
            if "Facebook" in msg.get("subject", ""):
                return msg["body"]
        time.sleep(5)

def main():
    # Loop to create multiple accounts with interval
    for i in range(5):
        temp_data = get_temp_email()
        email_id = temp_data['id']
        email_addr = temp_data['email']
        
        result = create_facebook_account(temp_data)
        
        if result:
            print(f"--- Account {i+1} Details ---")
            print(f"Email: {result['email']}")
            print(f"Password: {result['password']}")
            print(f"AppState: {result['appstate']}")
            print(f"Login Cookie: {result['cookies']}")
            print("---------------------------")
        
        # Interval between creations
        time.sleep(10)

if __name__ == "__main__":
    main()
