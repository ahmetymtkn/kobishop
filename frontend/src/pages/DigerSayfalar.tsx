// KobiShop Yardımcı Sayfalar (Kargo ve Profil)
// Kargo yönetimi, işletme profili ve Gmail bağlantı ayarlarını içerir.

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { kargoApi, siparisApi, epostaApi, profilApi } from '../services/api'
import { useState } from 'react'
import { X, Plus, Save, Mail, Loader, CheckCircle2 } from 'lucide-react'

// ── KARGO ──────────────────────────────────────────────
export function Kargo() {
  const qc = useQueryClient()
  const { data: kargolar = [] } = useQuery({ queryKey: ['kargo'], queryFn: () => kargoApi.listele().then(r => r.data) })
  const { data: siparisler = [] } = useQuery({ queryKey: ['siparisler'], queryFn: () => siparisApi.listele().then(r => r.data) })
  const [modal, setModal] = useState(false)
  const [form, setForm] = useState({ siparis_id: 0, takip_kodu: '', kargo_firmasi: '', tahmini_teslim: '' })
  const DURUMLAR = ['hazırlanıyor', 'kargoya verildi', 'kargoda', 'şubede', 'dağıtımda', 'teslim edildi', 'iade']
  const DURUM_RENK: Record<string, string> = { 'teslim edildi': 'text-emerald-600 font-semibold', 'dağıtımda': 'text-amber-600', 'kargoda': 'text-blue-600', 'iade': 'text-rose-600' }

  const ekle = useMutation({ mutationFn: kargoApi.ekle, onSuccess: () => { qc.invalidateQueries({ queryKey: ['kargo', 'siparisler'] }); setModal(false) } })
  const durumGuncelle = useMutation({ mutationFn: ({id, d}: any) => kargoApi.durumGuncelle(id, d), onSuccess: () => qc.invalidateQueries({ queryKey: ['kargo'] }) })

  const kargosuzSiparisler = siparisler.filter((s: any) => !s.takip_kodu && s.durum !== 'teslim edildi')

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-slate-800">Kargo Takibi</h1>
        <button onClick={() => setModal(true)} className="btn-primary flex items-center gap-2"><Plus size={16} /> Kargo Ekle</button>
      </div>
      <div className="card overflow-hidden">
        <table className="w-full">
          <thead><tr className="border-b border-slate-100 bg-slate-50/50">
            {['Sipariş No', 'Müşteri', 'Şehir', 'Firma', 'Takip Kodu', 'Durum', 'Tahmini Teslim'].map(h => (
              <th key={h} className="text-left text-xs text-slate-500 font-medium px-4 py-3">{h}</th>
            ))}
          </tr></thead>
          <tbody>
            {kargolar.map((k: any) => (
              <tr key={k.id} className="border-b border-slate-100/60 hover:bg-slate-50 transition-colors">
                <td className="px-4 py-3 font-mono text-xs font-semibold text-primary-600">{k.siparis_no}</td>
                <td className="px-4 py-3 text-sm font-semibold text-slate-800">{k.musteri_adi}</td>
                <td className="px-4 py-3 text-sm text-slate-500">{k.musteri_sehir || '-'}</td>
                <td className="px-4 py-3 text-sm font-medium text-slate-600">{k.kargo_firmasi}</td>
                <td className="px-4 py-3 font-mono text-xs text-slate-500">{k.takip_kodu}</td>
                <td className="px-4 py-3">
                  <select value={k.durum} onChange={e => durumGuncelle.mutate({ id: k.id, d: e.target.value })}
                    className={`text-xs bg-transparent border-0 outline-none cursor-pointer ${DURUM_RENK[k.durum] || 'text-slate-600'}`}>
                    {DURUMLAR.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </td>
                <td className="px-4 py-3 text-xs text-slate-500">{k.tahmini_teslim || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {modal && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="card w-full max-w-md p-6 space-y-4 shadow-xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-800">Kargo Ekle</h2>
              <button onClick={() => setModal(false)} className="btn-ghost p-1 hover:bg-slate-100"><X size={16} /></button>
            </div>
            <div className="space-y-3">
              <div><label className="text-xs font-medium text-slate-600 mb-1 block">Sipariş</label>
                <select value={form.siparis_id} onChange={e => setForm(p => ({...p, siparis_id: +e.target.value}))} className="input">
                  <option value={0}>Seçin</option>
                  {kargosuzSiparisler.map((s: any) => <option key={s.id} value={s.id}>{s.siparis_no} - {s.musteri_adi}</option>)}
                </select></div>
              {[['Kargo Firması', 'kargo_firmasi'], ['Takip Kodu', 'takip_kodu'], ['Tahmini Teslim', 'tahmini_teslim']].map(([l, k]) => (
                <div key={k}><label className="text-xs font-medium text-slate-600 mb-1 block">{l}</label>
                  <input value={(form as any)[k]} onChange={e => setForm(p => ({...p, [k]: e.target.value}))} className="input" /></div>
              ))}
            </div>
            <div className="flex gap-2 justify-end pt-2">
              <button onClick={() => setModal(false)} className="btn-ghost">İptal</button>
              <button onClick={() => ekle.mutate(form)} className="btn-primary" disabled={!form.siparis_id || !form.takip_kodu}>Ekle</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

// ── PROFİL VE E-POSTA BAĞLANTISI ────────────────────────
export function Profil() {
  const qc = useQueryClient()
  const { data: profil } = useQuery({ queryKey: ['profil'], queryFn: () => profilApi.getir().then(r => r.data) })
  const [form, setForm] = useState<any>(null)
  
  // E-Posta State
  const [email, setEmail] = useState('')
  const [sifre, setSifre] = useState('')
  const [sonuc, setSonuc] = useState<any>(null)

  const guncelle = useMutation({ mutationFn: profilApi.guncelle, onSuccess: () => qc.invalidateQueries({ queryKey: ['profil'] }) })
  
  const baglan = useMutation({
    mutationFn: () => epostaApi.baglan(email, sifre).then(r => r.data),
    onSuccess: (d) => { setSonuc(d); qc.invalidateQueries({ queryKey: ['bildirimler', 'ozet'] }) }
  })

  if (profil && !form) setForm({ ...profil })
  if (!form) return null

  const alanlar = [
    ['İşletme Adı', 'isletme_adi'], ['Telefon', 'telefon'], ['Şehir', 'sehir'], ['Sektör', 'sektor'],
    ['Website', 'website'], ['Instagram', 'instagram'], ['Satış Linki', 'satis_linki'], ['Diğer İletişim', 'diger_iletisim']
  ]

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-xl font-bold text-slate-800">İşletme Profili & Bağlantılar</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        {/* Sol Kolon: Profil Bilgileri */}
        <div className="card p-6 space-y-5">
          <h2 className="text-base font-bold text-slate-800 border-b border-slate-100 pb-2">Temel Bilgiler</h2>
          <div className="grid grid-cols-2 gap-4">
            {alanlar.map(([l, k]) => (
              <div key={k}>
                <label className="text-xs font-medium text-slate-600 mb-1 block">{l}</label>
                <input value={form[k] || ''} onChange={e => setForm((p: any) => ({...p, [k]: e.target.value}))} className="input" />
              </div>
            ))}

          </div>
          <button onClick={() => guncelle.mutate(form)} className="btn-primary flex items-center gap-2 mt-2">
            <Save size={14} /> Bilgileri Kaydet
          </button>
          {guncelle.isSuccess && <p className="text-xs font-medium text-emerald-600 flex items-center gap-1"><CheckCircle2 size={14} /> Profil güncellendi.</p>}
        </div>

        {/* Sağ Kolon: Gmail Bağlantısı */}
        <div className="space-y-6">
          <div className="card p-6 space-y-4 border-t-4 border-t-primary-500">
            <div className="flex items-center gap-2 mb-2">
              <div className="w-8 h-8 rounded-full bg-primary-50 text-primary-600 flex items-center justify-center">
                <Mail size={16} />
              </div>
              <h2 className="text-base font-bold text-slate-800">Gmail Entegrasyonu</h2>
            </div>
            <p className="text-sm text-slate-500">Müşteri e-postalarınızı yapay zeka ile otomatik özetlemek için Gmail hesabınızı bağlayın.</p>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-slate-600 mb-1 block">Gmail Adresi</label>
                <input value={email} onChange={e => setEmail(e.target.value)} type="email" className="input" placeholder="ornek@gmail.com" />
              </div>
              <div>
                <label className="text-xs font-medium text-slate-600 mb-1 block">Uygulama Şifresi</label>
                <input value={sifre} onChange={e => setSifre(e.target.value)} type="password" className="input" placeholder="16 haneli şifre" />
              </div>
              <a href="https://myaccount.google.com/apppasswords" target="_blank" rel="noreferrer" className="text-xs text-primary-600 hover:underline">
                Uygulama şifresi nasıl alınır?
              </a>
            </div>
            <button onClick={() => baglan.mutate()} disabled={!email || !sifre || baglan.isPending} className="btn-primary w-full flex items-center justify-center gap-2">
              {baglan.isPending ? <><Loader size={14} className="animate-spin" /> Bağlanıyor...</> : 'Bağlan ve Analiz Et'}
            </button>
            {baglan.isError && <p className="text-xs font-medium text-rose-600 mt-2">Bağlantı hatası. E-posta ve şifreyi kontrol edin.</p>}
          </div>

          {/* E-Posta Sonuçları */}
          {sonuc && (
            <div className="card p-0 overflow-hidden border-emerald-100 shadow-premium">
              <div className="bg-gradient-to-r from-emerald-600 to-teal-700 p-4 flex items-center justify-between text-white">
                <div className="flex items-center gap-2">
                  <CheckCircle2 size={20} />
                  <p className="font-bold">Akıllı Operasyon Raporu</p>
                </div>
                <span className="text-xs bg-white/20 px-2 py-1 rounded-lg backdrop-blur-md">
                  {sonuc.mail_sayisi} E-Posta Analiz Edildi
                </span>
              </div>
              <div className="p-6 bg-white prose prose-sm max-w-none prose-slate">
                <div className="whitespace-pre-wrap text-slate-700 text-sm leading-relaxed">
                  {sonuc.ozet}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
