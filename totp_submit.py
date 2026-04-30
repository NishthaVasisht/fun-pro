import hmac
import hashlib
import struct
import time
import base64
import urllib.request
import urllib.error
import json

def generate_totp(secret: str, time_step: int = 30, digits: int = 10) -> str:
    t = int(time.time()) // time_step
    msg = struct.pack('>Q', t)
    key = secret.encode('utf-8')
    h = hmac.new(key, msg, hashlib.sha512).digest()
    offset = h[-1] & 0x0f
    code = struct.unpack('>I', h[offset:offset+4])[0] & 0x7fffffff
    otp = code % (10 ** digits)
    return str(otp).zfill(digits)

def submit(email: str, gist_url: str, language: str = "python"):
    secret = email + "HENNGECHALLENGE004"
    totp = generate_totp(secret)
    credentials = base64.b64encode(f"{email}:{totp}".encode()).decode()
    payload = json.dumps({
        "github_url": gist_url,
        "contact_email": email,
        "solution_language": language
    }).encode('utf-8')
    req = urllib.request.Request(
        "https://api.challenge.hennge.com/challenges/backend-recursion/004",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Basic {credentials}"
        },
        method="POST"
    )
    print(f"Generated TOTP: {totp}")
    print(f"Sending request...")
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode()
            print(f"Status: {resp.status}")
            print(f"Response: {body}")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"HTTP Error {e.code}: {body}")
    except Exception as ex:
        print(f"Error: {ex}")

if __name__ == "__main__":
    EMAIL = "vasishtnishtha2001@gmail.com"
    GIST_URL = "https://gist.github.com/NishthaVasisht/38141aadf8e99f0897508a2d77d57a11"
    LANGUAGE = "python"
    submit(EMAIL, GIST_URL, LANGUAGE)
