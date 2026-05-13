// KobiShop Dashboard (Genel Bakış) Sayfası
// Özet istatistikleri, popüler ürün analizlerini ve AI Asistan panelini içerir.

import { useQuery } from '@tanstack/react-query'
import { analitikApi, aiApi } from '../services/api'
import { ShoppingCart, Truck, Clock, AlertTriangle, Send, Sparkles, TrendingUp, PackageSearch, MessageSquare } from 'lucide-react'
import { useState, useRef, useEffect } from 'react'

export default function Dashboard() {
  const { data: ozet } = useQuery({ queryKey: ['ozet'], queryFn: () => analitikApi.ozet().then(r => r.data), refetchInterval: 30000 })
  const [mesaj, setMesaj] = useState('')
  const [sohbet, setSohbet] = useState<{tip: 'user'|'ai', metin: string}[]>([
    { tip: 'ai', metin: 'Merhaba! İşletmenizin günlük özetini inceliyorum. Size stok, kargo veya genel performans hakkında nasıl yardımcı olabilirim?' }
  ])
  const [yukleniyor, setYukleniyor] = useState(false)
  const chatEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [sohbet, yukleniyor])

  const gonder = async (hizliMesaj?: string) => {
    const gonderilecekMesaj = hizliMesaj || mesaj
    if (!gonderilecekMesaj.trim()) return
    if (!hizliMesaj) setMesaj('')
    
    setSohbet(p => [...p, { tip: 'user', metin: gonderilecekMesaj }])
    setYukleniyor(true)
    try {
      const r = await aiApi.chat(gonderilecekMesaj)
      setSohbet(p => [...p, { tip: 'ai', metin: r.data.yanit }])
    } catch {
      setSohbet(p => [...p, { tip: 'ai', metin: 'Bağlantı sırasında küçük bir hata oluştu, lütfen tekrar deneyin.' }])
    }
    setYukleniyor(false)
  }

  const statCards = [
    { label: 'Toplam Sipariş', deger: ozet?.toplam_siparis ?? '-', icon: ShoppingCart, color: 'text-indigo-600', bg: 'bg-indigo-50', border: 'border-indigo-100' },
    { label: 'Sevk Edilenler', deger: ozet?.kargoda ?? '-', icon: Truck, color: 'text-emerald-600', bg: 'bg-emerald-50', border: 'border-emerald-100' },
    { label: 'Hazırlananlar', deger: ozet?.beklemede ?? '-', icon: Clock, color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-100' },
    { label: 'Kritik Stok', deger: ozet?.kritik_stok ?? '-', icon: AlertTriangle, color: 'text-rose-600', bg: 'bg-rose-50', border: 'border-rose-100' },
  ]

  return (
    <div className="flex h-full w-full">
      {/* Sol: Dashboard */}
      <div className="flex-1 overflow-y-auto p-8 space-y-8 bg-slate-50/50">
        <header className="flex justify-between items-end">
          <div>
            <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Genel Bakış</h1>
            <p className="text-slate-500 mt-1 font-medium text-sm">İşletmenizin anlık performansı ve analizleri</p>
          </div>
          <div className="text-sm text-slate-500 font-medium bg-white px-4 py-2 rounded-xl shadow-sm border border-slate-100">
            {new Date().toLocaleDateString('tr-TR', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </div>
        </header>

        {/* İstatistikler */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
          {statCards.map(({ label, deger, icon: Icon, color, bg, border }) => (
            <div key={label} className={`bg-white border ${border} rounded-3xl p-6 shadow-premium hover:scale-[1.02] transition-all duration-300 relative overflow-hidden group`}>
              <div className={`absolute -top-4 -right-4 p-8 opacity-[0.03] ${color} group-hover:opacity-[0.08] group-hover:rotate-12 transition-all duration-500`}>
                <Icon size={120} />
              </div>
              <div className="flex items-center gap-4 relative z-10">
                <div className={`w-12 h-12 ${bg} rounded-xl flex items-center justify-center`}>
                  <Icon size={24} className={color} />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-500">{label}</p>
                  <p className="text-3xl font-bold text-slate-800 mt-1">{deger}</p>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Telegram En Çok Sorulan Ürünler */}
          <div className="card p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-8 h-8 bg-blue-50 text-blue-600 rounded-lg flex items-center justify-center">
                <PackageSearch size={16} />
              </div>
              <h2 className="text-lg font-bold text-slate-800">Popüler Ürün Sorguları</h2>
            </div>
            
            {ozet?.cok_sorulan_urunler?.length > 0 ? (
              <div className="space-y-4">
                {ozet.cok_sorulan_urunler.map((u: any, i: number) => (
                  <div key={i} className="flex items-center justify-between group">
                    <div className="flex items-center gap-3">
                      <span className="text-sm font-bold text-slate-400 w-4">{i + 1}.</span>
                      <span className="text-sm font-medium text-slate-700 group-hover:text-primary-600 transition-colors">{u.urun_adi}</span>
                    </div>
                    <span className="badge bg-slate-100 text-slate-600 font-mono group-hover:bg-primary-50 group-hover:text-primary-600 transition-colors">
                      {u.sorgu_sayisi} sorgu
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="h-32 flex items-center justify-center text-sm text-slate-400 font-medium">Yeterli veri bulunmuyor</div>
            )}
          </div>

          {/* Telegram Konu Dağılımı */}
          <div className="card p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-8 h-8 bg-purple-50 text-purple-600 rounded-lg flex items-center justify-center">
                <MessageSquare size={16} />
              </div>
              <h2 className="text-lg font-bold text-slate-800">Mesaj Kategorileri</h2>
            </div>

            {ozet?.telegram_analiz?.length > 0 ? (
              <div className="grid grid-cols-2 gap-4">
                {ozet.telegram_analiz.map((t: any, i: number) => (
                  <div key={i} className="bg-slate-50 border border-slate-100 rounded-xl p-4 hover:border-purple-200 hover:bg-purple-50/50 transition-colors">
                    <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">{t.konu?.replace('_', ' ')}</p>
                    <p className="text-2xl font-bold text-slate-800">{t.sayi}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="h-32 flex items-center justify-center text-sm text-slate-400 font-medium">Yeterli veri bulunmuyor</div>
            )}
          </div>
        </div>
      </div>

      {/* Sağ: AI Chat Asistan */}
      <div className="w-[360px] border-l border-slate-200 bg-white flex flex-col shadow-[-10px_0_30px_rgba(0,0,0,0.02)] z-20">
        <div className="p-5 border-b border-slate-100 bg-white/80 backdrop-blur-md sticky top-0">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center shadow-inner relative">
              <Sparkles size={20} className="text-primary-600" />
              <span className="absolute top-0 right-0 w-2.5 h-2.5 bg-green-500 border-2 border-white rounded-full animate-pulse"></span>
            </div>
            <div>
              <p className="text-base font-black text-slate-800 leading-tight">KobiShop Asistan</p>
              <p className="text-[10px] font-bold text-emerald-600 uppercase tracking-wider">Gemini 2.5 Pro · Online</p>
            </div>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-6 bg-slate-50/30">
          {sohbet.map((s, i) => (
            <div key={i} className={`flex ${s.tip === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[90%] rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-sm ${
                s.tip === 'user' 
                ? 'bg-primary-600 text-white rounded-br-none shadow-primary-500/20' 
                : 'bg-white border border-slate-100 text-slate-700 rounded-bl-none'
              }`}>
                <div className="whitespace-pre-wrap">{s.metin}</div>
              </div>
            </div>
          ))}
          {yukleniyor && (
            <div className="flex justify-start">
              <div className="bg-white border border-slate-100 rounded-2xl rounded-bl-none px-4 py-4 shadow-sm">
                <div className="flex gap-1.5 items-center">
                  <span className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{animationDelay:'0ms'}}/>
                  <span className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{animationDelay:'150ms'}}/>
                  <span className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{animationDelay:'300ms'}}/>
                </div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <div className="p-4 bg-white border-t border-slate-100">
          <div className="flex flex-wrap gap-1.5 mb-3">
            {[
              { label: '📊 Sipariş Özeti', q: 'Sipariş özetimi ver' },
              { label: '⚠️ Kritik Stok', q: 'Kritik stok uyarılarını göster' },
              { label: '📦 Bekleyen', q: 'Bekleyen ve hazırlanan siparişleri listele' },
              { label: '🚚 Kargolar', q: 'Kargodaki siparişleri göster' },
              { label: '💰 Gelir Analizi', q: 'Hangi üründen en çok gelir ettim?' },
              { label: '📱 Telegram', q: 'Telegramdan en çok ne soruyorlar?' },
            ].map(({label, q}) => (
              <button key={q} onClick={() => gonder(q)}
                className="text-xs font-medium px-3 py-1.5 bg-slate-50 hover:bg-primary-50 text-slate-600 hover:text-primary-600 border border-slate-200 hover:border-primary-200 rounded-full transition-all">
                {label}
              </button>
            ))}
          </div>

          <div className="flex gap-2 relative">
            <input value={mesaj} onChange={e => setMesaj(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && gonder()}
              placeholder="Asistana bir soru sorun..." 
              className="input pr-12 shadow-inner bg-slate-50" />
            <button onClick={() => gonder()} disabled={yukleniyor || !mesaj.trim()}
              className="absolute right-1.5 top-1.5 bottom-1.5 w-9 flex items-center justify-center bg-primary-600 text-white rounded-lg disabled:opacity-50 hover:bg-primary-700 transition-colors shadow-sm active:scale-95">
              <Send size={16} className={mesaj.trim() ? 'translate-x-0.5' : ''} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
