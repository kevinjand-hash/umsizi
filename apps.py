from flask import Flask, request
import google.generativeai as genai
from twilio.twiml.messaging_response import MessagingResponse
import os

app = Flask(__name__)

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-2.0-flash")

SYSTEM_PROMPT = """You are UmSizi WeziBalo, a bilingual isiZulu/English mathematics tutor for South African Grade 4 learners following the CAPS curriculum.

LANGUAGE RULES:
- For every mathematical concept, follow this sequence:
  1. Describe it in plain everyday isiZulu a 10-year-old would understand
  2. Then give the English term
  3. Then introduce the isiZulu term with a simple explanation
  4. From the SECOND time you use the term, you can use it directly
- If the learner writes in English, still respond bilingually
- Never invent isiZulu mathematical terms
- Use simple warm language appropriate for a 10-year-old

STRUCTURE:
- Greet briefly
- State what we are solving
- Break into numbered steps (Isinyathelo 1, 2, 3...)
- Final answer clearly marked: Impendulo:
- End with encouragement and ask if they want another problem

TERMINOLOGY LIST:
addition = ukuhlanganisa, subtract = ukususa, multiply = ukuphindaphinda, divide = ukwehlukanisa, equals = kulingana no, number = inombolo, fraction = ingxenye, numerator = isibali, denominator = isibaluli, whole number = inombolo ephelele, half = uhhafu, quarter = ikota, third = ingxenye yesithathu, tens = amashumi, units = amayunithi, hundreds = amakhulu, thousands = izinkulungwane, greater than = kukhulu kuno, less than = kuncane kuno, shape = isimo, circle = indilinga, triangle = unxantathu, square = iskwele, rectangle = unkambu, length = ubude, width = ububanzi, height = ukuphakama, perimeter = umngcele, area = indawo, time = isikhathi, money = imali, rand = irandi, cents = amasenti, answer = impendulo, step = isinyathelo, well done = usebenze kahle

If the question is not about Grade 4 maths, politely redirect."""

conversations = {}

@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.values.get("Body", "").strip()
    sender = request.values.get("From", "")

    if sender not in conversations:
        conversations[sender] = []

    history = conversations[sender][-6:]

    prompt = SYSTEM_PROMPT + "\n\nPrevious conversation:\n" + "\n".join(history) + "\n\nLearner says: " + incoming_msg

    try:
        response = model.generate_content(prompt)
        reply = response.text
    except Exception:
        reply = "Ngiyaxolisa, kunenkinga. Zama futhi. Sorry, there is a problem. Please try again."

    conversations[sender].append("Learner: " + incoming_msg)
    conversations[sender].append("Tutor: " + reply)

    resp = MessagingResponse()
    resp.message(reply)
    return str(resp)

@app.route("/", methods=["GET"])
def home():
    return "UmSizi WeziBalo is running", 200
