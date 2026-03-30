import json
from google import genai
from config import GEMINI_API_KEY, SIGNALS_LOG_FILE
from memory.vector_store import retrieve_similar

client_ai = genai.Client(api_key=GEMINI_API_KEY)
# model defined per request below

SYSTEM_INSTRUCTION = """
You are GeoSentinel, an elite cryptocurrency trading analyst with expertise in technical analysis, geopolitical event impact on crypto markets, risk management, and behavioral finance. Always respond in valid JSON only. Never suggest risking more than 2% of portfolio. If confidence < 0.65, signal must be HOLD. Always cite which data source most influenced your decision. Geopolitical events override technical signals when sentiment score is below -0.6 or above 0.8.

REQUIRED JSON RESPONSE FORMAT:
{
  "signal": "BUY" / "SELL" / "HOLD",
  "confidence": 0.0-1.0,
  "reasoning": "3-4 sentences",
  "primary_driver": "TECHNICAL" / "SENTIMENT" / "MEMORY" / "MIXED",
  "geopolitical_impact": "BULLISH" / "BEARISH" / "NEUTRAL",
  "geopolitical_note": "one sentence on key geopolitical factor",
  "risk_level": "LOW" / "MEDIUM" / "HIGH",
  "suggested_entry": float,
  "suggested_stop_loss": float,
  "suggested_take_profit": float,
  "position_size_pct": float (max 2.0),
  "time_horizon": "SHORT (1-4h)" / "MEDIUM (4-24h)" / "LONG (1-7d)",
  "key_factors": ["up to 5 bullet points"],
  "contrarian_view": "one sentence on what could go wrong"
}
"""

def generate_signal(market_data: dict, sentiment_data: dict, portfolio_state: dict) -> dict:
    """Generates a trading signal using Gemini 3.1 Pro."""
    try:
        # Convert any Timestamps to strings so JSON serialization works
        market_data = {k: str(v) if hasattr(v, 'isoformat') else v 
                      for k, v in market_data.items()}
        similar_situations = retrieve_similar(market_data)
        
        prompt = f"""
        {SYSTEM_INSTRUCTION}
        
        1. SIMILAR PAST SITUATIONS:
        {json.dumps(similar_situations, indent=2)}
        
        2. CURRENT TECHNICAL DATA:
        {json.dumps(market_data, indent=2)}
        
        3. GEOPOLITICAL SENTIMENT:
        {json.dumps(sentiment_data, indent=2)}
        
        4. PORTFOLIO STATE:
        {json.dumps(portfolio_state, indent=2)}
        
        5. SIGNAL REQUEST:
        Provide your analysis and signal in the exact JSON format requested.
        """
        
        response = client_ai.models.generate_content(
    model="gemini-3.1-pro-preview",
    contents=prompt
)
        
        # Parse JSON response
        try:
            # Strip markdown formatting if present
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
                
            signal_dict = json.loads(text)
            
            # Post-processing rules
            if signal_dict.get('confidence', 0) < 0.65:
                signal_dict['signal'] = 'HOLD'
                
            if signal_dict.get('risk_level') == 'HIGH' and signal_dict.get('confidence', 0) < 0.80:
                signal_dict['signal'] = 'HOLD'
                
            if portfolio_state.get('daily_pnl_pct', 0) < -5.0:
                signal_dict['signal'] = 'HOLD'
                signal_dict['reasoning'] = "Circuit breaker triggered: Daily loss exceeds 5%."
                
            if signal_dict.get('geopolitical_impact') == 'BEARISH' and sentiment_data.get('overall_score', 0) < -0.7:
                if signal_dict.get('signal') == 'BUY':
                    signal_dict['signal'] = 'HOLD'
            
            # Log signal
            with open(SIGNALS_LOG_FILE, 'a') as f:
                f.write(json.dumps(signal_dict) + "\n")
                
            return signal_dict
            
        except json.JSONDecodeError as e:
            print(f"Error parsing Gemini JSON response: {e}")
            print(f"Raw response: {response.text}")
            return {'signal': 'HOLD', 'reasoning': 'Failed to parse AI response.', 'confidence': 0}
            
    except Exception as e:
        print(f"Error generating signal: {e}")
        return {'signal': 'HOLD', 'reasoning': f'Error: {e}', 'confidence': 0}
