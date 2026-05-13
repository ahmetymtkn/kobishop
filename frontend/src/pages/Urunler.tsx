import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { urunApi } from '../services/api'
import { Plus, Edit, Trash2, ExternalLink, AlertTriangle, X } from 'lucide-react'
import { useState } from 'react'

const BOŞ_FORM = { urun_adi: '', kategori: '', aciklama: '', fiyat: 0, stok: 0, esik_deger: 10, satis_linki: '', aktif: 1 }

export default function Urunler() {
  const qc = useQueryClient()
  const { data: urunler = [] } = useQuery({ queryKey: ['urunler'], queryFn: () => urunApi.listele().then(r => r.data) })
  const [modal, setModal] = useState(false)
  const [duzenle, setDuzenle] = useState<any>(null)
  const [form, setForm] = useState(BOŞ_FORM)

  const ekle = useMutation({ mutationFn: (d: any) => duzenle ? urunApi.guncelle(duzenle.id, d) : urunApi.ekle(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['urunler'] }); qc.invalidateQueries({ queryKey: ['ozet'] }); setModal(false) }
  })
  const sil = useMutation({ mutationFn: urunApi.sil, onSuccess: () => qc.invalidateQueries({ queryKey: ['urunler'] }) })

  const ac = (u?: any) => {
    setDuzenle(u || null)
    setForm(u ? { ...u } : BOŞ_FORM)
    setModal(true)
  }

  const stokYuzde = (u: any) => Math.min(100, (u.stok / Math.max(u.esik_deger * 3, 1)) * 100)
  const stokRenk = (u: any) => u.stok <= u.esik_deger ? 'bg-red-500' : u.stok <= u.esik_deger * 1.5 ? 'bg-amber-500' : 'bg-green-500'

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Ürünler</h1>
          <p className="text-sm text-slate-500">{urunler.length} ürün listeleniyor</p>
        </div>
        <button onClick={() => ac()} className="btn-primary flex items-center gap-2">
          <Plus size={16} /> Yeni Ürün
        </button>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-100 bg-slate-50/50">
              {['Ürün', 'Kategori', 'Stok', 'Fiyat', 'Durum', ''].map(h => (
                <th key={h} className="text-left text-xs text-slate-500 font-medium px-4 py-3">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {urunler.map((u: any) => (
              <tr key={u.id} className="border-b border-slate-100/60 hover:bg-slate-50 transition-colors">
                <td className="px-4 py-3">
                  <p className="text-sm font-semibold text-slate-800">{u.urun_adi}</p>
                  {u.aciklama && <p className="text-xs text-slate-500 truncate max-w-48">{u.aciklama}</p>}
                </td>
                <td className="px-4 py-3 text-sm text-slate-600">{u.kategori || '-'}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className={`h-full rounded-full ${stokRenk(u)}`} style={{ width: `${stokYuzde(u)}%` }} />
                    </div>
                    <span className={`text-sm font-semibold ${u.stok <= u.esik_deger ? 'text-rose-600' : 'text-slate-700'}`}>{u.stok}</span>
                    {u.stok <= u.esik_deger && <AlertTriangle size={12} className="text-rose-500" />}
                  </div>
                </td>
                <td className="px-4 py-3 text-sm font-mono font-medium text-slate-700">₺{u.fiyat?.toFixed(2)}</td>
                <td className="px-4 py-3">
                  <span className={`badge ${u.aktif ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500'}`}>
                    {u.aktif ? 'Aktif' : 'Pasif'}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-1 justify-end">
                    {u.satis_linki && (
                      <a href={u.satis_linki} target="_blank" rel="noreferrer" className="btn-ghost p-1.5 hover:text-primary-600">
                        <ExternalLink size={14} />
                      </a>
                    )}
                    <button onClick={() => ac(u)} className="btn-ghost p-1.5 hover:text-amber-600"><Edit size={14} /></button>
                    <button onClick={() => sil.mutate(u.id)} className="btn-ghost p-1.5 hover:text-rose-600"><Trash2 size={14} /></button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Modal */}
      {modal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
          <div className="card w-full max-w-lg p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-800">{duzenle ? 'Ürün Düzenle' : 'Yeni Ürün'}</h2>
              <button onClick={() => setModal(false)} className="btn-ghost p-1 hover:bg-slate-100"><X size={16} /></button>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="col-span-2">
                <label className="text-xs text-slate-500 mb-1 block">Ürün Adı *</label>
                <input value={form.urun_adi} onChange={e => setForm(p => ({...p, urun_adi: e.target.value}))} className="input" />
              </div>
              <div>
                <label className="text-xs text-slate-500 mb-1 block">Kategori</label>
                <input value={form.kategori} onChange={e => setForm(p => ({...p, kategori: e.target.value}))} className="input" />
              </div>
              <div>
                <label className="text-xs font-medium text-slate-600 mb-1 block">Fiyat (₺)</label>
                <input type="number" step="0.01" value={form.fiyat} onChange={e => setForm(p => ({...p, fiyat: parseFloat(e.target.value) || 0}))} className="input" />
              </div>
              <div>
                <label className="text-xs text-slate-500 mb-1 block">Stok</label>
                <input type="number" value={form.stok} onChange={e => setForm(p => ({...p, stok: +e.target.value}))} className="input" />
              </div>
              <div>
                <label className="text-xs text-slate-500 mb-1 block">Kritik Eşik</label>
                <input type="number" value={form.esik_deger} onChange={e => setForm(p => ({...p, esik_deger: +e.target.value}))} className="input" />
              </div>
              <div className="col-span-2">
                <label className="text-xs text-slate-500 mb-1 block">Açıklama (AI bu açıklamayı kullanır)</label>
                <textarea value={form.aciklama} onChange={e => setForm(p => ({...p, aciklama: e.target.value}))} className="input resize-none" rows={2} />
              </div>
              <div className="col-span-2">
                <label className="text-xs text-slate-500 mb-1 block">Satış Linki (Telegram'da paylaşılır)</label>
                <input value={form.satis_linki} onChange={e => setForm(p => ({...p, satis_linki: e.target.value}))} className="input" placeholder="https://..." />
              </div>
              <div className="col-span-2 flex items-center gap-2">
                <input type="checkbox" id="aktif" checked={!!form.aktif} onChange={e => setForm(p => ({...p, aktif: e.target.checked ? 1 : 0}))} className="rounded" />
                <label htmlFor="aktif" className="text-sm text-slate-400">Aktif</label>
              </div>
            </div>
            <div className="flex gap-2 justify-end pt-2">
              <button onClick={() => setModal(false)} className="btn-ghost">İptal</button>
              <button onClick={() => ekle.mutate(form)} className="btn-primary" disabled={!form.urun_adi}>
                {duzenle ? 'Kaydet' : 'Ekle'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
