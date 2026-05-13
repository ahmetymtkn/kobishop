import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authApi } from '../services/api'
import { Bot, Loader } from 'lucide-react'

export function Giris() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: 'demo@kobi.com', sifre: 'demo1234' })
  const [hata, setHata] = useState('')
  const [yukleniyor, setYukleniyor] = useState(false)

  const giris = async () => {
    setYukleniyor(true); setHata('')
    try {
      const r = await authApi.giris(form.email, form.sifre)
      localStorage.setItem('token', r.data.token)
      navigate('/')
    } catch { setHata('E-posta veya şifre hatalı.') }
    setYukleniyor(false)
  }

  return (
    <div className="min-h-screen flex">
      {/* Sol panel */}
      <div className="hidden lg:flex w-1/2 bg-surface-900 border-r border-slate-800 flex-col items-center justify-center p-12">
        <div className="w-14 h-14 bg-primary-600 rounded-2xl flex items-center justify-center mb-6">
          <Bot size={28} className="text-white" />
        </div>
        <h1 className="text-3xl font-bold text-white mb-3">KOBİ AI Asistan</h1>
        <p className="text-slate-400 text-center max-w-sm leading-relaxed">
          Yapay zeka destekli operasyon yönetimi. Sipariş, stok, kargo ve müşteri iletişimini tek panelden yönetin.
        </p>
        <div className="mt-10 grid grid-cols-2 gap-4 w-full max-w-sm">
          {['Telegram Bot', 'AI Asistan', 'E-posta Özeti', 'Stok Uyarı'].map(f => (
            <div key={f} className="bg-slate-800/50 border border-slate-700 rounded-lg p-3 text-sm text-slate-400 text-center">{f}</div>
          ))}
        </div>
      </div>
      {/* Sağ panel */}
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-sm space-y-6">
          <div>
            <h2 className="text-2xl font-bold text-white">Tekrar Hoşgeldiniz</h2>
            <p className="text-slate-500 text-sm mt-1">İşletme hesabınıza giriş yapın</p>
          </div>
          <div className="space-y-3">
            <div><label className="text-xs text-slate-500 mb-1 block">E-Posta</label>
              <input value={form.email} onChange={e => setForm(p => ({...p, email: e.target.value}))} type="email" className="input" /></div>
            <div><label className="text-xs text-slate-500 mb-1 block">Şifre</label>
              <input value={form.sifre} onChange={e => setForm(p => ({...p, sifre: e.target.value}))} type="password" className="input"
                onKeyDown={e => e.key === 'Enter' && giris()} /></div>
          </div>
          {hata && <p className="text-sm text-red-400">{hata}</p>}
          <button onClick={giris} disabled={yukleniyor} className="btn-primary w-full flex items-center justify-center gap-2 py-2.5">
            {yukleniyor ? <><Loader size={16} className="animate-spin" /> Giriş yapılıyor...</> : 'Giriş Yap'}
          </button>
          <p className="text-center text-sm text-slate-500">
            Hesabınız yok mu? <Link to="/kayit" className="text-primary-400 hover:text-primary-300">Kayıt Ol</Link>
          </p>
          <p className="text-center text-xs text-slate-600">Demo: demo@kobi.com / demo1234</p>
        </div>
      </div>
    </div>
  )
}

export function Kayit() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ isletme_adi: '', email: '', sifre: '', telefon: '', sehir: '', sektor: '', website: '', instagram: '', satis_linki: '' })
  const [hata, setHata] = useState('')
  const [yukleniyor, setYukleniyor] = useState(false)

  const kayit = async () => {
    setYukleniyor(true); setHata('')
    try {
      const r = await authApi.kayit(form)
      localStorage.setItem('token', r.data.token)
      navigate('/')
    } catch (e: any) { setHata(e.response?.data?.detail || 'Kayıt başarısız.') }
    setYukleniyor(false)
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-8">
      <div className="w-full max-w-lg space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-white">Hesap Oluştur</h2>
          <p className="text-slate-500 text-sm mt-1">İşletmenizi sisteme kaydedin</p>
        </div>
        <div className="grid grid-cols-2 gap-3">
          {[
            ['İşletme Adı *', 'isletme_adi', 'text', 'col-span-2'],
            ['E-Posta *', 'email', 'email', ''],
            ['Şifre *', 'sifre', 'password', ''],
            ['Telefon', 'telefon', 'text', ''],
            ['Şehir', 'sehir', 'text', ''],
            ['Sektör', 'sektor', 'text', 'col-span-2'],
            ['Website', 'website', 'text', ''],
            ['Instagram', 'instagram', 'text', ''],
            ['Satış Linki', 'satis_linki', 'text', 'col-span-2'],
          ].map(([l, k, t, cls]) => (
            <div key={k} className={cls}>
              <label className="text-xs text-slate-500 mb-1 block">{l}</label>
              <input value={(form as any)[k]} onChange={e => setForm(p => ({...p, [k]: e.target.value}))} type={t} className="input" />
            </div>
          ))}
        </div>
        {hata && <p className="text-sm text-red-400">{hata}</p>}
        <button onClick={kayit} disabled={yukleniyor} className="btn-primary w-full flex items-center justify-center gap-2 py-2.5">
          {yukleniyor ? <><Loader size={16} className="animate-spin" /> Kaydediliyor...</> : 'Kayıt Ol'}
        </button>
        <p className="text-center text-sm text-slate-500">
          Zaten hesabınız var mı? <Link to="/giris" className="text-primary-400 hover:text-primary-300">Giriş Yap</Link>
        </p>
      </div>
    </div>
  )
}
