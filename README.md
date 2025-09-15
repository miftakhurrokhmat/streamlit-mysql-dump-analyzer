# 📊 Streamlit MySQL Dump Analyzer

A web-based tool to analyze MySQL `.sql` dump files. This Streamlit app parses SQL files, extracts tables, columns, inserts, views, procedures, functions, and foreign key relationships, and provides interactive and static visualizations.

---

## Features

- **Table Analysis:** View table structures including columns and data types.
- **Insert Summary:** Count of records per table with bar chart visualization.
- **Views:** Browse and inspect SQL views.
- **Procedures & Functions:** Explore stored procedures and functions.
- **Foreign Key Relations:** Interactive graph of table relationships and static PNG visualization.
- **Export Options:** Download analysis results as JSON, CSV, or interactive HTML graph.

---

## Installation

1. Clone this repository:

```bash
git clone https://github.com/miftakhurrokhmat/streamlit-mysql-dump-analyzer.git
cd streamlit-mysql-dump-analyzer
```

2. Create a virtual environment (optional but recommended):

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies:

```bash
pip install streamlit pandas matplotlib networkx pyvis sqlparse scipy
```

---

## Usage

1. Run the Streamlit app:

```bash
streamlit run app.py
```

2. Upload your `.sql` dump file. The app will automatically parse and analyze it.

3. Navigate through the tabs:
   - **📋 Tables** – View table structures.
   - **📊 Inserts** – See the number of inserted records per table.
   - **🔎 Views** – Explore views.
   - **⚙️ Procedures** – Browse stored procedures and functions.
   - **📥 Export** – Download JSON, CSV, or interactive HTML.
   - **🕸️ Relations** – Visualize foreign key relationships.

---

## Supported SQL Objects

- **Tables** (`CREATE TABLE`)
- **Inserts** (`INSERT INTO`)
- **Views** (`CREATE VIEW`)
- **Procedures** (`CREATE PROCEDURE`)
- **Functions** (`CREATE FUNCTION`)
- **Foreign Keys** (`FOREIGN KEY ... REFERENCES`)

---

## Notes

- The app uses regex and `sqlparse` for SQL parsing; extremely complex SQL may require manual adjustment.
- Large `.sql` files may take some time to process.
- Interactive network graphs are created using `PyVis`, while static graphs use `NetworkX` and `Matplotlib`.

---

## License

MIT License © 2025

---

## Author

- Miftakhurrokhmat – [GitHub](https://github.com/miftakhurrokhmat)