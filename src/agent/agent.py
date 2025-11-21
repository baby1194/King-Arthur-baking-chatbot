"""
LangGraph Agent with advanced reasoning and knowledge retrieval
"""

from typing import TypedDict, List, Dict, Any, Literal, Annotated
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from loguru import logger
from config.settings import settings
from src.agent.rag import RAGSystem


class AgentState(TypedDict):
    """State for the agent graph"""
    messages: Annotated[List[BaseMessage], add_messages]
    query: str
    retrieved_products: List[Dict[str, Any]]
    context: str
    reasoning_steps: List[str]
    final_answer: str
    error: str


class ProductAgent:
    """Advanced LangGraph agent for product queries"""
    
    def __init__(self):
        """Initialize the agent"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment or .env file")
        
        # Initialize LLM for reasoning
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.7,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize RAG system
        self.rag = RAGSystem()
        
        # Build the graph
        self.graph = self._build_graph()
        
        # Compile the graph
        self.app = self.graph.compile()
        
        logger.info("Product agent initialized")
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph agent graph"""
        
        # Create graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self._analyze_query_node)
        workflow.add_node("retrieve", self._retrieve_node)
        workflow.add_node("reason", self._reason_node)
        workflow.add_node("generate_response", self._generate_response_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Set entry point
        workflow.set_entry_point("analyze_query")
        
        # Add edges
        workflow.add_edge("analyze_query", "retrieve")
        workflow.add_conditional_edges(
            "retrieve",
            self._should_reason,
            {
                "reason": "reason",
                "respond": "generate_response",
                "error": "handle_error"
            }
        )
        workflow.add_edge("reason", "generate_response")
        workflow.add_edge("generate_response", END)
        workflow.add_edge("handle_error", END)
        
        return workflow
    
    def _analyze_query_node(self, state: AgentState) -> AgentState:
        """Analyze the user query to understand intent"""
        logger.info("Node: analyze_query")
        
        try:
            query = state.get("query", "")
            if not query:
                # Extract query from last message
                messages = state.get("messages", [])
                if messages:
                    query = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
            
            # Simple query analysis (can be enhanced with LLM)
            reasoning_steps = state.get("reasoning_steps", [])
            reasoning_steps.append(f"Analyzing query: '{query}'")
            
            # Determine if query needs reasoning
            needs_reasoning = any(keyword in query.lower() for keyword in [
                "compare", "difference", "which is better", "recommend", "suggest",
                "best", "should i", "help me choose"
            ])
            
            reasoning_steps.append(f"Query needs reasoning: {needs_reasoning}")
            
            return {
                **state,
                "query": query,
                "reasoning_steps": reasoning_steps
            }
        except Exception as e:
            logger.error(f"Error in analyze_query_node: {e}")
            return {**state, "error": str(e)}
    
    def _retrieve_node(self, state: AgentState) -> AgentState:
        """Retrieve relevant products from the knowledge base"""
        logger.info("Node: retrieve")
        
        try:
            query = state.get("query", "")
            reasoning_steps = state.get("reasoning_steps", [])
            reasoning_steps.append(f"Retrieving products for: '{query}'")
            
            # Use RAG to retrieve products
            products = self.rag.retrieve_context(query, k=5)
            
            reasoning_steps.append(f"Retrieved {len(products)} products")
            
            # Format context
            context = self.rag.format_context(products)
            
            return {
                **state,
                "retrieved_products": products,
                "context": context,
                "reasoning_steps": reasoning_steps
            }
        except Exception as e:
            logger.error(f"Error in retrieve_node: {e}")
            return {**state, "error": str(e)}
    
    def _reason_node(self, state: AgentState) -> AgentState:
        """Advanced reasoning about retrieved products"""
        logger.info("Node: reason")
        
        try:
            query = state.get("query", "")
            context = state.get("context", "")
            reasoning_steps = state.get("reasoning_steps", [])
            
            reasoning_steps.append("Performing advanced reasoning...")
            
            # Create reasoning prompt
            reasoning_prompt = f"""You are analyzing product information to answer a user's question.

User Question: {query}

Available Products:
{context}

Analyze the products and provide your reasoning:
1. What are the key differences between the products?
2. Which products best match the user's needs?
3. What are the pros and cons of each option?
4. What would you recommend and why?

Provide a clear reasoning analysis:"""
            
            messages = [
                SystemMessage(content="You are a helpful product analysis assistant."),
                HumanMessage(content=reasoning_prompt)
            ]
            
            response = self.llm.invoke(messages)
            reasoning_analysis = response.content
            
            reasoning_steps.append("Reasoning complete")
            reasoning_steps.append(f"Analysis: {reasoning_analysis[:200]}...")
            
            return {
                **state,
                "reasoning_steps": reasoning_steps,
                "context": f"{context}\n\nReasoning Analysis:\n{reasoning_analysis}"
            }
        except Exception as e:
            logger.error(f"Error in reason_node: {e}")
            return {**state, "error": str(e)}
    
    def _generate_response_node(self, state: AgentState) -> AgentState:
        """Generate final response using existing context (no re-retrieval)"""
        logger.info("Node: generate_response")
        
        try:
            query = state.get("query", "")
            context = state.get("context", "")
            products = state.get("retrieved_products", [])
            reasoning_steps = state.get("reasoning_steps", [])
            
            reasoning_steps.append("Generating final response...")
            
            # Use existing context and products (no re-retrieval!)
            # This context may be enriched by the reason node if it ran
            result = self.rag.generate_answer_from_context(query, context, products)
            
            reasoning_steps.append("Response generated")
            
            # Add response to messages
            messages = state.get("messages", [])
            messages.append(AIMessage(content=result["answer"]))
            
            return {
                **state,
                "final_answer": result["answer"],
                "messages": messages,
                "reasoning_steps": reasoning_steps
            }
        except Exception as e:
            logger.error(f"Error in generate_response_node: {e}")
            return {**state, "error": str(e)}
    
    def _handle_error_node(self, state: AgentState) -> AgentState:
        """Handle errors gracefully"""
        logger.info("Node: handle_error")
        
        error = state.get("error", "Unknown error occurred")
        reasoning_steps = state.get("reasoning_steps", [])
        reasoning_steps.append(f"Error handled: {error}")
        
        error_message = f"I apologize, but I encountered an error: {error}. Please try rephrasing your question."
        
        messages = state.get("messages", [])
        messages.append(AIMessage(content=error_message))
        
        return {
            **state,
            "final_answer": error_message,
            "messages": messages,
            "reasoning_steps": reasoning_steps
        }
    
    def _should_reason(self, state: AgentState) -> Literal["reason", "respond", "error"]:
        """Determine if reasoning is needed"""
        if state.get("error"):
            return "error"
        
        query = state.get("query", "").lower()
        products = state.get("retrieved_products", [])
        
        if not products:
            return "error"
        
        # Check if query needs reasoning
        needs_reasoning = any(keyword in query for keyword in [
            "compare", "difference", "which is better", "recommend", "suggest",
            "best", "should i", "help me choose", "what's the difference"
        ])
        
        return "reason" if needs_reasoning else "respond"
    
    def query(self, question: str, conversation_history: List[BaseMessage] = None) -> Dict[str, Any]:
        """
        Process a query through the agent graph
        
        Args:
            question: User question
            conversation_history: Previous conversation messages
            
        Returns:
            Dictionary with answer, reasoning steps, and metadata
        """
        try:
            # Prepare initial state
            messages = conversation_history or []
            messages.append(HumanMessage(content=question))
            # print("messages: ", messages)
            print("____________________STEP 1")
            initial_state: AgentState = {
                "messages": messages,
                "query": question,
                "retrieved_products": [],
                "context": "",
                "reasoning_steps": [],
                "final_answer": "",
                "error": ""
            }
            
            # Run the graph
            final_state = self.app.invoke(initial_state)
            
            # Extract sources from already-retrieved products (no re-retrieval!)
            sources = []
            for item in final_state.get("retrieved_products", []):
                product = item.get('product')
                if product:
                    sources.append({
                        'name': product.get('name', ''),
                        'sku': product.get('sku', ''),
                        'price': product.get('price', ''),
                        'link': product.get('link', '')
                    })
            
            return {
                "answer": final_state.get("final_answer", ""),
                "reasoning_steps": final_state.get("reasoning_steps", []),
                "sources": sources,
                "retrieved_products": len(final_state.get("retrieved_products", [])),
                "messages": final_state.get("messages", []),
                "error": final_state.get("error", "")
            }
        except Exception as e:
            logger.error(f"Error in agent query: {e}")
            return {
                "answer": f"I apologize, but I encountered an error: {str(e)}",
                "reasoning_steps": [],
                "sources": [],
                "retrieved_products": 0,
                "messages": [],
                "error": str(e)
            }
    
    def get_graph(self):
        """Get the graph for visualization"""
        return self.graph
    
    def visualize_graph(self, output_path: str = "agent_graph.png"):
        """Visualize the agent graph"""
        try:
            # Get graph visualization (mermaid format)
            graph_image = self.app.get_graph().draw_mermaid_png()
            
            # Save to file
            with open(output_path, "wb") as f:
                f.write(graph_image)
            
            logger.info(f"Graph visualization saved to {output_path}")
            return output_path
        except ImportError as e:
            logger.warning(f"Visualization dependencies not available: {e}")
            logger.info("Graph structure:")
            logger.info(f"Nodes: {list(self.graph.nodes.keys())}")
            logger.info(f"Edges: {list(self.graph.edges)}")
            return None
        except Exception as e:
            logger.warning(f"Could not visualize graph: {e}")
            logger.info("Graph structure:")
            logger.info(f"Nodes: {list(self.graph.nodes.keys())}")
            logger.info(f"Edges: {list(self.graph.edges)}")
            return None

