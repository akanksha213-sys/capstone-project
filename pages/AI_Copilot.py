import streamlit as st
import pandas as pd
from utils.helpers import render_filters
from services.recommendation_engine import process_copilot_query

st.set_page_config(page_title="AI Copilot - AI Marketing Analyzer", page_icon="🤖", layout="wide")

st.markdown("<h2 style='color:#2a5298;'>🤖 AI Marketing Copilot</h2>", unsafe_allow_html=True)
st.markdown("---")

if 'cleaned_df' not in st.session_state or st.session_state['cleaned_df'] is None:
    st.warning("⚠️ **No Dataset Loaded!** Please go to the **🏠 Home Page** in the sidebar to upload a CSV file or load the demo dataset.")
    
    if st.button("⚡ Load Demo Dataset and Continue", use_container_width=True):
        import io
        from utils.helpers import generate_sample_csv_data, clean_data, map_and_validate_columns
        sample_csv_str = generate_sample_csv_data()
        raw_df = pd.read_csv(io.StringIO(sample_csv_str))
        mapped_df, original_mapping, missing_cols = map_and_validate_columns(raw_df)
        cleaned_df, cleaning_summary = clean_data(mapped_df)
        st.session_state['cleaned_df'] = cleaned_df
        st.session_state['cleaning_summary'] = cleaning_summary
        st.rerun()
else:
    cleaned_df = st.session_state['cleaned_df']
    
    # Render synchronized sidebar filters
    filtered_df, filter_params = render_filters(cleaned_df)
    
    if filtered_df.empty:
        st.warning("⚠️ **No Data Matches Selected Filters!** Please adjust your filter selections in the sidebar.")
    else:
        st.markdown("#### 💬 Conversational AI Assistant")
        st.markdown("Ask natural language questions about your campaigns, KPIs, platforms, health scores, and opportunities.")

        # Initialize session state for chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
            
        # Initialize session state for query trigger (for click suggestions)
        if "copilot_query" not in st.session_state:
            st.session_state.copilot_query = ""

        # Suggested clickable questions
        st.markdown("<span style='font-size:0.85rem; color:#868e96; font-weight:700;'>⚡ SUGGESTED QUESTIONS:</span>", unsafe_allow_html=True)
        col_s1, col_s2, col_s3 = st.columns(3)
        col_s4, col_s5, col_s6 = st.columns(3)
        
        suggestions = [
            ("🏆 Show my top-performing campaigns", "Show my top-performing campaigns"),
            ("🛑 Identify budget waste", "Identify budget waste"),
            ("📈 Explain conversion trends", "Explain conversion trends"),
            ("⚙️ Recommend ad budget changes", "Recommend budget changes"),
            ("📝 Summarize campaign performance", "Summarize campaign performance"),
            ("🌱 Find scaling opportunities", "Find scaling opportunities")
        ]
        
        def set_query(q):
            st.session_state.copilot_query = q

        with col_s1:
            if st.button(suggestions[0][0], use_container_width=True, on_click=set_query, args=(suggestions[0][1],)):
                pass
        with col_s2:
            if st.button(suggestions[1][0], use_container_width=True, on_click=set_query, args=(suggestions[1][1],)):
                pass
        with col_s3:
            if st.button(suggestions[2][0], use_container_width=True, on_click=set_query, args=(suggestions[2][1],)):
                pass
        with col_s4:
            if st.button(suggestions[3][0], use_container_width=True, on_click=set_query, args=(suggestions[3][1],)):
                pass
        with col_s5:
            if st.button(suggestions[4][0], use_container_width=True, on_click=set_query, args=(suggestions[4][1],)):
                pass
        with col_s6:
            if st.button(suggestions[5][0], use_container_width=True, on_click=set_query, args=(suggestions[5][1],)):
                pass

        st.markdown("<div style='height:15px;'></div>", unsafe_allow_html=True)

        # Chat display container
        chat_container = st.container()
        
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(f"""
                    <div style="display: flex; justify-content: flex-end; margin-bottom: 10px;">
                        <div style="background-color: #2a5298; color: white; padding: 10px 15px; border-radius: 15px 15px 0px 15px; max-width: 75%; box-shadow: 0 2px 5px rgba(0,0,0,0.05); font-size:0.95rem;">
                            <b>You:</b><br/>{message["content"]}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="display: flex; justify-content: flex-start; margin-bottom: 10px;">
                        <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-left: 4px solid #11998e; color: var(--text-color, #212529); padding: 10px 15px; border-radius: 15px 15px 15px 0px; max-width: 75%; box-shadow: 0 2px 5px rgba(0,0,0,0.02); font-size:0.95rem;">
                            <b>🤖 Copilot:</b><br/>{message["content"].replace('\n', '<br/>')}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        user_input = st.chat_input("Ask about campaign ROAS, platform comparisons, pausing budgets...")
        
        query_to_run = ""
        if st.session_state.copilot_query:
            query_to_run = st.session_state.copilot_query
            st.session_state.copilot_query = "" # Reset
        elif user_input:
            query_to_run = user_input
            
        if query_to_run:
            st.session_state.chat_history.append({"role": "user", "content": query_to_run})
            
            with st.spinner("Analyzing campaign models..."):
                response = process_copilot_query(filtered_df, query_to_run, st.session_state.chat_history[:-1])
                
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

        # Clear history button
        if st.session_state.chat_history:
            st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
            if st.button("🧹 Clear Conversation Memory", key="clear_chat_history"):
                st.session_state.chat_history = []
                st.rerun()
