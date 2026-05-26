import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from groq_utils import connect_groq, extract_text, analyze_data, extract_core, validate_correctness, enhance_text, transform_text
import schemas

# Page Config
st.set_page_config(page_title="TextLens AI", page_icon="🔍", layout="wide")

def create_radar_chart(tone_scores):
    df = pd.DataFrame(dict(
        r=list(tone_scores.values()),
        theta=list(tone_scores.keys())))
    fig = px.line_polar(df, r='r', theta='theta', line_close=True)
    fig.update_traces(fill='toself')
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
    return fig

def create_gauge_chart(score, title):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        title = {'text': title},
        gauge = {'axis': {'range': [0, 100]},
                 'bar': {'color': "#1f77b4"},
                 'steps' : [
                     {'range': [0, 50], 'color': "lightgray"},
                     {'range': [50, 80], 'color': "gray"},
                     {'range': [80, 100], 'color': "lightblue"}]}
    ))
    fig.update_layout(height=300)
    return fig

def create_horizontal_bar(scores, title):
    df = pd.DataFrame(dict(
        Demographic=list(scores.keys()),
        Fit=list(scores.values())
    ))
    fig = px.bar(df, x='Fit', y='Demographic', orientation='h', title=title, range_x=[0, 100])
    return fig

def create_stacked_bar(risk_counts):
    df = pd.DataFrame([risk_counts])
    df.columns = ["Supported", "Uncertain", "Likely False"]
    fig = px.bar(df, barmode="stack", title="Factual Correctness Breakdown", orientation='h')
    return fig

def main():
    st.title("🔍 TextLens AI")
    st.markdown("### Deep Document Analysis & Factual Validation")
    
    # Sidebar - API Key and Settings
    with st.sidebar:
        st.header("Settings")
        api_key = st.text_input("Enter Groq API Key", type="password")
        if not api_key:
            st.info("Please enter your Groq API key to continue.")
            st.stop()
        
        # Connect to Groq
        client = connect_groq(api_key)
        if not client:
            st.error("Failed to connect to Groq. Please check your API key.")
            st.stop()
        else:
            st.success("Groq Connected!")
            
    # Main UI - File Upload
    uploaded_file = st.file_uploader("Upload a text file (.txt)", type=["txt"])
    
    if uploaded_file:
        text_content = extract_text(uploaded_file)
        
        if st.button("Analyze Document"):
            with st.spinner("Analyzing document..."):
                # Run analyses
                st.session_state['analysis'] = analyze_data(client, text_content)
                st.session_state['extraction'] = extract_core(client, text_content)
                st.session_state['validation'] = validate_correctness(client, text_content)
                st.session_state['enhancement'] = enhance_text(client, text_content)
                st.session_state['transformation'] = transform_text(client, text_content)
                st.session_state['analyzed'] = True

    # Display Results if Analyzed
    if st.session_state.get('analyzed'):
        analysis = st.session_state['analysis']
        extraction = st.session_state['extraction']
        validation = st.session_state['validation']
        enhancement = st.session_state['enhancement']
        transformation = st.session_state['transformation']
        
        tab1, tab2, tab3, tab4 = st.tabs(["Overview & Tone", "Core Extraction", "Validation & Risk", "Enhance & Transform"])
        
        with tab1:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.subheader("Topic Classification")
                st.write(f"**Main:** {analysis.topic_classification.main_category}")
                st.write(f"**Sub:** {analysis.topic_classification.subcategory}")
                st.progress(analysis.topic_classification.confidence_score)
                
                st.subheader("Summary")
                st.write(analysis.summary.short_summary)
                with st.expander("Show detailed summary"):
                    st.write(analysis.summary.detailed_summary)
            
            with col2:
                st.plotly_chart(create_gauge_chart(analysis.quality_metrics.overall_quality_score, "Overall Quality"), use_container_width=True)

            col3, col4 = st.columns([1, 1])
            with col3:
                st.subheader("Tone Analysis")
                st.plotly_chart(create_radar_chart(analysis.tone_analysis.tone_scores), use_container_width=True)
            with col4:
                st.subheader("Audience Fit")
                st.plotly_chart(create_horizontal_bar(analysis.audience_fit.fit_scores, "Demographic Fit Score"), use_container_width=True)
            
        with tab2:
            st.subheader("Key Points")
            for point in extraction.key_points:
                st.markdown(f"- {point}")
            
            col_e1, col_e2 = st.columns(2)
            with col_e1:
                st.subheader("Entities Found")
                st.write("**People:**", ", ".join(extraction.entities.people))
                st.write("**Organizations:**", ", ".join(extraction.entities.organizations))
                st.write("**Locations:**", ", ".join(extraction.entities.locations))
            
            with col_e2:
                st.subheader("Action Items")
                for item in extraction.action_items:
                    st.markdown(f"✅ {item}")

            st.subheader("Data Points & Claims")
            df_data = pd.DataFrame([d.dict() for d in extraction.data_points])
            if not df_data.empty:
                st.table(df_data)

            st.subheader("Questions Raised")
            for q in extraction.unanswered_questions:
                st.info(q)
            
        with tab3:
            col_v1, col_v2 = st.columns([1, 2])
            with col_v1:
                st.metric("Factual Risk Level", validation.factual_risk.overall_risk_level)
                risk_counts = {
                    "Supported": validation.factual_risk.supported_claims_count,
                    "Uncertain": validation.factual_risk.uncertain_claims_count,
                    "Likely False": validation.factual_risk.likely_false_claims_count
                }
                st.plotly_chart(create_stacked_bar(list(risk_counts.values())), use_container_width=True)
            
            with col_v2:
                st.subheader("Risk Breakdown")
                for risk in validation.risk_breakdown:
                    with st.expander(f"{risk.severity} Severity: {risk.risk_type}"):
                        st.write(f"**Claim:** {risk.claim}")
                        st.write(f"**Explanation:** {risk.explanation}")
            
            st.divider()
            col_v3, col_v4 = st.columns(2)
            with col_v3:
                st.subheader("Bias Detection")
                st.write(f"**Level:** {validation.bias_detection.overall_bias_level}")
                st.write(f"**Types:** {', '.join(validation.bias_detection.bias_types_present)}")
                st.info(validation.bias_detection.explanation)
            
            with col_v4:
                st.subheader("Warnings & Contradictions")
                if validation.internal_contradictions:
                    st.error("Internal Contradictions Found!")
                    for c in validation.internal_contradictions:
                        st.write(f"⚠️ {c}")
                if validation.sensitive_content_warnings:
                    st.warning("Sensitive Content Warnings")
                    for w in validation.sensitive_content_warnings:
                        st.write(f"🚩 {w}")

if __name__ == "__main__":
    main()
