from flask import Flask, request, render_template_string, send_file
import re
from collections import defaultdict
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)

# Log analiz fonksiyonu
def analiz_et(loglar, hata_kodu='401', esik=3):
    ip_hatalar = defaultdict(int)
    for log in loglar:
        match = re.search(r'^(\d+\.\d+\.\d+\.\d+).*"\w+ [^\"]+" (\d+)', log)
        if match:
            ip, kod = match.groups()
            if kod == hata_kodu:
                ip_hatalar[ip] += 1
    return {ip: sayi for ip, sayi in ip_hatalar.items() if sayi > esik}

# PDF oluşturma fonksiyonu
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

# Basit HTML şablon
HTML = '''
<!doctype html>
<title>Log Analizi</title>
<h1>Log Dosyası Yükle</h1>
<form method=post enctype=multipart/form-data>
  <input type=file name=logfile>
  <input type=submit value=Yükle>
</form>

{% if sonuc %}
  <h2>Şüpheli IP Adresleri:</h2>
  <ul>
  {% for ip, sayi in sonuc.items() %}
    <li>{{ ip }}: {{ sayi }} başarısız deneme</li>
  {% endfor %}
  </ul>
  <a href="/indir">PDF Raporu İndir</a>
{% endif %}
'''

# Global değişkenle son analiz sonucu ve PDF dosya adı
son_analiz_sonucu = {}
pdf_dosya = 'rapor.pdf'

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    global son_analiz_sonucu
    if request.method == 'POST':
        f = request.files['logfile']
        if f:
            loglar = f.read().decode('utf-8').splitlines()
            son_analiz_sonucu = analiz_et(loglar)
            if son_analiz_sonucu:
                pdf_olustur(pdf_dosya, son_analiz_sonucu)
    return render_template_string(HTML, sonuc=son_analiz_sonucu)

@app.route('/indir')
def indir():
    if os.path.exists(pdf_dosya):
        return send_file(pdf_dosya, as_attachment=True)
    return "PDF raporu bulunamadı.", 404

if __name__ == '__main__':
    app.run(debug=True)