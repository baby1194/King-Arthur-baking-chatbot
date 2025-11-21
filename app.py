"""
Streamlit Frontend for King Arthur Baking Product Chatbot
"""

import streamlit as st
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from src.agent import ProductAgent
    from loguru import logger
    from config.settings import settings
except ImportError as e:
    import sys
    from pathlib import Path
    # Add current directory to path for Hugging Face Spaces
    sys.path.insert(0, str(Path(__file__).parent))
    from src.agent import ProductAgent
    from loguru import logger
    from config.settings import settings


# Page configuration
st.set_page_config(
    page_title="King Arthur Baking Chatbot",
    page_icon="🍰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "agent" not in st.session_state:
    st.session_state.agent = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "reasoning_steps" not in st.session_state:
    st.session_state.reasoning_steps = []
if "sources" not in st.session_state:
    st.session_state.sources = []


def initialize_agent():
    """Initialize the agent if not already done"""
    if st.session_state.agent is None:
        try:
            with st.spinner("Initializing AI agent..."):
                st.session_state.agent = ProductAgent()
            return True
        except Exception as e:
            st.error(f"Failed to initialize agent: {str(e)}")
            st.info("Please check your OpenAI API key in the .env file")
            return False
    return True


def display_product_card(product: Dict[str, Any]):
    """Display a product in a card format"""
    with st.container():
        st.markdown(f"### {product.get('name', 'Unknown Product')}")
        col1, col2 = st.columns([3, 1])
        with col1:
            if product.get('price'):
                st.markdown(f"**Price:** {product.get('price')}")
            if product.get('sku'):
                st.markdown(f"**SKU:** {product.get('sku')}")
        with col2:
            if product.get('link'):
                st.markdown(f"[View Product →]({product.get('link')})")
        st.divider()


def display_graph_visualization():
    """Display agent graph structure"""
    st.subheader("Agent Graph Structure")
    
    if st.session_state.agent:
        try:
            graph = st.session_state.agent.get_graph()
            nodes = list(graph.nodes.keys())
            edges = list(graph.edges)
            
            # Display nodes
            st.markdown("**Nodes:**")
            for node in nodes:
                st.markdown(f"- `{node}`")
            
            # Display edges
            st.markdown("**Edges:**")
            for edge in edges:
                if edge[0] != "__start__" and edge[1] != "__end__":
                    st.markdown(f"- `{edge[0]}` → `{edge[1]}`")
            
            # Try to visualize
            if st.button("Generate Graph Image"):
                try:
                    output_path = st.session_state.agent.visualize_graph("agent_graph.png")
                    if output_path:
                        st.success(f"Graph saved to {output_path}")
                        st.image(output_path)
                except Exception as e:
                    st.warning(f"Could not generate graph image: {e}")
        except Exception as e:
            st.warning(f"Could not display graph: {e}")


def main():
    """Main Streamlit app"""
    
    # Title and header
    st.title("🍰 King Arthur Baking Product Chatbot")
    st.markdown("Ask me anything about our baking mixes! I can help you find products, compare options, and make recommendations.")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Agent initialization
        if st.button("Initialize Agent", type="primary"):
            if initialize_agent():
                st.success("Agent initialized successfully!")
        
        st.divider()
        
        # Display graph
        if st.checkbox("Show Agent Graph"):
            display_graph_visualization()
        
        st.divider()
        
        # Clear chat
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.session_state.reasoning_steps = []
            st.session_state.sources = []
            st.rerun()
        
        st.divider()
        
        # Info
        st.markdown("### ℹ️ About")
        st.markdown("""
        This chatbot uses:
        - **LangGraph** for advanced reasoning
        - **RAG** for product retrieval
        - **GPT-4o** for intelligent responses
        """)
        
        st.markdown(f"**Products in database:** {165}")
    
    # Initialize agent on first load
    if not initialize_agent():
        st.stop()
    
    # Main chat interface
    st.header("💬 Chat")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show sources if available
            if message["role"] == "assistant" and message.get("sources"):
                with st.expander("📦 Product Lists"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**{i}. {source.get('name', 'Unknown')}**")
                        st.markdown(f"   - SKU: {source.get('sku', 'N/A')}")
                        st.markdown(f"   - Price: {source.get('price', 'N/A')}")
                        if source.get('link'):
                            st.markdown(f"   - [View Product]({source.get('link')})")
            
            # # Show reasoning steps if available
            # if message["role"] == "assistant" and message.get("reasoning_steps"):
            #     with st.expander("🧠 Reasoning Steps"):
            #         for i, step in enumerate(message["reasoning_steps"], 1):
            #             st.markdown(f"{i}. {step}")
    
    # Chat input
    if prompt := st.chat_input("Ask about our baking mixes..."):
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    result = st.session_state.agent.query(prompt)
                    
                    # Display answer
                    st.markdown(result["answer"])
                    
                    # Store in session
                    assistant_message = {
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": result.get("sources", []),
                        "reasoning_steps": result.get("reasoning_steps", [])
                    }
                    st.session_state.messages.append(assistant_message)
                    
                    # Display sources
                    if result.get("sources"):
                        with st.expander("📦 Product Lists"):
                            for i, source in enumerate(result["sources"], 1):
                                st.markdown(f"**{i}. {source.get('name', 'Unknown')}**")
                                col1, col2 = st.columns([2, 1])
                                with col1:
                                    st.markdown(f"   - SKU: {source.get('sku', 'N/A')}")
                                    st.markdown(f"   - Price: {source.get('price', 'N/A')}")
                                with col2:
                                    if source.get('link'):
                                        st.markdown(f"[View →]({source.get('link')})")
                    
                    # # Display reasoning steps
                    # if result.get("reasoning_steps"):
                    #     with st.expander("🧠 Agent Reasoning Steps"):
                    #         for i, step in enumerate(result["reasoning_steps"], 1):
                    #             st.markdown(f"{i}. {step}")
                    
                except Exception as e:
                    error_msg = f"I apologize, but I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })


if __name__ == "__main__":
    main()

