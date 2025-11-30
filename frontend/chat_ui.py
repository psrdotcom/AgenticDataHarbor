"""Streamlit chatbot UI for DBMigration."""

import streamlit as st
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.nlp import NaturalLanguagePlanner
from src.agents import AgentRouter
from src.migration import DatabaseConnector


# Page configuration
st.set_page_config(
    page_title="DBMigration - Oracle to PostgreSQL",
    page_icon="🔄",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #6c757d;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .plan-card {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .task-item {
        background: white;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.25rem;
        border: 1px solid #e9ecef;
    }
    .success-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .error-box {
        background: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_plan" not in st.session_state:
    st.session_state.current_plan = None
if "planner" not in st.session_state:
    try:
        st.session_state.planner = NaturalLanguagePlanner()
    except Exception as e:
        st.error(f"Failed to initialize planner: {str(e)}")
        st.stop()

# Header
st.markdown('<h1 class="main-header">🔄 DBMigration</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Intelligent Oracle to PostgreSQL Migration System</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("Database Connections")
    oracle_status = st.empty()
    postgres_status = st.empty()
    
    # Check connection status (simplified)
    oracle_status.info("🟡 Oracle: Not connected")
    postgres_status.info("🟡 PostgreSQL: Not connected")
    
    st.divider()
    
    st.subheader("Quick Actions")
    if st.button("🔄 New Migration"):
        st.session_state.messages = []
        st.session_state.current_plan = None
        st.rerun()
    
    if st.button("📊 View History"):
        st.info("History feature coming soon!")
    
    st.divider()
    
    st.subheader("About")
    st.markdown("""
    **DBMigration** uses multi-agent AI to intelligently migrate databases from Oracle to PostgreSQL.
    
    **Features:**
    - 🤖 AI-powered migration planning
    - 📋 Schema conversion
    - 📦 Batch data migration
    - ✅ Automated validation
    - 🔍 SQL query conversion
    """)

# Main chat interface
st.header("💬 Chat Interface")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Describe your migration task..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate plan
    with st.chat_message("assistant"):
        with st.spinner("🤔 Analyzing your request..."):
            try:
                plan = st.session_state.planner.create_plan(prompt)
                st.session_state.current_plan = plan
                
                # Display plan
                st.markdown("### 📋 Migration Plan")
                
                st.markdown(f"**Intent:** {plan.intent}")
                
                if plan.estimated_duration:
                    st.markdown(f"**Estimated Duration:** {plan.estimated_duration}")
                
                st.markdown("**Tasks:**")
                for i, task in enumerate(plan.tasks, 1):
                    st.markdown(f"""
                    <div class="task-item">
                        <strong>{i}. {task.description}</strong><br>
                        <small>Agent: {task.agent} | Action: {task.action}</small>
                    </div>
                    """, unsafe_allow_html=True)
                
                if plan.notes:
                    st.info(f"📝 **Note:** {plan.notes}")
                
                # CLI equivalent
                cli_command = st.session_state.planner.plan_to_cli_command(plan)
                st.code(cli_command, language="bash")
                
                # Approval buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Approve & Run", type="primary", use_container_width=True):
                        st.session_state.execute_plan = True
                        st.rerun()
                with col2:
                    if st.button("❌ Cancel", use_container_width=True):
                        st.session_state.current_plan = None
                        st.rerun()
                
                response = f"I've created a migration plan with {len(plan.tasks)} tasks. Please review and approve to proceed."
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"Error creating plan: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Execute plan if approved
if st.session_state.get("execute_plan", False):
    st.session_state.execute_plan = False
    
    with st.chat_message("assistant"):
        st.markdown("### 🚀 Executing Migration Plan")
        
        try:
            # Initialize router (without DB connector for demo)
            router = AgentRouter(db_connector=None)
            
            # Execute plan
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            plan = st.session_state.current_plan
            results = []
            
            for i, task in enumerate(plan.tasks):
                status_text.text(f"Executing task {i+1}/{len(plan.tasks)}: {task.description}")
                
                # Convert task to dict
                task_dict = {
                    "agent": task.agent,
                    "action": task.action,
                    **task.parameters
                }
                
                # Execute (in demo mode, this will show errors due to no DB connection)
                result = router.process_task(task_dict)
                results.append(result)
                
                progress_bar.progress((i + 1) / len(plan.tasks))
            
            status_text.empty()
            progress_bar.empty()
            
            # Display results
            st.markdown("### 📊 Execution Results")
            
            successful = sum(1 for r in results if r.get("status") == "success")
            failed = sum(1 for r in results if r.get("status") == "error")
            
            if failed == 0:
                st.markdown(f"""
                <div class="success-box">
                    ✅ <strong>All tasks completed successfully!</strong><br>
                    {successful}/{len(plan.tasks)} tasks executed
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="error-box">
                    ⚠️ <strong>Some tasks failed</strong><br>
                    Successful: {successful} | Failed: {failed}
                </div>
                """, unsafe_allow_html=True)
            
            # Detailed results
            with st.expander("📝 Detailed Results"):
                for i, (task, result) in enumerate(zip(plan.tasks, results), 1):
                    st.markdown(f"**Task {i}: {task.description}**")
                    st.json(result)
            
            response = f"Execution complete. {successful}/{len(plan.tasks)} tasks successful."
            st.session_state.messages.append({"role": "assistant", "content": response})
            
        except Exception as e:
            error_msg = f"Error executing plan: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #6c757d; padding: 1rem;">
    <small>DBMigration v1.0.0 | Powered by Google Gemini & Vertex AI</small>
</div>
""", unsafe_allow_html=True)
