def extract_context_summary(text: str) -> dict:
    """
    Simulates calling an LLM to extract Key Issue, Customer Emotion, and Required Action.
    """
    # Placeholder logic (In a real app, you would use openai.ChatCompletion.create or Groq API)
    text_lower = text.lower()
    
    emotion = "Neutral"
    if any(word in text_lower for word in ["angry", "frustrated", "upset", "pissed", "terrible", "worst", "mad", "unacceptable"]):
        emotion = "Frustrated / Angry"
    elif any(word in text_lower for word in ["confused", "help", "don't understand", "lost"]):
        emotion = "Confused / Anxious"
    elif any(word in text_lower for word in ["urgent", "asap", "immediately"]):
        emotion = "Urgent / Panicked"

    issue = "General inquiry"
    action = "Respond to customer"
    
    if "refund" in text_lower or "money back" in text_lower:
        issue = "Customer requesting a refund."
        action = "Verify refund eligibility according to policy."
    elif "sync" in text_lower or "app" in text_lower or "login" in text_lower:
        issue = "Technical issue with app/sync/login."
        action = "Provide troubleshooting steps or escalate."
    elif "missing" in text_lower or "stolen" in text_lower or "delivered" in text_lower or "package" in text_lower:
        issue = "Package missing or delivery issue."
        action = "Check tracking and advise on missing package procedure."
    elif "delay" in text_lower or "international" in text_lower:
        issue = "Shipping delay."
        action = "Check customs status and advise customer."

    return {
        "key_issue": issue,
        "customer_emotion": emotion,
        "required_action": action
    }

def generate_empathetic_response(policy_content: str, query: str) -> str:
    """
    Simulates generating a high-empathy response based on the retrieved policy and user query.
    """
    # Mocking LLM output
    policy_lower = policy_content.lower()
    if "refund" in policy_lower:
        return "I completely understand how frustrating it is when a product doesn't meet your expectations. Based on our policy, you are fully eligible for a refund. Let me process that for you right away."
    elif "sync" in policy_lower or "login" in policy_lower or "2fa" in policy_lower:
        return "I'm so sorry you're running into technical difficulties—I know how important it is to have access to your account. Let's try a few quick steps to get this sorted out. If they don't work, I'll personally escalate this to our engineering team."
    elif "missing" in policy_lower or "stolen" in policy_lower or "delay" in policy_lower or "customs" in policy_lower:
        return "I totally understand the anxiety of a delayed or missing package. Let me look into the exact status for you right now so we can figure out the next best step."
    else:
        return "I'm sorry you're dealing with this. I've found the relevant information for your situation, and I'm here to help you get this resolved as quickly as possible."
