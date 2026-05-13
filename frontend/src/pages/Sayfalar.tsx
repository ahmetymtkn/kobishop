// KobiShop Operasyonel Sayfalar (Ürünler ve Siparişler)
// Sipariş listesi, ürün yönetimi ve durum güncellemelerini yönetir.

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { siparisApi, urunApi } from '../services/api'
import { Plus, X } from 'lucide-react'
import { useState } from 'react'

const DURUMLAR = ['beklemede', 'hazırlanıyor', 'kargoda', 'teslim edildi']
const DURUM_CLASS: Record<string, string> = {
  'beklemede': 'badge-beklemede', 'hazırlanıyor': 'badge-hazirlaniyor',
  'kargoda': 'badge-kargoda', 'teslim edildi': 'badge-teslim'
}
const BOŞ = { musteri_adi: '', musteri_telefon: '', musteri_sehir: '', urun_id: 0, miktar: 1, notlar: '' }

export function Siparisler() {
  const qc = useQueryClient()
  const { data: siparisler = [] } = useQuery({ queryKey: ['siparisler'], queryFn: () => siparisApi.listele().then(r => r.data) })
  const { data: urunler = [] } = useQuery({ queryKey: ['urunler'], queryFn: () => urunApi.listele().then(r => r.data) })
  const [modal, setModal] = useState(false)
  const [form, setForm] = useState(BOŞ)
  const [ara, setAra] = useState('')
  const [kargoModal, setKargoModal] = useState<any>(null)
  const [kargoForm, setKargoForm] = useState({ kargo_firmasi: '', takip_kodu: '' })

  const ekle = useMutation({ mutationFn: siparisApi.ekle, onSuccess: () => { qc.invalidateQueries({ queryKey: ['siparisler'] }); setModal(false) } })
  const durumGuncelle = useMutation({ mutationFn: ({id, d}: any) => siparisApi.durumGuncelle(id, d), onSuccess: () => qc.invalidateQueries({ queryKey: ['siparisler'] }) })
  const kargoBilgiGuncelle = useMutation({
    mutationFn: ({id, data}: any) => siparisApi.kargoBilgiGuncelle(id, data),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['siparisler'] }); setKargoModal(null) }
  })

  const kargoDuzenleAc = (s: any) => {
    setKargoModal(s)
    setKargoForm({ kargo_firmasi: s.kargo_firmasi || '', takip_kodu: s.takip_kodu || '' })
  }

  const filtreli = siparisler.filter((s: any) => !ara || s.musteri_adi?.toLowerCase().includes(ara.toLowerCase()) || s.siparis_no?.includes(ara))

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div><h1 className="text-xl font-bold text-slate-800">Siparişler</h1></div>
        <div className="flex gap-2">
          <input value={ara} onChange={e => setAra(e.target.value)} placeholder="Ara..." className="input w-48 text-sm" />
          <button onClick={() => setModal(true)} className="btn-primary flex items-center gap-2"><Plus size={16} /> Yeni</button>
        </div>
      </div>
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead><tr className="border-b border-slate-100 bg-slate-50/50">
            {['Sipariş No', 'Müşteri', 'Şehir', 'Ürün', 'Adet', 'Tutar', 'Durum', 'Kargo Şirketi', 'Takip Kodu', ''].map(h => (
              <th key={h} className="text-left text-xs text-slate-500 font-medium px-4 py-3 whitespace-nowrap">{h}</th>
            ))}
          </tr></thead>
          <tbody>
            {filtreli.map((s: any) => (
              <tr key={s.id} className="border-b border-slate-100/60 hover:bg-slate-50 transition-colors">
                <td className="px-4 py-3 font-mono text-xs font-semibold text-primary-600 whitespace-nowrap">{s.siparis_no}</td>
                <td className="px-4 py-3"><p className="text-sm font-semibold text-slate-800 whitespace-nowrap">{s.musteri_adi}</p><p className="text-xs text-slate-500">{s.musteri_telefon}</p></td>
                <td className="px-4 py-3 text-sm text-slate-600 whitespace-nowrap">{s.musteri_sehir || '-'}</td>
                <td className="px-4 py-3 text-sm text-slate-700 font-medium whitespace-nowrap">{s.urun_adi}</td>
                <td className="px-4 py-3 text-sm text-slate-600">{s.miktar}</td>
                <td className="px-4 py-3 text-sm font-mono font-medium text-slate-700 whitespace-nowrap">₺{s.toplam_tutar?.toFixed(2)}</td>
                <td className="px-4 py-3">
                  <select value={s.durum} onChange={e => durumGuncelle.mutate({ id: s.id, d: e.target.value })}
                    className={`text-xs rounded-lg px-2 py-1 border-0 outline-none cursor-pointer font-semibold ${
                      s.durum === 'teslim edildi' ? 'bg-emerald-50 text-emerald-700' :
                      s.durum === 'kargoda' ? 'bg-amber-50 text-amber-700' :
                      s.durum === 'hazırlanıyor' ? 'bg-primary-50 text-primary-700' :
                      'bg-slate-100 text-slate-600'
                    }`}>
                    {DURUMLAR.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </td>
                <td className="px-4 py-3 text-sm text-slate-600 whitespace-nowrap">{s.kargo_firmasi || <span className="text-slate-300 text-xs">—</span>}</td>
                <td className="px-4 py-3 font-mono text-xs text-slate-500 whitespace-nowrap">{s.takip_kodu || <span className="text-slate-300">—</span>}</td>
                <td className="px-4 py-3">
                  <button onClick={() => kargoDuzenleAc(s)}
                    className="text-xs px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-primary-50 text-slate-500 hover:text-primary-600 font-medium transition-colors whitespace-nowrap">
                    Kargo Gir
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {filtreli.length === 0 && <div className="text-center py-12 text-slate-400 text-sm">Sipariş bulunamadı</div>}
      </div>

      {/* Yeni Sipariş Modal */}
      {modal && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="card w-full max-w-md p-6 space-y-4 shadow-xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-800">Yeni Sipariş</h2>
              <button onClick={() => setModal(false)} className="btn-ghost p-1 hover:bg-slate-100"><X size={16} /></button>
            </div>
            <div className="space-y-3">
              {[['Müşteri Adı *', 'musteri_adi'], ['Telefon', 'musteri_telefon'], ['Şehir', 'musteri_sehir']].map(([l, k]) => (
                <div key={k}><label className="text-xs font-medium text-slate-600 mb-1 block">{l}</label>
                  <input value={(form as any)[k]} onChange={e => setForm(p => ({...p, [k]: e.target.value}))} className="input" /></div>
              ))}
              <div><label className="text-xs font-medium text-slate-600 mb-1 block">Ürün</label>
                <select value={form.urun_id} onChange={e => setForm(p => ({...p, urun_id: +e.target.value}))} className="input">
                  <option value={0}>Seçin</option>
                  {urunler.map((u: any) => <option key={u.id} value={u.id}>{u.urun_adi} (Stok: {u.stok})</option>)}
                </select></div>
              <div><label className="text-xs font-medium text-slate-600 mb-1 block">Miktar</label>
                <input type="number" min={1} value={form.miktar} onChange={e => setForm(p => ({...p, miktar: +e.target.value}))} className="input" /></div>
            </div>
            <div className="flex gap-2 justify-end pt-2">
              <button onClick={() => setModal(false)} className="btn-ghost">İptal</button>
              <button onClick={() => ekle.mutate(form)} className="btn-primary" disabled={!form.musteri_adi || !form.urun_id}>Oluştur</button>
            </div>
          </div>
        </div>
      )}

      {/* Kargo Bilgisi Modal */}
      {kargoModal && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="card w-full max-w-sm p-6 space-y-4 shadow-xl">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-800">Kargo Bilgisi</h2>
                <p className="text-xs text-slate-500 mt-0.5 font-mono">{kargoModal.siparis_no} — {kargoModal.musteri_adi}</p>
              </div>
              <button onClick={() => setKargoModal(null)} className="btn-ghost p-1 hover:bg-slate-100"><X size={16} /></button>
            </div>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-slate-600 mb-1 block">Kargo Şirketi</label>
                <input value={kargoForm.kargo_firmasi} onChange={e => setKargoForm(p => ({...p, kargo_firmasi: e.target.value}))}
                  className="input" placeholder="MNG, Yurtiçi, Aras..." />
              </div>
              <div>
                <label className="text-xs font-medium text-slate-600 mb-1 block">Takip Kodu</label>
                <input value={kargoForm.takip_kodu} onChange={e => setKargoForm(p => ({...p, takip_kodu: e.target.value}))}
                  className="input font-mono" placeholder="123456789..." />
              </div>
            </div>
            <div className="flex gap-2 justify-end pt-1">
              <button onClick={() => setKargoModal(null)} className="btn-ghost">İptal</button>
              <button onClick={() => kargoBilgiGuncelle.mutate({ id: kargoModal.id, data: kargoForm })}
                className="btn-primary" disabled={kargoBilgiGuncelle.isPending}>
                Kaydet
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

// Bildirimler.tsx
import { bildirimApi } from '../services/api'
import { Bell, Mail, Package, Truck, CheckCheck } from 'lucide-react'

const KAYNAK_ICON: Record<string, any> = { eposta: Mail, stok: Package, kargo: Truck, siparis: Package }
const KAYNAK_RENK: Record<string, string> = { eposta: 'text-blue-600 bg-blue-50', stok: 'text-rose-600 bg-rose-50', kargo: 'text-amber-600 bg-amber-50', siparis: 'text-emerald-600 bg-emerald-50' }

export function Bildirimler() {
  const qc = useQueryClient()
  const { data: bildirimler = [] } = useQuery({ queryKey: ['bildirimler'], queryFn: () => bildirimApi.listele().then(r => r.data) })
  const okundu = useMutation({ mutationFn: bildirimApi.okunduIşaretle, onSuccess: () => qc.invalidateQueries({ queryKey: ['bildirimler', 'ozet'] }) })

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-xl font-bold text-slate-800">Bildirimler</h1>
      <div className="space-y-3">
        {bildirimler.map((b: any) => {
          const Icon = KAYNAK_ICON[b.kaynak] || Bell
          const renkClass = KAYNAK_RENK[b.kaynak] || 'text-slate-500 bg-slate-100'
          return (
            <div key={b.id} className={`card p-4 flex gap-4 ${!b.okundu ? 'border-primary-200 bg-primary-50/30' : ''}`}>
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${renkClass}`}>
                <Icon size={18} />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className={`text-sm ${!b.okundu ? 'font-bold text-slate-900' : 'font-medium text-slate-700'}`}>{b.baslik}</p>
                  {!b.okundu && <span className="badge bg-primary-100 text-primary-700 shadow-sm">Yeni</span>}
                </div>
                {b.aciklama && <p className="text-sm text-slate-600 leading-relaxed whitespace-pre-wrap">{b.aciklama}</p>}
                <p className="text-xs font-medium text-slate-400 mt-2">{b.olusturma_tarihi}</p>
              </div>
              <button onClick={() => okundu.mutate(b.id)} className="btn-ghost p-2 flex-shrink-0 self-start hover:bg-emerald-50 hover:text-emerald-600 transition-colors">
                <CheckCheck size={14} className={b.okundu ? 'text-slate-600' : 'text-primary-400'} />
              </button>
            </div>
          )
        })}
        {bildirimler.length === 0 && <div className="text-center py-12 text-slate-500 text-sm">Bildirim yok</div>}
      </div>
    </div>
  )
}

// Gecmis.tsx
export function Gecmis() {
  const { data: siparisler = [] } = useQuery({ queryKey: ['siparisler'], queryFn: () => siparisApi.listele().then(r => r.data) })
  const [durum, setDurum] = useState('')
  const [ara, setAra] = useState('')
  const DURUM_CLASS: Record<string, string> = { 'beklemede': 'badge-beklemede', 'hazırlanıyor': 'badge-hazirlaniyor', 'kargoda': 'badge-kargoda', 'teslim edildi': 'badge-teslim' }
  const filtreli = siparisler.filter((s: any) =>
    (!durum || s.durum === durum) && (!ara || s.musteri_adi?.toLowerCase().includes(ara.toLowerCase()) || s.siparis_no?.includes(ara))
  )
  return (
    <div className="p-6 space-y-6">
      <h1 className="text-xl font-bold text-slate-800">Sipariş Geçmişi</h1>
      <div className="flex gap-3">
        <input value={ara} onChange={e => setAra(e.target.value)} placeholder="Müşteri veya sipariş no..." className="input w-56 text-sm shadow-sm" />
        <select value={durum} onChange={e => setDurum(e.target.value)} className="input w-40 text-sm shadow-sm cursor-pointer">
          <option value="">Tüm durumlar</option>
          {['beklemede','hazırlanıyor','kargoda','teslim edildi'].map(d => <option key={d} value={d}>{d}</option>)}
        </select>
      </div>
      <div className="card overflow-hidden">
        <table className="w-full">
          <thead><tr className="border-b border-slate-100 bg-slate-50/50">
            {['Sipariş No', 'Müşteri', 'Şehir', 'Ürün', 'Tutar', 'Durum', 'Tarih', 'Teslim'].map(h => (
              <th key={h} className="text-left text-xs text-slate-500 font-medium px-4 py-3">{h}</th>
            ))}
          </tr></thead>
          <tbody>
            {filtreli.map((s: any) => (
              <tr key={s.id} className="border-b border-slate-100/60 hover:bg-slate-50 transition-colors">
                <td className="px-4 py-3 font-mono text-xs font-semibold text-primary-600">{s.siparis_no}</td>
                <td className="px-4 py-3 text-sm font-semibold text-slate-800">{s.musteri_adi}</td>
                <td className="px-4 py-3 text-sm text-slate-500">{s.musteri_sehir || '-'}</td>
                <td className="px-4 py-3 text-sm font-medium text-slate-700">{s.urun_adi}</td>
                <td className="px-4 py-3 text-sm font-mono font-medium text-slate-700">₺{s.toplam_tutar?.toFixed(2)}</td>
                <td className="px-4 py-3"><span className={`badge ${DURUM_CLASS[s.durum] || 'badge-beklemede'}`}>{s.durum}</span></td>
                <td className="px-4 py-3 text-xs font-medium text-slate-500">{s.olusturma_tarihi?.slice(0,10)}</td>
                <td className="px-4 py-3 text-xs font-medium text-slate-500">{s.teslim_tarihi?.slice(0,10) || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
