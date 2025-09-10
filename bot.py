import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import PyPDF2
import openai

# المتغيرات من Render (Environment Variables)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

openai.api_key = OPENAI_API_KEY

# رسالة البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 أهلاً! ابعتلي ملف PDF (محاضرة)، وأنا هولّدلك منه أسئلة متقدمة.")

# استخراج النصوص من PDF
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text()
    return text

# توليد أسئلة من النص باستخدام OpenAI
def generate_questions(text):
    prompt = f"""
    عندك المحتوى التالي من محاضرة طبية:
    {text[:3000]}

    المطلوب: 
    - 5 أسئلة اختيار من متعدد (MCQ) مع الإجابة الصحيحة.
    - 3 أسئلة مقالية متقدمة.
    - رتبهم بشكل منظم.
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.7
    )

    return response["choices"][0]["message"]["content"]

# استقبال ملفات PDF من المستخدم
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await update.message.document.get_file()
    file_path = f"/tmp/{update.message.document.file_name}"
    await file.download_to_drive(file_path)

    text = extract_text_from_pdf(file_path)
    questions = generate_questions(text)

    await update.message.reply_text("✅ تم توليد الأسئلة من المحاضرة:\n\n" + questions)

# تشغيل البوت
def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_document))

    app.run_polling()

if __name__ == "__main__":
    main()
