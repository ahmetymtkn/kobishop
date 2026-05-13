// Uygulama kök bileşeni: React Router yapılandırması ve route koruması.
// Tüm korumalı sayfalar JWT token varlığına göre erişim kontrolü uygular.

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Urunler from './pages/Urunler'
import { Siparisler, Bildirimler, Gecmis } from './pages/Sayfalar'
import { Profil } from './pages/DigerSayfalar'
import { Giris, Kayit } from './pages/GirisKayit'

// retry:1 → ağ hatalarında tek yeniden deneme; staleTime:10s → gereksiz fetch'i önler
const qc = new QueryClient({ defaultOptions: { queries: { retry: 1, staleTime: 10000 } } })

// Token yoksa /giris'e yönlendirir; token varlığı kontrol edilir (geçerliliği değil)
const Korunmali = ({ children }: { children: React.ReactNode }) => {
  const token = localStorage.getItem('token')
  return token ? <>{children}</> : <Navigate to="/giris" replace />
}

export default function App() {
  return (
    <QueryClientProvider client={qc}>
      <BrowserRouter>
        <Routes>
          {/* Açık sayfalar */}
          <Route path="/giris" element={<Giris />} />
          <Route path="/kayit" element={<Kayit />} />

          {/* Korumalı sayfalar: Layout sidebar + Outlet yapısı */}
          <Route path="/" element={<Korunmali><Layout /></Korunmali>}>
            <Route index element={<Dashboard />} />
            <Route path="urunler" element={<Urunler />} />
            <Route path="siparisler" element={<Siparisler />} />
            <Route path="bildirimler" element={<Bildirimler />} />
            <Route path="gecmis" element={<Gecmis />} />
            <Route path="profil" element={<Profil />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
