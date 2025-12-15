import React, { useState, useRef, useEffect } from 'react';
import './App.css';

function App() {
  const [query, setQuery] = useState('');
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [chatHistory, setChatHistory] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory]);

  const handleSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    
    const userMessage = { type: 'user', text: query };
    setChatHistory(prev => [...prev, userMessage]);

    try {
      const response = await fetch('http://localhost:5000/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });

      const data = await response.json();
      
      const botMessage = { 
        type: 'bot', 
        aiMessage: data.ai_message,
        recommendations: data.recommendations,
        contextDetected: data.context_detected
      };
      setChatHistory(prev => [...prev, botMessage]);
      setRecommendations(data.recommendations);
      setQuery('');
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = { 
        type: 'bot', 
        text: '😔 Oops! Something went wrong. Please try again.' 
      };
      setChatHistory(prev => [...prev, errorMessage]);
    }
    
    setLoading(false);
  };

  const handleSurprise = async () => {
    setLoading(true);
    
    const userMessage = { type: 'user', text: '🎲 Surprise me with something amazing!' };
    setChatHistory(prev => [...prev, userMessage]);

    try {
      const response = await fetch('http://localhost:5000/surprise');
      const data = await response.json();
      
      const botMessage = { 
        type: 'bot',
        aiMessage: data.ai_message,
        recommendations: data.recommendations,
        surprise: true
      };
      setChatHistory(prev => [...prev, botMessage]);
      setRecommendations(data.recommendations);
    } catch (error) {
      console.error('Error:', error);
    }
    
    setLoading(false);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSearch();
    }
  };

  const exampleQueries = [
    { text: "something spicy but not too expensive", icon: "🌶️" },
    { text: "comfort food after a rough day", icon: "🤗" },
    { text: "cheap and filling biryani", icon: "🍛" },
    { text: "good place for a date", icon: "💑" },
    { text: "light breakfast near campus", icon: "☕" },
    { text: "best parotta spot", icon: "🫓" }
  ];

  return (
    <div className="App">
      <div className="app-header">
        <div className="header-content">
          <h1>🍽️ SmartDine</h1>
          <p className="subtitle">Your AI-Powered Food Discovery Assistant</p>
          <p className="tagline">Discover the perfect meal in Coimbatore - just tell me what you're craving!</p>
        </div>
      </div>

      <div className="chat-container">
        <div className="chat-messages">
          {chatHistory.length === 0 ? (
            <div className="welcome-section">
              <div className="welcome-message">
                <div className="welcome-icon">🤖</div>
                <h2>Hey there! I'm your SmartDine AI assistant</h2>
                <p>I understand your cravings and find the perfect restaurants for you in Coimbatore.</p>
                <p className="feature-text">
                  💬 Just describe what you want naturally - "something cheesy but not too expensive" or 
                  "comfort food after a rough day"
                </p>
              </div>
              
              <div className="example-section">
                <h3>Try asking me:</h3>
                <div className="example-queries">
                  {exampleQueries.map((example, idx) => (
                    <div 
                      key={idx}
                      className="example-chip"
                      onClick={() => setQuery(example.text)}
                    >
                      <span className="chip-icon">{example.icon}</span>
                      <span className="chip-text">"{example.text}"</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="stats-section">
                <div className="stat-card">
                  <div className="stat-number">20+</div>
                  <div className="stat-label">Local Restaurants</div>
                </div>
                <div className="stat-card">
                  <div className="stat-number">AI</div>
                  <div className="stat-label">Smart Matching</div>
                </div>
                <div className="stat-card">
                  <div className="stat-number">24/7</div>
                  <div className="stat-label">Always Ready</div>
                </div>
              </div>
            </div>
          ) : (
            <>
              {chatHistory.map((message, idx) => (
                <div key={idx} className={`message ${message.type}`}>
                  {message.type === 'user' ? (
                    <div className="user-message">
                      <div className="message-avatar user-avatar">😊</div>
                      <div className="message-bubble user-bubble">
                        <p>{message.text}</p>
                      </div>
                    </div>
                  ) : message.recommendations ? (
                    <div className="bot-message">
                      <div className="message-avatar bot-avatar">🤖</div>
                      <div className="bot-content">
                        {message.aiMessage && (
                          <div className="ai-message-intro">
                            <p>{message.aiMessage}</p>
                          </div>
                        )}
                        
                        {message.contextDetected && (
                          <div className="context-badges">
                            {message.contextDetected.price && (
                              <span className="context-badge price-badge">
                                💰 {message.contextDetected.price}
                              </span>
                            )}
                            {message.contextDetected.cuisine && (
                              <span className="context-badge cuisine-badge">
                                🍴 {message.contextDetected.cuisine}
                              </span>
                            )}
                            {message.contextDetected.mood && message.contextDetected.mood.length > 0 && (
                              <span className="context-badge mood-badge">
                                ✨ {message.contextDetected.mood.join(', ')}
                              </span>
                            )}
                            {message.contextDetected.occasion && (
                              <span className="context-badge occasion-badge">
                                🎯 {message.contextDetected.occasion}
                              </span>
                            )}
                          </div>
                        )}
                        
                        <div className="recommendations-grid">
                          {message.recommendations.map((restaurant, rIdx) => (
                            <div key={restaurant.id} className="restaurant-card">
                              <div className="card-rank">#{rIdx + 1}</div>
                              <div className="card-header">
                                <h3>{restaurant.name}</h3>
                                <span className="rating">
                                  ⭐ {restaurant.rating}
                                </span>
                              </div>
                              <p className="cuisine-location">
                                <span className="cuisine-tag">{restaurant.cuisine}</span>
                                <span className="location-tag">📍 {restaurant.location}</span>
                              </p>
                              <div className="recommendation-box">
                                <div className="recommendation-icon">💡</div>
                                <p className="recommendation-text">{restaurant.recommendation}</p>
                              </div>
                              <div className="popular-dishes">
                                <strong>Must try:</strong> 
                                <div className="dishes-list">
                                  {restaurant.popular_dishes.map((dish, dIdx) => (
                                    <span key={dIdx} className="dish-tag">{dish}</span>
                                  ))}
                                </div>
                              </div>
                              <div className="card-footer">
                                <span className="price-tag">
                                  <span className="price-icon">💵</span>
                                  ₹{restaurant.avg_price}/person
                                </span>
                                <span className={`price-range ${restaurant.price_range}`}>
                                  {restaurant.price_range}
                                </span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="bot-message">
                      <div className="message-avatar bot-avatar">🤖</div>
                      <div className="message-bubble bot-bubble">
                        <p>{message.text}</p>
                      </div>
                    </div>
                  )}
                </div>
              ))}
              {loading && (
                <div className="message bot">
                  <div className="bot-message">
                    <div className="message-avatar bot-avatar">🤖</div>
                    <div className="message-bubble bot-bubble typing-bubble">
                      <div className="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                      </div>
                      <p className="typing-text">Analyzing your craving...</p>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        <div className="input-container">
          <button className="surprise-btn" onClick={handleSurprise} disabled={loading}>
            <span className="btn-icon">🎲</span>
            <span>Surprise Me</span>
          </button>
          <div className="input-wrapper">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Describe what you're craving... (e.g., 'something cheesy but not too expensive')"
              disabled={loading}
            />
            <button 
              className="send-btn" 
              onClick={handleSearch} 
              disabled={loading || !query.trim()}
            >
              {loading ? '⏳' : '🚀'}
            </button>
          </div>
        </div>
      </div>

      <div className="footer-info">
        <p>🤖 Powered by AI • 📍 Covering 20+ restaurants in Coimbatore • 💬 Natural language understanding</p>
      </div>
    </div>
  );
}

export default App;