# KobiShop E-Posta Dinleyici Servisi
# Arka planda Gmail kutusunu kontrol eder, mailleri analiz eder ve veritabanına kaydeder.

import asyncio
import re
import json
from database.db import get_db
from services.imap_service import okunmamis_emailleri_cek
import google.generativeai as genai
import os

# AI Modeli (Hızlı analiz için 2.0-flash kullanıyoruz)
model = genai.GenerativeModel("gemini-2.0-flash")

async def mail_analiz_et(mail_metni: str):
    """Mail içeriğini analiz eder: Kategori, Sipariş No ve Öncelik döner."""
    prompt = f"""Aşağıdaki e-postayı bir KOBİ asistanı olarak analiz et:
    "{mail_metni}"

    Analiz sonucunu şu JSON formatında dön:
    {{
        "kategori": "siparis_sorgusu | sikayet | iade | bilgi | diger",
        "siparis_no": "varsa sipariş numarası yoksa null",
        "oncelik": "yuksek | orta | dusuk",
        "ozet": "10 kelimelik kısa özet"
    }}
    Sadece JSON dön.
    """
    try:
        response = await model.generate_content_async(prompt)
        return json.loads(re.search(r'\{.*\}', response.text, re.DOTALL).group())
    except:
        return {"kategori": "bilgi", "siparis_no": None, "oncelik": "dusuk", "ozet": "Mail analizi yapılamadı."}

async def eposta_kontrol_dongusu():
    """Her 5 dakikada e-postaları kontrol eder, DB'ye kaydeder ve bildirim oluşturur."""
    while True:
        try:
            db = await get_db()
            cursor = await db.execute("SELECT * FROM eposta_oturumlari")
            oturumlar = await cursor.fetchall()

            for oturum in oturumlar:
                try:
                    emailler = okunmamis_emailleri_cek(
                        oturum["email"], oturum["sifre"],
                        oturum["imap_sunucu"], limit=10
                    )
                    
                    if not emailler:
                        continue

                    for mail in emailler:
                        # 1. Önce bu mail veritabanında var mı kontrol et (Mükerrer kaydı önle)
                        cursor = await db.execute(
                            "SELECT id FROM epostalar WHERE isletme_id=? AND gonderen=? AND konu=? AND tarih LIKE ?",
                            (oturum["isletme_id"], mail['from'], mail['subject'], f"{mail['date'][:10]}%")
                        )
                        exists = await cursor.fetchone()
                        if exists:
                            continue

                        # 2. AI Analizi yap
                        analiz = await mail_analiz_et(f"Konu: {mail['subject']}\nİçerik: {mail['body'][:500]}")
                        
                        # 3. Sipariş numarasını bulmaya çalış
                        siparis_id = None
                        if analiz.get("siparis_no"):
                            cursor = await db.execute("SELECT id FROM siparisler WHERE siparis_no=? AND isletme_id=?", (analiz["siparis_no"], oturum["isletme_id"]))
                            sip_row = await cursor.fetchone()
                            if sip_row:
                                siparis_id = sip_row[0]

                        # 4. E-postayı kaydet
                        await db.execute("""
                            INSERT INTO epostalar (isletme_id, gonderen, konu, icerik, ai_kategori, siparis_id)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (oturum["isletme_id"], mail['from'], mail['subject'], mail['body'], analiz['kategori'], siparis_id))

                        # 5. Bildirim oluştur
                        bildirim_baslik = f"📧 Yeni E-Posta: {mail['subject'][:30]}..."
                        if analiz['oncelik'] == 'yuksek' or analiz['kategori'] in ['sikayet', 'iade']:
                            bildirim_baslik = f"🔴 KRİTİK: {mail['subject'][:30]}..."
                        
                        await db.execute("""
                            INSERT INTO bildirimler (isletme_id, kaynak, baslik, aciklama)
                            VALUES (?, 'eposta', ?, ?)
                        """, (oturum["isletme_id"], bildirim_baslik, analiz['ozet']))

                    # Son kontrol tarihini güncelle
                    await db.execute(
                        "UPDATE eposta_oturumlari SET son_kontrol=datetime('now','localtime') WHERE id=?",
                        (oturum["id"],)
                    )
                    await db.commit()
                except Exception as e:
                    print(f"E-posta oturum hatası ({oturum['email']}): {e}")

            await db.close()
        except Exception as e:
            print(f"E-posta ana döngü hatası: {e}")
        
        # 5 dakika bekle
        await asyncio.sleep(5 * 60)
