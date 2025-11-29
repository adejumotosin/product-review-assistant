"""
Main Streamlit Application - Full Featured
"""

import streamlit as st
import logging
import time
from datetime import datetime

from config import AppConfig
from services.review_service import EnhancedProductReviewService
from models.review import EnhancedProductReview
from utils.exceptions import SearchError, AIGenerationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Main application entry point"""
    
    st.set_page_config(
        page_title="AI Product Review Assistant",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
        .sentiment-positive { color: #4CAF50; font-weight: bold; }
        .sentiment-negative { color: #F44336; font-weight: bold; }
        .sentiment-neutral { color: #FFC107; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "current_product" not in st.session_state:
        st.session_state.current_product = None
    if "review_data" not in st.session_state:
        st.session_state.review_data = None
    if "chat_mode" not in st.session_state:
        st.session_state.chat_mode = False
    if "search_history" not in st.session_state:
        st.session_state.search_history = []
    
    # Get API key
    try:
        groq_api_key = st.secrets["GROQ_API_KEY"]
    except:
        st.error("❌ Groq API key not found")
        st.info("Add GROQ_API_KEY to .streamlit/secrets.toml")
        st.stop()
    
    # Initialize service
    try:
        config = AppConfig()
        service = EnhancedProductReviewService(groq_api_key, config)
    except Exception as e:
        st.error(f"❌ Service initialization failed: {e}")
        st.stop()
    
    # Sidebar
    render_sidebar(service)
    
    # Main content
    if not st.session_state.chat_mode:
        render_search_mode(service)
    else:
        render_chat_mode(service)


def render_sidebar(service):
    """Render sidebar"""
    with st.sidebar:
        st.title("🤖 Product Review Chat")
        st.markdown("---")
        
        if st.session_state.current_product:
            st.success(f"**Current Product:**\n{st.session_state.current_product}")
            
            if st.session_state.review_data:
                review = st.session_state.review_data
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Rating", review.predicted_rating)
                with col2:
                    if hasattr(review, 'sentiment_analysis') and review.sentiment_analysis:
                        st.markdown(f"<div style='text-align: center; font-size: 2rem;'>{review.sentiment_analysis.sentiment_emoji}</div>", 
                                  unsafe_allow_html=True)
                    else:
                        st.metric("Sources", len(review.sources) if review.sources else 0)
                
                # Sentiment display
                if hasattr(review, 'sentiment_analysis') and review.sentiment_analysis:
                    sentiment = review.sentiment_analysis
                    st.markdown(f"**Sentiment:** {sentiment.overall_sentiment}")
                    st.progress((sentiment.compound_score + 1) / 2)
                    st.caption(f"Score: {sentiment.compound_score:+.2f}")
                
                st.metric("Pros", len(review.pros))
                st.metric("Cons", len(review.cons))
            
            st.markdown("---")
            if st.button("🔄 Review Different Product", use_container_width=True):
                st.session_state.messages = []
                st.session_state.current_product = None
                st.session_state.review_data = None
                st.session_state.chat_mode = False
                st.rerun()
        else:
            st.info("👈 Enter a product name to start")
        
        # Search history
        if st.session_state.search_history:
            st.markdown("---")
            with st.expander("📜 Recent Searches"):
                for item in st.session_state.search_history[-5:]:
                    st.caption(f"• {item}")
        
        st.markdown("---")
        with st.expander("💡 How to Use"):
            st.markdown("""
            **Getting Started:**
            1. Enter a product name
            2. Choose Web Search or AI Knowledge
            3. Get instant AI-powered review
            4. View sentiment analysis
            5. Ask follow-up questions
            
            **Features:**
            - 🌐 Real-time web search
            - 🎭 Sentiment analysis
            - 💬 Interactive chat
            - 📊 Detailed reviews
            """)
        
        st.markdown("---")
        st.caption("🆓 100% Free • No API costs")
        st.caption("🌐 Web Search: DuckDuckGo")
        st.caption("🤖 AI: Groq Llama 3.3 70B")
        st.caption("🎭 Sentiment: VADER + TextBlob")


def render_search_mode(service):
    """Render search interface"""
    st.title("🤖 AI Product Review Assistant")
    st.markdown("### Get expert reviews with real-time web data and sentiment analysis")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        product_input = st.text_input(
            "Enter Product Name",
            placeholder="e.g., iPhone 15 Pro, Sony WH-1000XM5, MacBook Pro M3",
            label_visibility="collapsed"
        )
    
    use_web = st.radio(
        "Data Source:",
        ["🌐 Web Search (Real-time data)", "🤖 AI Knowledge (Fast)"],
        horizontal=True
    ).startswith("🌐")
    
    with col2:
        search_button = st.button("🔍 Analyze", use_container_width=True, type="primary")
    
    # Examples
    st.markdown("**Popular Products:**")
    ex_cols = st.columns(4)
    examples = ["iPhone 15 Pro", "Sony WH-1000XM5", "MacBook Pro M3", "Nintendo Switch"]
    
    for idx, example in enumerate(examples):
        with ex_cols[idx]:
            if st.button(example, use_container_width=True, key=f"ex_{idx}"):
                product_input = example
                search_button = True
    
    if use_web:
        st.info("✨ **Web Search Mode:** Searches DuckDuckGo, scrapes product pages, and generates comprehensive AI review with sentiment analysis. Takes 15-30 seconds.")
    else:
        st.info("⚡ **AI Knowledge Mode:** Fast AI-generated review based on training data. Instant results but may not reflect current pricing/specs.")
    
    # Process search
    if search_button and product_input:
        process_search(service, product_input, use_web)


def process_search(service, product_name, use_web_search):
    """Process product search with full features"""
    progress = st.progress(0)
    status = st.empty()
    
    try:
        status.text("🔍 Searching web...")
        progress.progress(20)
        time.sleep(0.3)
        
        if use_web_search:
            status.text("📄 Scraping product pages...")
            progress.progress(40)
            time.sleep(0.3)
            
            status.text("🤖 Generating AI review...")
            progress.progress(60)
            time.sleep(0.3)
            
            status.text("🎭 Analyzing sentiment...")
            progress.progress(80)
        else:
            status.text("🤖 Generating review...")
            progress.progress(50)
        
        # Generate review
        review = service.generate_review(product_name, use_web_search)
        
        progress.progress(100)
        status.text("✅ Complete!")
        time.sleep(0.5)
        
        progress.empty()
        status.empty()
        
        # Store in session
        st.session_state.current_product = product_name
        st.session_state.review_data = review
        st.session_state.chat_mode = True
        
        # Add to history
        if product_name not in st.session_state.search_history:
            st.session_state.search_history.append(product_name)
        
        # Create initial message with sentiment
        sentiment_text = ""
        if hasattr(review, 'sentiment_analysis') and review.sentiment_analysis:
            sentiment = review.sentiment_analysis
            sentiment_text = f"\n\n**Sentiment:** {sentiment.overall_sentiment} {sentiment.sentiment_emoji} (Score: {sentiment.compound_score:+.2f})"
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"I've analyzed **{review.product_name}**!\n\n"
                      f"**Rating:** {review.predicted_rating}\n"
                      f"**Price:** {review.price_info}\n"
                      f"**Specs:** {review.specifications_inferred[:200]}...\n\n"
                      f"**Top Pros:** {', '.join(review.pros[:3])}\n"
                      f"**Top Cons:** {', '.join(review.cons[:3])}"
                      f"{sentiment_text}\n\n"
                      f"**Data Source:** {review.data_source_type.replace('_', ' ').title()}\n\n"
                      f"Ask me anything about this product!",
            "timestamp": datetime.now().strftime("%I:%M %p")
        })
        
        st.rerun()
        
    except SearchError as e:
        progress.empty()
        status.empty()
        st.error(f"❌ Search Error: {e}")
        if use_web_search:
            if st.button("🤖 Try AI Knowledge Mode"):
                process_search(service, product_name, False)
    
    except Exception as e:
        progress.empty()
        status.empty()
        st.error(f"❌ Error: {e}")
        logger.error(f"Error: {e}", exc_info=True)


def render_chat_mode(service):
    """Render chat interface with review"""
    st.title(f"💬 Chat: {st.session_state.current_product}")
    
    # Display full review
    with st.expander("📊 View Full Review & Sentiment Analysis", expanded=False):
        if st.session_state.review_data:
            review = st.session_state.review_data
            
            # Header
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"### ⭐ {review.predicted_rating}")
            with col2:
                st.markdown(f"### 💰 {review.price_info}")
            with col3:
                if review.data_source_type == 'free_web_search':
                    st.success(f"🌐 {len(review.sources)} sources")
                else:
                    st.info("🤖 AI Knowledge")
            
            # Sentiment Analysis
            if hasattr(review, 'sentiment_analysis') and review.sentiment_analysis:
                st.markdown("---")
                sentiment = review.sentiment_analysis
                
                st.markdown("### 🎭 Sentiment Analysis")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Overall", sentiment.overall_sentiment)
                with col2:
                    st.metric("Score", f"{sentiment.compound_score:+.2f}")
                with col3:
                    st.metric("Confidence", f"{sentiment.sentiment_confidence:.0%}")
                with col4:
                    st.metric("Tone", sentiment.emotional_tone)
                
                # Sentiment bars
                st.markdown("**Sentiment Breakdown:**")
                col_pos, col_neu, col_neg = st.columns(3)
                with col_pos:
                    st.progress(sentiment.positive_ratio, text=f"Positive: {sentiment.positive_ratio:.0%}")
                with col_neu:
                    st.progress(sentiment.neutral_ratio, text=f"Neutral: {sentiment.neutral_ratio:.0%}")
                with col_neg:
                    st.progress(sentiment.negative_ratio, text=f"Negative: {sentiment.negative_ratio:.0%}")
            
            st.markdown("---")
            
            # Specs
            st.markdown("### 🔧 Specifications")
            st.info(review.specifications_inferred)
            
            st.markdown("---")
            
            # Pros and Cons
            col_pros, col_cons = st.columns(2)
            
            with col_pros:
                st.markdown("### 🟢 Strengths")
                for i, pro in enumerate(review.pros, 1):
                    st.markdown(f"**{i}.** {pro}")
            
            with col_cons:
                st.markdown("### 🔴 Weaknesses")
                for i, con in enumerate(review.cons, 1):
                    st.markdown(f"**{i}.** {con}")
            
            st.markdown("---")
            
            # Verdict
            st.markdown("### ✅ Final Verdict")
            st.write(review.verdict)
            
            # Sources
            if review.sources and review.data_source_type == 'free_web_search':
                st.markdown("---")
                with st.expander("📚 Sources Used"):
                    for i, source in enumerate(review.sources, 1):
                        st.markdown(f"{i}. [{source}]({source})")
    
    st.markdown("---")
    
    # Chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about this product..."):
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().strftime("%I:%M %p")
        })
        
        response = f"Great question about {st.session_state.current_product}! "
        response += "Based on the review, I can help you understand the features, compare with alternatives, or discuss specific use cases. "
        response += "What would you like to know more about?"
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().strftime("%I:%M %p")
        })
        
        st.rerun()


if __name__ == "__main__":
    main()