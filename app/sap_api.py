import requests
import json
import urllib3
from app.config import Config

# Disable warning if using self-signed certs for service layer
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class SapServiceLayer:
    def __init__(self, env="DEV"):
        self.config = Config(env).get_sap_api_config()
        self.base_url = self.config['service_layer']
        self.session_cookie = None

    def login(self):
        url = f"{self.base_url}/b1s/v2/Login"
        payload = {
            "CompanyDB": self.config['company_db'],
            "UserName": self.config['username'],
            "Password": self.config['password']
        }
        
        print(f"SAP Login: Attempting to connect to {url} for company {self.config['company_db']}")
        
        response = requests.post(url, json=payload, verify=False)
        if response.status_code == 200:
            data = response.json()
            self.session_cookie = {
                'B1SESSION': data.get('SessionId'),
                'ROUTEID': '.node1' # Assuming default route pattern to keep session pinned
            }
            # Alternatively can just extract 'Set-Cookie' header and keep requests.Session()
            print("SAP Login: Success")
            return True
        else:
            print(f"SAP Login Failed: {response.text}")
            raise Exception(f"SAP Authentication failed: {response.text}")

    def logout(self):
        if not self.session_cookie:
            return
            
        url = f"{self.base_url}/b1s/v2/Logout"
        requests.post(url, cookies=self.session_cookie, verify=False)
        self.session_cookie = None

    def _ensure_session(self):
        if not self.session_cookie:
            self.login()

    def post_internal_reconciliations(self, payload):
        self._ensure_session()
        url = f"{self.base_url}/b1s/v2/InternalReconciliations"
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, headers=headers, cookies=self.session_cookie, json=payload, verify=False)
        return {"status_code": response.status_code, "text": response.text, "json": response.json() if response.status_code in (200, 201) else None}

    def post_journal_entries(self, payload):
        self._ensure_session()
        url = f"{self.base_url}/b1s/v2/JournalEntries"
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, headers=headers, cookies=self.session_cookie, json=payload, verify=False)
        return {"status_code": response.status_code, "text": response.text, "json": response.json() if response.status_code in (200, 201) else None}
