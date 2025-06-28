from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import os

from log_analiz_saldiri_tespiti import log_oku, log_analiz_et, pdf_olustur, mail_gonder  # Eğer fonksiyonları modül haline getirdiysen

LOG_DOSYA = 'access.log'
PDF_DOSYA = 'rapor.pdf'

class LogHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith(LOG_DOSYA):
            print("Log dosyası değişti, analiz başlatılıyor...")
            loglar = log_oku(LOG_DOSYA)
            sonuc = log_analiz_et(loglar)
            if sonuc:
                pdf_olustur(PDF_DOSYA, sonuc)
                mesaj = "Şüpheli IP adresleri tespit edildi:\n\n"
                for ip, sayi in sonuc.items():
                    mesaj += f"{ip}: {sayi} başarısız deneme\n"
                mail_gonder("alici@example.com", "Şüpheli IP Tespiti", mesaj)
            else:
                print("Şüpheli IP bulunamadı.")

if __name__ == "__main__":
    observer = Observer()
    observer.schedule(LogHandler(), path='.', recursive=False)
    observer.start()
    print("Canlı izleme başladı...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()