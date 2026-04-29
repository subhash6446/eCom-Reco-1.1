import pyodbc
from app.config import Config

class MsSqlDB:
    def __init__(self, env="DEV"):
        self.cfg = Config(env).get_mssql_config()
    
    def get_connection(self):
        # Construct connection string
        # driver = '{ODBC Driver 17 for SQL Server}' # Preferred if installed
        driver = '{SQL Server}' # Fallback/Standard on Windows
        
        server = self.cfg['server']
        port = self.cfg.get('port')
        database = self.cfg['database']
        user = self.cfg['user']
        password = self.cfg['password']
        
        # Build server string
        server_str = server
        if port:
            server_str = f"{server},{port}"
        
        conn_str = f'DRIVER={driver};SERVER={server_str};DATABASE={database};UID={user};PWD={password}'
        try:
            return pyodbc.connect(conn_str)
        except Exception as e:
            # Mask password for security before printing
            safe_conn_str = conn_str.replace(password, '******')
            print(f"Error connecting to MSSQL. Connection String: {safe_conn_str}")
            raise e

    def fetch_integration_errors(self):
        query = """
        SELECT TOP (50000)
            T1.date_created,
            T0.[order_id]
            ,T1.[Web_Order_ID2]
            ,T0.[ERP_SKU_Code]
            ,T0.[title]
            ,T0.[quantity]     
            ,T1.[TC_SyncStatus]
            ,T1.[TC_Message]
            ,T0.[product_id]
            ,T0.[Web_Item_ID]
            ,T1.[payment_reference]
            ,T1.[ERP_Invoice_ID]
        FROM [dbo].[tbl_order_detail] T0  INNER JOIN 
        [dbo].[tbl_order] T1 ON T0.[order_id]= T1.[order_id]
        ORDER BY T1.date_created DESC 
        """
        # Note: Removed explicit DB name [B2CStagingDB_v4_4] from query to rely on connection's default DB,
        # ensuring environment isolation (e.g., DEV vs LIVE databases).
        
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query)
            # Fetch data and convert to list of dicts
            columns = [column[0] for column in cursor.description]
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            return results
        finally:
            cursor.close()
            conn.close()
