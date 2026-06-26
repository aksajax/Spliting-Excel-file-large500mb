import streamlit as st
import pandas as pd
import duckdb

# Page configuration
st.set_page_config(page_title="Fine Intersection Matcher", layout="wide")

st.title("🎯 Fine Intersection Matcher")
st.write("Wahi data dikhayega jo **Dono Files** mein common hai.")

# 1. File Uploaders
col1, col2 = st.columns(2)
with col1:
    file1 = st.file_uploader("Upload File 1 (Keywords/Base)", type=['xlsx', 'csv'])
with col2:
    file2 = st.file_uploader("Upload File 2 (Large Database)", type=['xlsx', 'csv'])

if file1 and file2:
    @st.cache_data(show_spinner="Files load ho rahi hain...")
    def load_data(f):
        if f.name.endswith('.csv'):
            return pd.read_csv(f)
        return pd.read_excel(f, engine='calamine')

    df_k = load_data(file1)
    df_d = load_data(file2)

    st.divider()
    
    # Matching Pairs logic
    if 'match_pairs' not in st.session_state:
        st.session_state.match_pairs = [0]

    pairs_data = []
    st.subheader("Select Matching Columns")
    for i in st.session_state.match_pairs:
        c1, c2, c3 = st.columns([4, 4, 1])
        with c1:
            kw_c = st.selectbox(f"File 1 Column", df_k.columns, key=f"kw_{i}")
        with c2:
            db_c = st.selectbox(f"File 2 Column", df_d.columns, key=f"db_{i}")
        with c3:
            st.write(" ") 
            if st.button("❌", key=f"del_{i}"):
                if len(st.session_state.match_pairs) > 1:
                    st.session_state.match_pairs.remove(i)
                    st.rerun()
        pairs_data.append((kw_c, db_c))

    if st.button("➕ Add More Columns"):
        st.session_state.match_pairs.append(max(st.session_state.match_pairs) + 1)
        st.rerun()

    st.divider()

    # --- Processing Logic (Fine & Fast) ---
    if st.button("🚀 Run Fine Match"):
        with st.spinner("Dono files ka common data nikaal raha hoon..."):
            try:
                con = duckdb.connect(database=':memory:')
                con.register('table_k', df_k)
                con.register('table_d', df_d)

                # Query Logic: 
                # Hum INNER JOIN kar rahe hain taaki wahi data aaye jo File 1 mein bhi ho.
                # Hum lower case aur string conversion use kar rahe hain taaki fine matching ho.
                
                join_conditions = []
                for kw_col, db_col in pairs_data:
                    cond = f"contains(lower(CAST(d.\"{db_col}\" AS VARCHAR)), lower(CAST(k.\"{kw_col}\" AS VARCHAR)))"
                    join_conditions.append(cond)
                
                # Agar multiple column pairs hain toh hum 'OR' use karenge join ke andar
                all_joins = " OR ".join(join_conditions)

                # Hum File 1 (k) aur File 2 (d) dono ke columns select karenge
                # Taaki hum dekh sakein ki File 1 ki kaunsi row File 2 se match hui
                query = f"""
                    SELECT k.*, d.*
                    FROM table_k k
                    INNER JOIN table_d d ON ({all_joins})
                    WHERE k."{pairs_data[0][0]}" IS NOT NULL
                """
                
                matched_df = con.execute(query).df()

                if not matched_df.empty:
                    # Duplicate columns handle karna (agar dono files mein same name ke columns hain)
                    st.success(f"Dono files mein common records mil gaye: {len(matched_df):,}")
                    
                    st.dataframe(matched_df, use_container_width=True)

                    # Result Download
                    csv = matched_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Intersected Data (CSV)",
                        data=csv,
                        file_name="intersection_match.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("Koi bhi data File 1 aur File 2 mein common nahi mila.")
                
                con.close()

            except Exception as e:
                st.error(f"Error: {str(e)}")
else:
    st.info("Intersection check karne ke liye dono files upload karein.")