// KobiShop API Servisleri
// Backend ile olan tüm HTTP iletişimini (axios) ve endpoint tanımlarını yönetir.

import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(r => r, e => {
  if (e.response?.status === 401) {
    localStorage.removeItem('token')
    window.location.href = '/giris'
  }
  return Promise.reject(e)
})

export default api

export const authApi = {
  giris: (email: string, sifre: string) => api.post('/auth/giris', { email, sifre }),
  kayit: (data: any) => api.post('/auth/kayit', data),
}

export const urunApi = {
  listele: () => api.get('/urunler/'),
  kritikStok: () => api.get('/urunler/kritik-stok'),
  ekle: (data: any) => api.post('/urunler/', data),
  guncelle: (id: number, data: any) => api.put(`/urunler/${id}`, data),
  sil: (id: number) => api.delete(`/urunler/${id}`),
}

export const siparisApi = {
  listele: () => api.get('/siparisler/'),
  ekle: (data: any) => api.post('/siparisler/', data),
  durumGuncelle: (id: number, durum: string) => api.patch(`/siparisler/${id}/durum`, { durum }),
  kargoBilgiGuncelle: (id: number, data: { kargo_firmasi: string; takip_kodu: string }) =>
    api.patch(`/siparisler/${id}/kargo-bilgi`, data),
}

export const kargoApi = {
  listele: () => api.get('/kargo/'),
  ekle: (data: any) => api.post('/kargo/', data),
  durumGuncelle: (id: number, durum: string, gercek_teslim?: string) =>
    api.patch(`/kargo/${id}/durum`, { durum, gercek_teslim }),
}

export const bildirimApi = {
  listele: () => api.get('/bildirimler/'),
  okunduIşaretle: (id: number) => api.patch(`/bildirimler/${id}/okundu`),
}

export const analitikApi = {
  ozet: () => api.get('/analitik/ozet'),
}

export const aiApi = {
  chat: (mesaj: string) => api.post('/ai/chat', { mesaj }),
}

export const epostaApi = {
  baglan: (email: string, sifre: string) => api.post('/eposta/baglan', { email, sifre }),
}

export const profilApi = {
  getir: () => api.get('/profil/'),
  guncelle: (data: any) => api.put('/profil/', data),
}
