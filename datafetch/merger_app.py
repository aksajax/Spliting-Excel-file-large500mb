import streamlit as st
import pandas as pd
import polars as pl
from io import BytesIO
import time

# Page Configuration
st.set_page_config(page_title="Multi-File Merger Pro", layout="wide")

st.title("🚀 Professional Multi-File Merger")
st.write("Excel (xlsx, xls) aur CSV files ko upload karein aur unhe turant ek single file mein convert karein.")

# 1. Multi-file uploader (Max 10 files)
uploaded_files = st.file_uploader(
    "Files select karein (Max 10)", 
    type=['xlsx', 'xls', 'csv'], 
    accept_multiple_files=True
)

if uploaded_files:
    if len(uploaded_files) > 10:
        st.warning("Limit exceed: Sirf pehli 10 files hi process ki jayengi.")
        uploaded_files = uploaded_files[:10]

    st.write(f"📁 **Selected Files:** {len(uploaded_files)}")
    
    # 2. Merger Logic
    if st.button("🔗 Combine & Merge Files"):
        all_dfs = []
        start_time = time.time()
        
        progress_bar = st.progress(0)
        
        for index, uploaded_file in enumerate(uploaded_files):
            try:
                if uploaded_file.name.endswith('.csv'):
                    # Polars CSV ke liye bohot fast hai
                    temp_df = pl.read_csv(uploaded_file).to_pandas()
                else:
                    # Calamine engine Excel ke liye fast hai
                    temp_df = pd.read_excel(uploaded_file, engine='calamine')
                
                # Check karein agar data empty hai
                if not temp_df.empty:
                    # File ka naam ek column mein daal dete hain taaki pata chale data kahan se aaya
                    temp_df['Source_File'] = uploaded_file.name
                    all_dfs.append(temp_df)
                
                # Progress update
                progress_bar.progress((index + 1) / len(uploaded_files))
            
            except Exception as e:
                st.error(f"Error reading {uploaded_file.name}: {e}")

        if all_dfs:
            # Sabko ek saath combine karein
            final_df = pd.concat(all_dfs, ignore_index=True)
            end_time = time.time()
            
            st.success(f"Done! Combined {len(final_df)} rows in {end_time - start_time:.2f} seconds.")
            
            # Preview
            st.subheader("Combined Data Preview")
            st.dataframe(final_df.head(100), width="stretch")

            # 3. Download Options
            st.divider()
            col1, col2 = st.columns(2)
            
            with col1:
                # Excel Download
                def convert_to_excel(df):
                    output = BytesIO()
                    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                        df.to_excel(writer, index=False, sheet_name='Merged_Data')
                    return output.getvalue()

                st.download_button(
                    label="📥 Download as Excel (XLSX)",
                    data=convert_to_excel(final_df),
                    file_name="combined_output.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            with col2:
                # CSV Download (Badi file ke liye fast)
                csv_data = final_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download as CSV (Recommended for Large Data)",
                    data=csv_data,
                    file_name="combined_output.csv",
                    mime="text/csv"
                )
        else:
            st.error("Koi valid data merge nahi ho paya.")

else:
    st.info("Pehle upar diye gaye box mein files upload karein.")

# Footer
st.caption("Tip: Agar system low RAM hai toh CSV download option ka use karein.")