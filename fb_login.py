"""
Facebook Mobile Login Script
Uses m.facebook.com mobile endpoint with Bloks API
Educational demonstration of web authentication flow analysis
"""

import requests
import re
import time
import uuid

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────


USERNAME = "kevej61822@kosave.com"
PASSWORD = "curltest"

# ─────────────────────────────────────────────
#  HEADERS — mimics Android Chrome on m.facebook.com
# ─────────────────────────────────────────────

HEADERS = {
    'authority': 'm.facebook.com',
    'accept': '*/*',
    'accept-language': 'en-BD,en-GB;q=0.9,en-US;q=0.8,en;q=0.7',
    'content-type': 'application/x-www-form-urlencoded;charset=UTF-8',
    'origin': 'https://m.facebook.com',
    'referer': 'https://m.facebook.com/',
    'sec-ch-prefers-color-scheme': 'dark',
    'sec-ch-ua': '"Chromium";v="137", "Not/A)Brand";v="24"',
    'sec-ch-ua-full-version-list': '"Chromium";v="137.0.7337.0", "Not/A)Brand";v="24.0.0.0"',
    'sec-ch-ua-mobile': '?1',
    'sec-ch-ua-model': '"RMX5003"',
    'sec-ch-ua-platform': '"Android"',
    'sec-ch-ua-platform-version': '"16.0.0"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': (
        'Mozilla/5.0 (Linux; Android 10; K) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/137.0.0.0 Mobile Safari/537.36'
    ),
}

# ─────────────────────────────────────────────
#  STEP 1: Extract tokens from login page
# ─────────────────────────────────────────────

def get_login_tokens(session):
    """
    GET m.facebook.com/login/ and scrape:
      - __rev       (server revision)
      - fb_dtsg     (CSRF token)
      - jazoest     (sprinkle param)
      - lsd         (lightweight state data)
      - __hsi       (request hash)
    Returns dict of tokens or raises on parse failure.
    """
    resp = session.get("https://m.facebook.com/login/").text

    def extract(pattern, name):
        match = re.search(pattern, resp)
        if not match:
            raise ValueError(f"Could not extract: {name}")
        return match.group(1)

    return {
        "rev":     extract(r'"server_revision":(\d+)', "__rev"),
        "dtsg":    extract(r'"dtsg":\{"token":"(.*?)"', "fb_dtsg"),
        "jazoest": extract(r'"initSprinkleParamName":"jazoest","initSprinkleValue":"(\d+)"', "jazoest"),
        "lsd":     extract(r'"lsd":"(.*?)"', "lsd"),
        "hsi":     extract(r'"hsi":"(.*?)"', "__hsi"),
    }

# ─────────────────────────────────────────────
#  STEP 2: Build POST payload
# ─────────────────────────────────────────────

def build_payload(tokens, uid, pas):
    """
    Constructs the Bloks API POST body.
    password field uses Facebook's plain-text format:
      #PWD_BROWSER:0:<unix_timestamp>:<plaintext_password>
    waterfall_id is a fresh UUID per attempt (session tracking).
    """
    waterfall_id = str(uuid.uuid4())
    timestamp    = str(int(time.time()))

    params_json = (
        '{"params":"{\\"server_params\\":{'
        '\\"credential_type\\":\\"password\\",'
        '\\"username_text_input_id\\":\\"hl3f2g:66\\",'
        '\\"password_text_input_id\\":\\"hl3f2g:67\\",'
        '\\"login_source\\":\\"Login\\",'
        '\\"login_credential_type\\":\\"none\\",'
        '\\"server_login_source\\":\\"login\\",'
        '\\"ar_event_source\\":\\"login_home_page\\",'
        '\\"should_trigger_override_login_success_action\\":0,'
        '\\"should_trigger_override_login_2fa_action\\":0,'
        '\\"is_caa_perf_enabled\\":0,'
        '\\"reg_flow_source\\":\\"login_home_native_integration_point\\",'
        '\\"caller\\":\\"gslr\\",'
        '\\"is_from_landing_page\\":0,'
        '\\"is_from_empty_password\\":0,'
        '\\"is_from_aymh\\":0,'
        '\\"is_from_password_entry_page\\":0,'
        '\\"is_from_assistive_id\\":0,'
        '\\"is_from_msplit_fallback\\":0,'
        '\\"two_step_login_type\\":\\"one_step_login\\",'
        '\\"left_nav_button_action\\":\\"NONE\\",'
        '\\"INTERNAL__latency_qpl_marker_id\\":36707139,'
        '\\"INTERNAL__latency_qpl_instance_id\\":\\"106335642400336\\",'
        '\\"device_id\\":null,'
        '\\"family_device_id\\":null,'
        f'\\"waterfall_id\\":\\"{waterfall_id}\\",'
        '\\"offline_experiment_group\\":null,'
        '\\"layered_homepage_experiment_group\\":null,'
        '\\"is_platform_login\\":0,'
        '\\"is_from_logged_in_switcher\\":0,'
        '\\"is_from_logged_out\\":0,'
        '\\"access_flow_version\\":\\"pre_mt_behavior\\",'
        '\\"login_surface\\":\\"login_home\\",'
        '\\"login_entry_point\\":\\"logged_out\\"},'
        '\\"client_input_params\\":{'
        '\\"machine_id\\":\\"\\",'
        '\\"cloud_trust_token\\":null,'
        '\\"block_store_machine_id\\":\\"\\",'
        '\\"zero_balance_state\\":\\"\\",'
        f'\\"contact_point\\":\\"{uid}\\",'
        f'\\"password\\":\\"#PWD_BROWSER:0:{timestamp}:{pas}\\",'
        '\\"accounts_list\\":[],'
        '\\"fb_ig_device_id\\":[],'
        '\\"secure_family_device_id\\":\\"\\",'
        '\\"encrypted_msisdn\\":\\"\\",'
        '\\"headers_infra_flow_id\\":\\"\\",'
        '\\"try_num\\":1,'
        '\\"login_attempt_count\\":1,'
        '\\"event_flow\\":\\"login_manual\\",'
        '\\"event_step\\":\\"home_page\\",'
        '\\"openid_tokens\\":{},'
        '\\"auth_secure_device_id\\":\\"\\",'
        '\\"client_known_key_hash\\":\\"\\",'
        '\\"has_whatsapp_installed\\":0,'
        '\\"sso_token_map_json_string\\":\\"\\",'
        '\\"should_show_nested_nta_from_aymh\\":0,'
        '\\"password_contains_non_ascii\\":\\"false\\",'
        '\\"has_granted_read_contacts_permissions\\":0,'
        '\\"has_granted_read_phone_permissions\\":0,'
        '\\"lois_settings\\":{\\"lois_token\\":\\"\\"}'
        '}}"}' 
    )

    post_data = {
        '__aaid':  '0',
        '__user':  '0',
        '__a':     '1',
        '__req':   '5',
        '__hs':    '20656.BP:wbloks_caa_pkg.2.0...0',
        'dpr':     '3',
        '__ccg':   'GOOD',
        '__rev':   tokens['rev'],
        '__s':     'p0tzdd:25im5s:fpyfq5',
        '__hsi':   tokens['hsi'],
        '__dyn':   ('0wzpawlE72fDg9ppo5S12wAxu13wqobE6u7E39x67o1g8hw23E52q1ew2io0D24o1'
                    'MUaE1Do1u81x82ewnE3fwww5NyE25w8W0Lo6-1CwOw5jw4JwzK0zo3jwea'),
        'fb_dtsg': tokens['dtsg'],
        'jazoest': tokens['jazoest'],
        'lsd':     tokens['lsd'],
        'params':  params_json,
    }

    query_params = {
        'appid':  'com.bloks.www.bloks.caa.login.async.send_login_request',
        'type':   'action',
        '__bkv':  '6bfc9625e6ce712de48da7f5ccec150773c0c1f5563739e3ebf9533af8a92f71',
    }

    return post_data, query_params

# ─────────────────────────────────────────────
#  STEP 3: Detect result from response
# ─────────────────────────────────────────────

def detect_result(cookies, response_text):
    """
    Checks cookies and response body to determine login outcome.

    Success  → 'c_user' cookie is set
    Failure signals found in Bloks JSON payload:
      - FIRST_PASSWORD_FAILURE  → wrong password
      - checkpoint              → suspicious login / identity verify
      - two_factor / 2fa        → 2FA code required
      - captcha / recaptcha     → bot check triggered
      - rate / try again        → too many attempts
    """
    cookie_keys = cookies.get_dict().keys()

    if "c_user" in cookie_keys:
        uid = cookies.get_dict().get("c_user", "unknown")
        return "SUCCESS", f"Logged in! UID: {uid}"

    text = response_text.lower()

    checks = [
        (["first_password_failure", "wrong_password", "incorrect password"],
         "WRONG_PASSWORD",   "Password is incorrect"),
        (["checkpoint", "suspicious"],
         "CHECKPOINT",       "Account checkpoint — Facebook wants identity verification"),
        (["two_factor", "2fa", "otp", "code sent"],
         "TWO_FACTOR",       "2FA required — check SMS/email/authenticator"),
        (["captcha", "recaptcha", "robot"],
         "CAPTCHA",          "CAPTCHA triggered — try with a real browser session first"),
        (["rate", "try again later", "too many"],
         "RATE_LIMITED",     "Rate limited — wait before retrying"),
        (["locked", "disabled", "suspended"],
         "ACCOUNT_LOCKED",   "Account locked or disabled"),
    ]

    for signals, code, message in checks:
        if any(s in text for s in signals):
            return code, message

    return "UNKNOWN", f"Unrecognized response (first 400 chars):\n{response_text[:400]}"

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

def main():
    session = requests.Session()
    session.headers.update(HEADERS)

    print("[*] Fetching login page tokens...")
    try:
        tokens = get_login_tokens(session)
    except ValueError as e:
        print(f"[!] Token extraction failed: {e}")
        return

    print(f"[*] Tokens OK — rev={tokens['rev']}")
    print("[*] Sending login request...")

    post_data, query_params = build_payload(tokens, USERNAME, PASSWORD)
    response = session.post(
        'https://m.facebook.com/async/wbloks/fetch/',
        params=query_params,
        data=post_data
    )

    code, message = detect_result(session.cookies, response.text)

    print(f"\n[RESULT] {code}")
    print(f"         {message}")

if __name__ == "__main__":
    main()
