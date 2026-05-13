// KobiShop Uygulama İskeleti (Layout)
// Sidebar navigasyon menüsünü ve sayfa yerleşimini yönetir.

import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { LayoutDashboard, Package, ShoppingCart, Bell, History, User, LogOut, Sparkles } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { analitikApi } from '../services/api'

const menu = [
  { to: '/', icon: LayoutDashboard, label: 'Panel' },
  { to: '/urunler', icon: Package, label: 'Ürünler' },
  { to: '/siparisler', icon: ShoppingCart, label: 'Siparişler' },
  { to: '/bildirimler', icon: Bell, label: 'Bildirimler' },
  { to: '/gecmis', icon: History, label: 'İşlem Geçmişi' },
  { to: '/profil', icon: User, label: 'İşletme Profili' },
]

export default function Layout() {
  const navigate = useNavigate()
  const { data: ozet } = useQuery({ queryKey: ['ozet'], queryFn: () => analitikApi.ozet().then(r => r.data), refetchInterval: 30000 })

  const cikis = () => { localStorage.removeItem('token'); navigate('/giris') }

  return (
    <div className="flex h-screen bg-surface-50 font-sans text-slate-800 selection:bg-primary-100 selection:text-primary-900 overflow-hidden">
      {/* Sidebar */}
      <aside className="w-72 bg-white border-r border-slate-100 flex flex-col flex-shrink-0 shadow-md z-10">
        <div className="p-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl flex items-center justify-center shadow-lg shadow-emerald-500/30 ring-2 ring-white">
              <Sparkles size={20} className="text-white" />
            </div>
            <div>
              <h1 className="text-xl font-black bg-clip-text text-transparent bg-gradient-to-r from-emerald-600 to-teal-800 tracking-tighter">KobiShop</h1>
              <p className="text-[10px] font-bold text-emerald-600/60 uppercase tracking-widest">Smart Commerce</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
          {menu.map(({ to, icon: Icon, label }) => (
            <NavLink key={to} to={to} end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 group ${
                  isActive 
                  ? 'bg-primary-50 text-primary-700' 
                  : 'text-slate-500 hover:bg-slate-50 hover:text-slate-900'
                }`
              }>
              <Icon size={18} className="transition-transform group-hover:scale-110" />
              <span>{label}</span>
              {label === 'Bildirimler' && ozet?.okunmamis_bildirim > 0 && (
                <span className="ml-auto bg-rose-500 text-white text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center shadow-md shadow-rose-500/20">
                  {ozet.okunmamis_bildirim > 9 ? '9+' : ozet.okunmamis_bildirim}
                </span>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-slate-100">
          <button onClick={cikis} className="flex items-center justify-center gap-2 px-4 py-3 w-full rounded-xl text-sm font-semibold text-rose-600 bg-rose-50 hover:bg-rose-100 transition-colors">
            <LogOut size={18} />
            <span>Güvenli Çıkış</span>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 overflow-y-auto relative">
        <Outlet />
      </main>
    </div>
  )
}
