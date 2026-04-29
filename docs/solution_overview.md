# e-Com Reconciliation Solution Documentation

## Overview
This application is a specialized tool for reconciling e-commerce payments with SAP General Ledger (GL) entries. It bridges the gap between payment gateway reports (CSV) and SAP finance data (HANA), providing an interface to match transactions, identify variances, and generate reconciliation payloads for SAP Business One.

## Architecture

### Frontend
The frontend is built as a **Single Image Application (SIA)** embedded directly within `index.html`. It leverages **React** via CDN (with in-browser Babel compilation) for dynamic UI rendering without a complex build step.

-   **Core Framework**: React 18 (UMD).
-   **State Management**: React `useState` and `useEffect` hooks.
-   **Data Parsing**: `PapaParse` for client-side CSV parsing of payment reports.
-   **Styling**: Custom CSS with a "Fintech Teal & Slate" theme, using CSS variables for consistency.
-   **Key Features**:
    -   **Data Loading**: Fetches SAP data via API and Payments data from `data/Payments.csv`.
    -   **Automated Matching**: Matches SAP transactions to Payments based on `payment_id` found in SAP Memo or specific rules (e.g., `C000007`).
    -   **Shopify Integration**: Displays integration errors fetched from the backend.
    -   **Reconciliation Export**: Generates a JSON payload (`reconcile_TIMESTAMP.json`) compliant with SAP B1 Service Layer for posting internal reconciliations.

### Backend
The backend is a lightweight **FastAPI** application serving the frontend and providing data access layers for SAP HANA and MSSQL.

-   **Framework**: FastAPI (Python).
-   **Entry Point**: `app/main.py`.
-   **Static Serving**: Mounts the root directory to serve `index.html` and static assets.
-   **Database Modules**:
    -   `app.database.HanaDB`: Connects to SAP HANA using `hdbcli` to fetch GL entries (`JDT1`/`OJDT`).
    -   `app.database_mssql.MsSqlDB`: Connects to MSSQL using `pyodbc` to fetch Shopify integration errors (`tbl_order`, `tbl_order_detail`).
-   **Configuration**: managed via `app.config.Config`, reading from `config/settings.properties`.

## Data Flow

1.  **Initialization**:
    -   Frontend loads and requests SAP data from `GET /api/sap-data` and Shopify errors from `GET /api/shopify-errors`.
    -   Simultaneously, it fetches `data/Payments.csv`.
2.  **Processing**:
    -   **SAP Data**: Backend queries HANA for specific transaction types (e.g., `ShortName='C000007'`) and returns JSON.
    -   **Matching**: Frontend iterates through SAP rows, attempting to extract a `payment_id` from the Memo field (JSON or Regex) and matches it against the loaded Payment CSV data.
3.  **Reconciliation**:
    -   Matched rows show calculated variances.
    -   Unmatched payment rows are listed as "Pending in Shopify" or "Unmatched GL".
4.  **Posting**:
    -   User selects reconciled rows and clicks "Post SAP".
    -   App generates a JSON file for the user to upload/process with the SAP B1 Service Layer.

## Configuration
The application uses a `config/settings.properties` file for environment-specific settings (DEV, LIVE).

**Structure:**
```ini
[DEV]
# SAP HANA
db.host = ...
db.port = 30015
db.user = ...
db.password = ...
db.name = ...

# MSSQL (Shopify Middleware DB)
mssql.host = ...
mssql.name = ...
mssql.user = ...
mssql.password = ...
```

## API Endpoints
-   `GET /api/sap-data`: Returns list of SAP GL entries (JSON).
-   `GET /api/shopify-errors`: Returns integration error logs from MSSQL (JSON).
