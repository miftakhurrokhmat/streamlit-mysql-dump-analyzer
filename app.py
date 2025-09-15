import streamlit as st
import re
import pandas as pd
import json
import matplotlib.pyplot as plt
import networkx as nx
from pyvis.network import Network
import tempfile
import os

st.set_page_config(page_title="SQL Analyzer", layout="wide")
st.title("📊 MySQL SQL File Analyzer")

uploaded_file = st.file_uploader("Upload file .sql", type=["sql"])

if uploaded_file:
    sql_text = uploaded_file.read().decode("utf-8", errors="ignore")
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    tables, inserts, views, procedures, functions = {}, {}, {}, {}, {}
    foreign_keys = {}

    for stmt in statements:
        stmt_upper = stmt.upper()
        # --- CREATE TABLE ---
        if stmt_upper.startswith("CREATE TABLE"):
            table_name = re.search(r"CREATE TABLE `?(\w+)`?", stmt, re.IGNORECASE).group(1)
            cols = []
            # ambil setiap line, simpan tipe lengkap
            for line in stmt.split("\n"):
                m = re.match(r"\s*`(\w+)`\s+(.*)", line)
                if m:
                    col_name = m.group(1)
                    col_type = m.group(2).rstrip(",").strip()
                    cols.append({"Kolom": col_name, "Tipe Data": col_type})
            tables[table_name] = cols

            # foreign key
            fk_matches = re.findall(
                r"FOREIGN KEY \(`(\w+)`\) REFERENCES `(\w+)`",
                stmt,
                re.IGNORECASE
            )
            if fk_matches:
                foreign_keys[table_name] = fk_matches

        # --- INSERT ---
        elif stmt_upper.startswith("INSERT INTO"):
            table_name = re.search(r"INSERT INTO `?(\w+)`?", stmt, re.IGNORECASE).group(1)
            values_match = re.search(r"VALUES\s*(.*)", stmt, re.IGNORECASE | re.DOTALL)
            if values_match:
                values_part = values_match.group(1).rstrip(";").strip()
                tuples = re.findall(r"\([^\)]*\)", values_part, re.DOTALL)
                row_count = len(tuples)
            else:
                row_count = "?"
            inserts[table_name] = inserts.get(table_name, 0) + row_count

        # --- CREATE VIEW ---
        elif stmt_upper.startswith("CREATE VIEW"):
            view_name = re.search(r"CREATE VIEW `?(\w+)`?", stmt, re.IGNORECASE).group(1)
            views[view_name] = stmt

        # --- CREATE PROCEDURE ---
        elif stmt_upper.startswith("CREATE PROCEDURE"):
            proc_name = re.search(r"CREATE PROCEDURE `?(\w+)`?", stmt, re.IGNORECASE).group(1)
            procedures[proc_name] = stmt

        # --- CREATE FUNCTION ---
        elif stmt_upper.startswith("CREATE FUNCTION"):
            func_name = re.search(r"CREATE FUNCTION `?(\w+)`?", stmt, re.IGNORECASE).group(1)
            functions[func_name] = stmt

    # --- Tabs ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        ["📋 Tables", "📊 Inserts", "🔎 Views", "⚙️ Procedures", "📥 Export", "🕸️ Relations"]
    )

    # --- Tab Tables ---
    with tab1:
        st.subheader("Struktur Tabel")
        for idx, (table, cols) in enumerate(tables.items(), start=1):
            st.markdown(f"### {idx}. 🗂️ {table}")
            df = pd.DataFrame(cols)
            df.index += 1
            st.dataframe(df, use_container_width=True)

    # --- Tab Inserts ---
    with tab2:
        st.subheader("Jumlah Insert per Tabel")
        if inserts:
            df_insert = pd.DataFrame(
                [{"Tabel": t, "Jumlah Record": c} for t, c in inserts.items()]
            )
            st.dataframe(df_insert, use_container_width=True)

            fig, ax = plt.subplots()
            df_plot = df_insert.copy()
            df_plot["Jumlah Record"] = df_plot["Jumlah Record"].apply(lambda x: 0 if x=="?" else x)
            df_plot.plot(kind="bar", x="Tabel", y="Jumlah Record", ax=ax, legend=False)
            ax.set_ylabel("Jumlah Record")
            ax.set_title("Distribusi Insert per Tabel (0 berarti unknown)")
            st.pyplot(fig)
        else:
            st.info("Tidak ada data INSERT ditemukan.")

    # --- Tab Views ---
    with tab3:
        st.subheader("Views")
        if views:
            for name, sql in views.items():
                with st.expander(f"View: {name}"):
                    st.code(sql, language="sql")
        else:
            st.info("Tidak ada VIEW ditemukan.")

    # --- Tab Procedures & Functions ---
    with tab4:
        st.subheader("Procedures & Functions")
        if procedures:
            st.markdown("### Procedures")
            for name, sql in procedures.items():
                with st.expander(f"Procedure: {name}"):
                    st.code(sql, language="sql")

        if functions:
            st.markdown("### Functions")
            for name, sql in functions.items():
                with st.expander(f"Function: {name}"):
                    st.code(sql, language="sql")

        if not procedures and not functions:
            st.info("Tidak ada Procedure atau Function ditemukan.")

    # --- Tab Export ---
    with tab5:
        st.subheader("Export Data")
        result = {
            "tables": tables,
            "inserts": inserts,
            "views": views,
            "procedures": procedures,
            "functions": functions,
            "foreign_keys": foreign_keys
        }

        json_str = json.dumps(result, indent=2, ensure_ascii=False)
        st.download_button("💾 Download JSON", json_str, file_name="analysis.json")

        if inserts:
            df_insert = pd.DataFrame(
                [{"Tabel": t, "Jumlah Record": c} for t, c in inserts.items()]
            )
            csv_str = df_insert.to_csv(index=False).encode("utf-8")
            st.download_button("📑 Download CSV (Insert Summary)", csv_str, file_name="insert_summary.csv")

    # --- Tab Relations ---
    with tab6:
        st.subheader("Relasi Antar Tabel (Foreign Keys)")

        if foreign_keys or tables:
            layout_option = st.selectbox(
                "Pilih Layout Graph",
                ["spring", "circular", "kamada_kawai"],
                index=0
            )

            G = nx.DiGraph()

            for table in tables.keys():
                count = inserts.get(table, 0)
                label = f"{table} ({count})"
                if len(label) > 20:
                    label = label[:17] + "..."
                G.add_node(table, label=label)

            for table, fks in foreign_keys.items():
                for col, ref_table in fks:
                    G.add_edge(table, ref_table, label=col)

            # --- Pyvis HTML ---
            with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp_file:
                net = Network(height="500px", width="100%", bgcolor="#ffffff", font_color="black", directed=True)
                for node, data in G.nodes(data=True):
                    net.add_node(node, label=data["label"])
                for src, dst, data in G.edges(data=True):
                    net.add_edge(src, dst, label=data.get("label", ""))
                net.save_graph(tmp_file.name)

            with open(tmp_file.name, "r", encoding="utf-8") as f:
                html_content = f.read()

            st.components.v1.html(html_content, height=600)
            st.download_button(
                "💾 Download Graph (HTML Interaktif)",
                data=html_content,
                file_name="relations.html",
                mime="text/html"
            )
            os.unlink(tmp_file.name)

            # --- Static PNG ---
            if layout_option == "spring":
                pos = nx.spring_layout(G, seed=42)
            elif layout_option == "circular":
                pos = nx.circular_layout(G)
            elif layout_option == "kamada_kawai":
                pos = nx.kamada_kawai_layout(G)

            fig, ax = plt.subplots(figsize=(8, 5))
            nx.draw(
                G, pos,
                with_labels=True,
                labels={n: d["label"] for n, d in G.nodes(data=True)},
                node_size=2500, node_color="lightblue", font_size=9, ax=ax
            )
            edge_labels = nx.get_edge_attributes(G, "label")
            nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, ax=ax)
            st.pyplot(fig)

            tmp_png = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
            fig.savefig(tmp_png.name, format="png")
            tmp_png.close()
            with open(tmp_png.name, "rb") as f:
                st.download_button("📥 Download Graph (PNG)", f, file_name="relations.png", mime="image/png")
            os.unlink(tmp_png.name)

        else:
            st.info("Tidak ada FOREIGN KEY atau tabel untuk divisualisasikan.")
