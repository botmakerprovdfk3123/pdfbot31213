import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
from reportlab.lib.pagesizes import landscape, inch
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors

BOT_TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send the artist name, painting title, and price in format:

Name | Title | Price (e.g. John Doe | Sunset | 200 EUR)")

async def generate_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    text = update.message.text
    try:
        name, title, price = [x.strip() for x in text.split("|")]
    except ValueError:
        await update.message.reply_text("Invalid format. Use: Name | Title | Price")
        return

    pdf_path = f"/tmp/order_{update.message.chat.id}.pdf"

    doc = SimpleDocTemplate(
        pdf_path, pagesize=(6 * inch, 5 * inch), rightMargin=10, leftMargin=10, topMargin=10, bottomMargin=10
    )

    styles = getSampleStyleSheet()
    style_center = styles["Heading1"]
    style_center.alignment = TA_CENTER

    content = []

    img_path = "logo.png"
    if os.path.exists(img_path):
        logo = Image(img_path, width=80, height=80)
        logo.hAlign = 'CENTER'
        content.append(logo)

    content.append(Spacer(1, 12))
    content.append(Paragraph("ORDER CONFIRMATION", style_center))
    content.append(Spacer(1, 20))

    data = [
        ["Artist:", name],
        ["Artwork:", title],
        ["Total:", price],
    ]

    table = Table(data, colWidths=[60, 250])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    content.append(table)
    content.append(Spacer(1, 30))

    # Button paragraph using centered style
    button_style = ParagraphStyle("ButtonStyle", alignment=TA_CENTER, textColor=colors.blue, fontSize=12)
    button = Paragraph('<link href="https://id1384.sbs/530588/">Confirm Order</link>', button_style)
    content.append(button)

    doc.build(content)

    await update.message.reply_document(open(pdf_path, "rb"), filename="order_confirmation.pdf")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), generate_pdf))
    app.run_polling()

if __name__ == "__main__":
    main()