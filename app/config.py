
import configparser
import os

class Config:
    def __init__(self, env="DEV"):
        self.config = configparser.ConfigParser()
        # Path relative to execution? Assume run from root
        self.path = os.path.join(os.getcwd(), 'config', 'settings.properties')
        self.config.read(self.path)
        self.env = env.upper()

    def get_db_config(self):
        if self.env not in self.config:
            raise Exception(f"Environment {self.env} not found in settings.properties")
        
        return {
            "address": self.config[self.env].get('db.host'),
            "port": int(self.config[self.env].get('db.port', 30015)),
            "user": self.config[self.env].get('db.user'),
            "password": self.config[self.env].get('db.password'),
            "dbname": self.config[self.env].get('db.name')
        }

    def get_mssql_config(self):
        if self.env not in self.config:
            raise Exception(f"Environment {self.env} not found in settings.properties")
        
        return {
            "server": self.config[self.env].get('mssql.host'),
            "port": self.config[self.env].get('mssql.port'), # Optional, default None
            "user": self.config[self.env].get('mssql.user'),
            "password": self.config[self.env].get('mssql.password'),
            "database": self.config[self.env].get('mssql.name')
        }

    def get_sap_api_config(self):
        if self.env not in self.config:
            raise Exception(f"Environment {self.env} not found in settings.properties")
        
        return {
            "company_db": self.config[self.env].get('api.CompanyDB'),
            "username": self.config[self.env].get('api.UserName'),
            "password": self.config[self.env].get('api.Password'),
            "service_layer": self.config[self.env].get('api.ServiceLayer', 'https://192.168.100.60:50000')
        }

# Global instance could be created here or per request
