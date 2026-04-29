
from hdbcli import dbapi
from app.config import Config
import decimal
import datetime

class HanaDB:
    def __init__(self, env="DEV"):
        self.cfg = Config(env).get_db_config()
    
    def get_connection(self):
        return dbapi.connect(
            address=self.cfg['address'],
            port=self.cfg['port'],
            user=self.cfg['user'],
            password=self.cfg['password'],
            currentSchema=self.cfg.get('dbname') # Set schema to DB Name
        )

    def fetch_sap_data(self):
        query = """
        SELECT 
            T0."ShortName",
            T0."TransId",
            T0."RefDate",
            T0."Line_ID" AS "TransRowId",
            CAST(T0."TransType" AS NVARCHAR(20)) AS "SrcObjTyp",
            
            CASE 
                WHEN T0."TransType" = 30 THEN T0."TransId"
                ELSE T0."CreatedBy"
            END AS "SrcObjAbs",

            CASE 
                WHEN T0."BalDueDeb" > 0 THEN 'codDebit'
                WHEN T0."BalDueCred" > 0 THEN 'codCredit'
            END AS "CreditOrDebit",

            (T0."BalDueDeb" + T0."BalDueCred") AS "ReconcileAmount",
            T1."Memo"

        FROM JDT1 T0 INNER JOIN OJDT T1 ON T0."TransId" = T1."TransId" 
        WHERE 
            T0."ShortName" = 'C000007' 
        """
        
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query)
            # Fetch as dictionary logic or tuples
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            result = []
            for row in rows:
                item = {}
                for i, col in enumerate(columns):
                    val = row[i]
                    # Handle Decimals for JSON serialization if needed, though FastAPI handles some
                    if isinstance(val, decimal.Decimal):
                        val = float(val) 
                    item[col] = val
                result.append(item)
            return result
        finally:
            cursor.close()
            conn.close()
