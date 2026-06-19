from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

os.makedirs("data", exist_ok=True)

pdf_path = os.path.join("data", "password_reset_guide.pdf")

doc = SimpleDocTemplate(pdf_path, pagesize=letter)
styles = getSampleStyleSheet()
story = []

story.append(Paragraph("Password Reset Support Guide", styles["Title"]))
story.append(Spacer(1, 12))

story.append(Paragraph("Overview", styles["Heading2"]))
story.append(Paragraph(
    "This guide explains how customers can reset their password, recover account access, "
    "and troubleshoot common login problems.",
    styles["BodyText"]
))
story.append(Spacer(1, 12))

story.append(Paragraph("Password Reset Steps", styles["Heading2"]))
steps = [
    "Go to the login page.",
    "Click Forgot Password.",
    "Enter the email address linked to the account.",
    "Check your inbox for the password reset email.",
    "Open the reset link within 30 minutes.",
    "Create a new password with at least 8 characters, including one uppercase letter, one number, and one special character.",
    "Log in again using the new password."
]

for step in steps:
    story.append(Paragraph(f"- {step}", styles["BodyText"]))

story.append(Spacer(1, 12))

story.append(Paragraph("If Reset Email Is Not Received", styles["Heading2"]))
story.append(Paragraph(
    "Ask the customer to check spam or junk folders, confirm the email address is correct, "
    "and wait up to 5 minutes. If the email is still missing, the customer should request a new reset link.",
    styles["BodyText"]
))
story.append(Spacer(1, 12))

story.append(Paragraph("Account Lockout", styles["Heading2"]))
story.append(Paragraph(
    "After multiple failed login attempts, the account may be temporarily locked for security reasons. "
    "The customer should wait 15 minutes before trying again or contact support for account verification.",
    styles["BodyText"]
))
story.append(Spacer(1, 12))

story.append(Paragraph("Security Notes", styles["Heading2"]))
story.append(Paragraph(
    "Support agents must never ask customers to share their password. Password reset links should only be sent "
    "to the verified email address on the account.",
    styles["BodyText"]
))

doc.build(story)

print(f"Created PDF successfully: {pdf_path}")
