import streamlit as st
import requests
from Backend.ollama_client import call_ollama
from Backend.metrics import build_run_stats
from Backend.prompt_lens_analysis import run_prompt_lens_analysis
from Backend.config import SYSTEM_PROMPT, DEFAULT_MODEL
from Backend.database import init_db, save_prompt_run

# =========================================================
# RENDER HELPERS
# =========================================================

def render_analysis(analysis, stats):
    st.subheader("PromptLensAI Analysis")
    
    st.metric("Prompt Quality Score", f"{analysis.get("prompt_quality_score", 0)}/10")
    
    prompt_eval = analysis.get("prompt_evaluation", {})
    
    st.markdown("### Prompt Breakdown")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    col1.metric("Clarity", f"{prompt_eval.get('clarity_score', 0)}/2") 
    col2.metric("Context", f"{prompt_eval.get('context_score', 0)}/2")
    col3.metric("Constraints", f"{prompt_eval.get('constraint_score', 0)}/2")
    col4.metric("Specificity", f"{prompt_eval.get('specificity_score', 0)}/2")
    col5.metric("Actionability", f"{prompt_eval.get('actionability_score', 0)}/2")
    
    st.markdown("### Diagnosis")
    st.markdown(analysis.get("diagnosis", "No diagnosis returned."))
    
    st.markdown("### Runtime Metrics")
    render_quick_metrics(stats)
    
    perf = analysis.get("performance_interpretation", {})
    
    st.markdown("### Performance Insights")
    st.markdown(perf.get("performance_insight", "No performance insight returned."))
    
    st.markdown("### Improvised Prompt")
    st.markdown(f"> {analysis.get('improved_prompt', 'No improved prompt available.')}")
    
    st.markdown("### Prompt Engineering Lesson")
    st.markdown(analysis.get("prompt_engineering_lesson", "No prompt engineering lesson available."))
                
def render_quick_metrics(stats):
    st.caption(
        f"Total Tokens: {stats.get('total_tokens', 0)} · "
        f"Latency: {stats.get('total_latency_seconds', 0):.2f}s · "
        f"Throughput: {stats.get('throughput', 0):.2f} tokens/s · "
        f"Context Usage: {stats.get('context_usage', 0):.2f}%"
        
    )
# =========================================================
# STREAMLIT CONFIG
# =========================================================

# ui code
st.set_page_config(
    page_title='PromptLens',
    page_icon="🔍", 
    layout='wide'
)

st.title('PromptLens')

st.caption(
    "Understand how your prompts affect "
    "LLM speed, tokens, and context growth."
)

# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "runs" not in st.session_state:
    st.session_state.runs = []

# initialize sqlite database
init_db()

# =========================================================
# RENDER CHAT HISTORY
# =========================================================

for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])
        
        if message['role'] == 'assistant':
            if 'analysis' in message and 'stats' in message:
                with st.expander("View promptlens analysis"):
                    render_analysis(message['analysis'], message['stats'])
        
        
# =========================================================
# USER INPUT
# =========================================================

prompt = st.chat_input('Enter your prompt here...')

if prompt:
    
    # =========================================
    # STORE USER MESSAGE
    # =========================================
    with st.chat_message("user"):
        st.markdown(prompt)
    
    st.session_state.messages.append({'role': 'user', 'content': prompt})
    
    try:
        # =========================================
        # MAIN LLM CALL
        # =========================================
        with st.spinner("Generating response..."):
            response_object = call_ollama(DEFAULT_MODEL, st.session_state.messages, timeout=120)
        
        data = response_object["data"]
        
        # Total Latency = Network Request Time + Prompt Eval Duration + Eval Duration + Network Response Time
        latency = response_object["latency"]
        
        ai_response = data["message"]["content"]
        
        # =========================================
        # METRICS
        # =========================================
        
        run_stats = build_run_stats(data, model=DEFAULT_MODEL, latency=latency)
        
        # =========================================
        # PROMPTLENS ANALYSIS
        # =========================================
        
        with st.spinner("Analyzing performance..."):
            performance_analysis = run_prompt_lens_analysis(user_prompt=prompt, ai_response=ai_response, run_stats=run_stats, system_prompt=SYSTEM_PROMPT)
        
        with st.chat_message("assistant"):
            st.markdown(ai_response)
            render_analysis(performance_analysis, run_stats)
            
        # =========================================
        # STORE ASSISTANT INTERACTION
        # =========================================
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_response,
            "stats": run_stats,
            "analysis": performance_analysis
        })
        st.session_state.runs.append(run_stats)
          
    except requests.exceptions.ConnectionError:
        st.error("Connection error: Unable to connect to the Ollama API. Please ensure the Ollama server is running and accessible.")   
    except requests.exceptions.Timeout:
        st.error("Timeout error: The request to the Ollama API timed out. Please try again later or check your network connection.")
    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response is not None else "unknown"
        reason = e.response.reason if e.response is not None else "unknown"
        st.error(f"Ollama returned HTTP {status_code}: {reason}")
        
        if e.response is not None:
            with st.expander("Ollama response body"):
                st.code(e.response.text)
    except Exception as e:
        st.error(f"Unexpected error: {e}")
    

