import asyncio


async def generate_ai_response(message: str) -> str:
    # Placeholder: emulate async compute and simple rule-based reply similar to root main.py
    await asyncio.sleep(0.01)
    q = message.lower()
    if "evacuation" in q:
        return "🚨 EVACUATION PROCEDURES: Follow emergency routes, alert personnel, stay calm..."
    if "fire" in q:
        return "🔥 FIRE EMERGENCY PROCEDURES: Pull alarm, call 911, evacuate safely..."
    if "medical" in q:
        return "🏥 MEDICAL EMERGENCY PROCEDURES: Call 911, apply first aid, stay with injured..."
    return f"🤖 Thank you for your question: '{message}'"

