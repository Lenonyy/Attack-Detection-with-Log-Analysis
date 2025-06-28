# Amaç: Apache access.log benzeri bir dosyayı okuyup, şüpheli IP'leri tespit etmek


import re
from collections import defaultdict
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import smtplib
from email.message import EmailMessage

def log_oku(dosya_adi):
    with open(dosya_adi, 'r') as f:
        return f.read().splitlines()

def log_analiz_et(loglar, hata_kodu='401', esik=3):
    ip_hatalar = defaultdict(int)
    for log in loglar:
        match = re.search(r'^(\d+\.\d+\.\d+\.\d+).*"\w+ [^\"]+" (\d+)', log)
        if match:
            ip, kod = match.groups()
            if kod == hata_kodu:
                ip_hatalar[ip] += 1
    return {ip: sayi for ip, sayi in ip_hatalar.items() if sayi > esik}

def pdf_olustur(dosya_adi, sonuc):
    c = canvas.Canvas(dosya_adi, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 50, "Şüpheli IP Raporu")
    y = height - 80
    for ip, sayi in sonuc.items():
        c.drawString(100, y, f"{ip}: {sayi} başarısız deneme")
        y -= 20
    c.save()

def mail_gonder(kime, konu, mesaj):
    email = EmailMessage()
    email['From'] = 'senin_mailin@example.com'
    email['To'] = kime
    email['Subject'] = konu
    email.set_content(mesaj)

    with smtplib.SMTP_SSL('smtp.example.com', 465) as smtp:
        smtp.login('kullanici_adi', 'parola')
        smtp.send_message(email)

