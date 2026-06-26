import streamlit as st
import polars as pl
import os
import shutil

st.set_page_config(page_title="Hard Drive Splitter", layout="wide")

st.title("📂 Desktop-Based Data Splitter")
st.info("Browser crash se bachne ke liye, ye files seedha aapke PC ke folder mein save hongi.")

uploaded_file = st.file_uploader("Upload Excel/CSV", type=["xlsx", "csv"])

if uploaded_file:
    # 1. Output Folder Setup
    output_dir = "split_files_output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    else:
        # Purani files clear karna
        shutil.rmtree(output_dir)
        os.makedirs(output_dir)

    try:
        if "df_main" not in st.session_state:
            with st.spinner('Reading large file...'):
                if uploaded_file.name.endswith('.xlsx'):
                    st.session_state.df_main = pl.read_excel(uploaded_file, infer_schema_length=0)
                else:
                    st.session_state.df_main = pl.read_csv(uploaded_file, infer_schema_length=0)

        df = st.session_state.df_main
        total_rows = df.height
        st.success(f"✅ Loaded {total_rows:,} rows.")

        rows_per_file = st.number_input("Rows per file:", min_value=1000, value=50000)

        if st.button("🚀 Process & Save to My PC"):
            num_chunks = (total_rows // rows_per_file) + (1 if total_rows % rows_per_file > 0 else 0)
            
            progress_bar = st.progress(0)
            
            for i in range(num_chunks):
                start_idx = i * rows_per_file
                chunk = df.slice(start_idx, rows_per_file)
                
                # File Path
                file_path = os.path.join(output_dir, f"part_{i+1}.csv")
                
                # Seedha Hard Drive mein save karna (RAM bachegi)
                chunk.write_csv(file_path)
                
                progress_bar.progress((i + 1) / num_chunks)

            st.success(f"🎉 Saari {num_chunks} files save ho gayi hain!")
            st.balloons()
            
            # r-string use karke path dikhana
            full_path = os.path.abspath(output_dir)
            st.code(f"Files yahan check karein: {full_path}")
            
            # Folder open karne ka button (Windows only)
            if os.name == 'nt':
                os.startfile(output_dir)

    except Exception as e:
        st.error(f"Error: {e}")