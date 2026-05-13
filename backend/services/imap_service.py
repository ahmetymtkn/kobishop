# IMAP üzerinden e-posta çekme servisi.
# Gmail, Outlook, Yahoo ve diğer sağlayıcıları destekler.

import imaplib
import email
from email.header import decode_header
import chardet

# Bilinen e-posta sağlayıcıları için IMAP sunucu adresleri
IMAP_SUNUCULAR = {
    "gmail.com": "imap.gmail.com",
    "yahoo.com": "imap.mail.yahoo.com",
    "outlook.com": "imap-mail.outlook.com",
    "hotmail.com": "imap-mail.outlook.com",
    "yandex.com": "imap.yandex.com",
}

def imap_sunucu_bul(email_adr: str) -> str:
    # E-posta domain'inden IMAP sunucu adresini tespit eder.
    # Bilinmeyen domainler için "imap.<domain>" varsayımı kullanılır.
    domain = email_adr.split("@")[-1].lower()
    return IMAP_SUNUCULAR.get(domain, f"imap.{domain}")

def decode_str(value: str) -> str:
    # E-posta başlıklarındaki encoded (base64/quoted-printable) metinleri çözer.
    if not value:
        return ""
    decoded, encoding = decode_header(value)[0]
    if isinstance(decoded, bytes):
        return decoded.decode(encoding or "utf-8", errors="ignore")
    return str(decoded)

def govde_al(msg) -> str:
    # Multipart ve tek parçalı maillerden düz metin (text/plain) gövdeyi alır.
    # chardet ile encoding otomatik tespit edilir (Türkçe karakterler için kritik).
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                enc = chardet.detect(payload)["encoding"] or "utf-8"
                body = payload.decode(enc, errors="ignore")
                break
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            enc = chardet.detect(payload)["encoding"] or "utf-8"
            body = payload.decode(enc, errors="ignore")
    return body[:500]  # AI prompt'u için ilk 500 karakter yeterli

def okunmamis_emailleri_cek(email_adr: str, sifre: str, imap_sunucu: str = None, limit: int = 10) -> list[dict]:
    # IMAP SSL bağlantısı açar, UNSEEN (okunmamış) mesajları çeker.
    # Giriş başarısız olursa ValueError fırlatır — caller HTTP 400 döner.
    sunucu = imap_sunucu or imap_sunucu_bul(email_adr)
    try:
        mail = imaplib.IMAP4_SSL(sunucu)
        mail.login(email_adr, sifre)
        mail.select("inbox")
        _, data = mail.search(None, "UNSEEN")
        ids = data[0].split()[-limit:]  # En son limit kadar mesajı al
        emailler = []
        for uid in reversed(ids):
            _, msg_data = mail.fetch(uid, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            emailler.append({
                "from": decode_str(msg.get("From", "")),
                "subject": decode_str(msg.get("Subject", "(Konu yok)")),
                "date": msg.get("Date", ""),
                "body": govde_al(msg),
            })
        mail.logout()
        return emailler
    except imaplib.IMAP4.error as e:
        raise ValueError(f"Giriş hatası: {str(e)}")
    except Exception as e:
        raise ValueError(f"Bağlantı hatası: {str(e)}")
